"""Compare direct Commons category membership with the initial Internet Archive journal."""

import csv
import hashlib
import struct
import sys
from pathlib import Path

N = 554_319_993
JOURNAL = "51308446198a1438d6e4e2ce72d6abca60090825a17931498796d07d5c5ed613"
CONTROL = bytes.fromhex("e48464547a11197e18f864c4364dee29224c07e4")


def scan(source, wanted):
    total = hashlib.sha256()
    found = {}
    start = 0
    with source.open("rb") as stream:
        while start < N:
            n = min(524288, N - start)
            chunk = stream.read(n * 20)
            if len(chunk) != n * 20:
                raise ValueError("Truncated journal")
            total.update(chunk)
            for i, (digest,) in enumerate(struct.iter_unpack("20s", chunk), start):
                if digest in wanted:
                    found.setdefault(digest, i)
            start += n
        # Verify the entire input but leave the later entries out of the comparison.
        while chunk := stream.read(1024 * 1024):
            total.update(chunk)
    if total.hexdigest() != JOURNAL:
        raise ValueError("Unexpected journal digest")
    if found.get(CONTROL) != 56_630_749:
        raise ValueError("Detroit control missing or at a different index")
    return found


def main():
    groups = {}
    with Path(__file__).with_name("files.csv").open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            digest = bytes.fromhex(row["sha1"])
            if len(digest) != 20:
                raise ValueError("Expected a 20-byte digest")
            groups.setdefault(row["id"], set()).add(digest)
    found = scan(Path(sys.argv[1]), {CONTROL}.union(*groups.values()))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["id", "checked", "matched"])
    for group, values in groups.items():
        out.writerow([group, len(values), len(values.intersection(found))])
        for digest in sorted(values.intersection(found)):
            print(group, digest.hex(), found[digest], file=sys.stderr)


if __name__ == "__main__":
    main()
