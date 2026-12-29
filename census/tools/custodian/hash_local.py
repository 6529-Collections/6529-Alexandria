"""Read a frozen local directory and export counts of identical SHA-256 and length pairs."""

import argparse
import hashlib
import json
import os
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import stat
import tempfile
import time


def regular(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Remove links and reparse points from the selection")
    return info


def members(root):
    with os.scandir(root) as entries:
        for entry in entries:
            path = Path(entry.path)
            info = regular(path)
            if stat.S_ISDIR(info.st_mode):
                yield from members(path)
            elif stat.S_ISREG(info.st_mode):
                yield path, info
            else:
                raise ValueError("Only regular files and directories are supported")


def identity(s):
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def fingerprint(path, before):
    with path.open("rb") as f:
        opened = os.fstat(f.fileno())
        if identity(opened) != identity(before):
            raise ValueError("File changed before reading")
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        after = os.fstat(f.fileno())
        if identity(after) != identity(before) or after.st_ctime_ns != opened.st_ctime_ns:
            raise ValueError("File changed during read")
    if identity(regular(path)) != identity(before):
        raise ValueError("File replaced during read")
    return digest, before.st_size


def read(root, workers):
    pending = deque()
    with ThreadPoolExecutor(workers) as pool:
        for path, info in members(root):
            pending.append(pool.submit(fingerprint, path, info))
            if len(pending) == workers * 2:
                yield pending.popleft().result()
        while pending:
            yield pending.popleft().result()


def collect(root, output, workers):
    start = time.perf_counter()
    if not 1 <= workers <= 64 or not stat.S_ISDIR(regular(root).st_mode):
        raise ValueError("Choose a directory and 1 to 64 workers")
    root = root.resolve(strict=True)
    if output.resolve().is_relative_to(root) or output.exists() or output.is_symlink():
        raise ValueError("Choose a new output outside the selection")
    count = total = distinct = 0
    result = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        db = sqlite3.connect(Path(tmp) / "counts.sqlite")
        draft = Path(tmp) / "inventory.tsv"
        try:
            db.execute("CREATE TABLE counts (digest TEXT, size INTEGER, n INTEGER, PRIMARY KEY(digest,size))")
            for digest, size in read(root, workers):
                db.execute("INSERT INTO counts VALUES (?, ?, 1) ON CONFLICT(digest,size) DO UPDATE SET n=n+1",
                           (digest, size))
                count += 1
                total += size
            if not count:
                raise ValueError("Empty selection")
            with draft.open("xb") as f:
                for digest, size, n in db.execute("SELECT digest,size,n FROM counts ORDER BY digest,size"):
                    line = f"{digest}\t{size}\t{n}\n".encode("ascii")
                    f.write(line)
                    result.update(line)
                    distinct += 1
        finally:
            db.close()
        os.link(draft, output)
    return dict(schema="alexandria-local-1", files=count, bytes=total, distinct=distinct,
                inventory_sha256=result.hexdigest(), workers=workers,
                seconds=time.perf_counter() - start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    print(json.dumps(collect(args.root, args.output, args.workers), sort_keys=True))
