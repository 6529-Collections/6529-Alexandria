"""Compare a local Met CSV with the published Git LFS pointer and optional API responses."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

DIGEST = "efa7b5a4036bac0d28d416f749d144c635a9fe81fee4c61c94e3670ed8031329"


def show(ids):
    digest = hashlib.sha256()
    for number in sorted(ids):
        digest.update(f"{number}\n".encode("ascii"))
    print("Unique IDs", len(ids), "sorted SHA-256", digest.hexdigest())


def catalogue(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("CSV differs from the pinned release")
    csv.field_size_limit(64 * 1024 * 1024)
    ids = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        column = header.index("Object ID")
        for row in reader:
            if len(row) != len(header):
                raise ValueError("Unexpected column count")
            number = int(row[column])
            if number in ids:
                raise ValueError("Repeated CSV identifier")
            ids.add(number)
    show(ids)
    return ids


def compare(ids, path):
    data = path.read_bytes()
    print("Response SHA-256", hashlib.sha256(data).hexdigest())
    response = json.loads(data)
    values = response["objectIDs"]
    current = set(values)
    if len(current) != len(values) or len(values) != response["total"]:
        raise ValueError("Repeated identifier or inconsistent count")
    show(current)
    for label, diff in (("API only", current - ids), ("CSV only", ids - current)):
        print(label, len(diff), "first ten", sorted(diff)[:10])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("responses", nargs="*", type=Path)
    args = parser.parse_args()
    base = catalogue(args.csv)
    for item in args.responses:
        compare(base, item)
