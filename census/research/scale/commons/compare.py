"""Check the measured Commons files with the existing Alexandria journal reader."""

import csv
import hashlib
import runpy
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
reader = runpy.run_path(sys.argv[2])
groups = {}
with (base / "files.csv").open(encoding="utf8") as source:
    for row in csv.DictReader(source):
        digest = bytes.fromhex(row["sha1"])
        if len(digest) != 20:
            raise ValueError("Expected a SHA-1 digest")
        lead = row["id"]
        for group in [lead, "all"] + (
            ["154"] if lead in ("150", "151", "152", "153") else []
        ):
            files = groups.setdefault(group, {})
            value = (digest, int(row["bytes"]))
            if files.setdefault(int(row["pageid"]), value) != value:
                raise ValueError("Conflicting metadata for a page")

with (base / "measured.csv").open(encoding="utf8") as source:
    expected = {row["id"]: row["tsv_sha256"] for row in csv.DictReader(source)}
if set(groups) != set(expected) | {"all", "154"}:
    raise ValueError("Unexpected set of categories")
for lead, checksum in expected.items():
    table = hashlib.sha256()
    for page, (digest, size) in sorted(groups[lead].items()):
        table.update(f"{page}\t{size}\t{digest.hex()}\n".encode())
    if table.hexdigest() != checksum:
        raise ValueError(f"Changed category input for {lead}")

wanted = {d for d, size in groups["all"].values()}
found = reader["scan"](Path(sys.argv[1]), wanted | {reader["CONTROL"]})
with (base / "overlap.csv").open("w", encoding="utf8", newline="") as output:
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "pages",
            "distinct_sha1",
            "matched_pages",
            "matched_sha1",
            "matched_bytes",
        ]
    )
    for group in sorted(groups, key=lambda key: 99999 if key == "all" else int(key)):
        files = groups[group]
        distinct = {digest for digest, size in files.values()}
        matched = [size for digest, size in files.values() if digest in found]
        writer.writerow(
            [
                group,
                len(files),
                len(distinct),
                len(matched),
                len(distinct.intersection(found)),
                sum(matched),
            ]
        )
with (base / "matches.csv").open("w", encoding="utf8", newline="") as output:
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["sha1", "first_journal_index"])
    for digest in sorted(wanted.intersection(found)):
        writer.writerow([digest.hex(), found[digest]])
