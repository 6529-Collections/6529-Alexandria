"""Read public OpenStreetMap metadata for three December 2026 snapshots."""

import csv
import hashlib
import re
from pathlib import Path

import requests

base = "https://planet.openstreetmap.org/pbf/"
rows = []
for day in (261207, 261214, 261221):
    name = f"planet-{day}.osm.pbf"
    url = base + name
    checksum = requests.get(url + ".md5", timeout=45)
    checksum.raise_for_status()
    md5, filename = checksum.text.split()
    assert filename == name and re.fullmatch("[a-f0-9]{32}", md5)
    torrent = requests.get(url + ".torrent", timeout=45)
    torrent.raise_for_status()
    data = torrent.content
    match = re.search(
        rb"4:infod6:lengthi(\d+)e4:name21:"
        + re.escape(name.encode())
        + rb"12:piece lengthi(\d+)e6:pieces(\d+):",
        data,
    )
    assert match
    size, chunk, length = map(int, match.groups())
    pieces = data[match.end() : match.end() + length]
    assert len(pieces) == length == 20 * ((size + chunk - 1) // chunk)
    rows.append(
        [url, size, md5, chunk, length // 20, hashlib.sha256(pieces).hexdigest()]
    )
with Path("snapshots.csv").open("w", newline="", encoding="utf8") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        ["url", "bytes", "md5", "piece_bytes", "sha1_count", "piece_list_sha256"]
    )
    writer.writerows(rows)
with Path("inventory.csv").open("w", newline="", encoding="utf8") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "scope",
            "items",
            "unit",
            "bytes",
            "digest_count",
            "algorithm",
            "url",
            "notes",
        ]
    )
    writer.writerow(
        [
            385,
            "OpenStreetMap planet PBF snapshots for 7, 14 and 21 December 2026",
            3,
            "snapshots",
            sum(row[1] for row in rows),
            3,
            "MD5",
            base,
            "Overlapping versions. See snapshots.csv for the .md5 values and lengths from .torrent metadata. The local SHA-256 covers concatenated binary piece hashes only.",
        ]
    )
