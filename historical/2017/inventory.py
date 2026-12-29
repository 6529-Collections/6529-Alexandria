"""Audit an existing copy of the 2018 calendar against the Archive file listing."""

import argparse
import hashlib
import json
from pathlib import Path

PREFIX = "initial-ia-timestamp-calendar/"
LISTING = "28855b04082e2abb40ccc7810e159995da796941af8897fdeeb58f57ef9eb326"


def records(files):
    result = {}
    for entry in files:
        if not entry["name"].startswith(PREFIX):
            continue
        name = entry["name"][len(PREFIX):]
        if name in result:
            raise ValueError(f"repeated file: {name}")
        result[name] = (entry["sha1"], int(entry["size"]))
    listing = "".join(f"{digest} {size} {name}\n" for name, (digest, size) in sorted(result.items()))
    if hashlib.sha256(listing.encode()).hexdigest() != LISTING:
        raise ValueError("listing differs from the archived inventory used for this recovery")
    return result


def audit(files, roots):
    total = 0
    for name, (expected, size) in sorted(files.items()):
        copies = [root / name for root in roots if (root / name).is_file()]
        if len(copies) != 1:
            raise ValueError(f"expected one copy of {name}, found {len(copies)}")
        path = copies[0]
        if path.stat().st_size != size:
            raise ValueError(f"size mismatch: {name}")
        old = hashlib.sha1(usedforsecurity=False)
        current = hashlib.sha256()
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                old.update(chunk)
                current.update(chunk)
        if old.hexdigest() != expected:
            raise ValueError(f"archive checksum mismatch: {name}")
        total += size
        yield f"{current.hexdigest()}  {name}\n".encode()
    print(f"Checked {len(files):,} files and {total:,} bytes against the Archive inventory.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path, help="Archive metadata JSON or its files array")
    parser.add_argument("roots", nargs="+", type=Path, help="calendar directories with relative paths intact")
    parser.add_argument("--output", type=Path, help="write a new SHA-256 inventory after verification")
    args = parser.parse_args()
    data = json.loads(args.metadata.read_bytes())
    files = records(data if isinstance(data, list) else data["files"])
    manifest = b"".join(audit(files, args.roots))
    if args.output:
        with args.output.open("xb") as target:
            target.write(manifest)
    print("SHA-256 of the new inventory:", hashlib.sha256(manifest).hexdigest())


if __name__ == "__main__":
    main()
