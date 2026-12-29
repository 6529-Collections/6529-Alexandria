"""Measure metadata responses, serializing complete public records as compact UTF-8 JSON Lines."""

import csv
import hashlib
import json
import sys
import time
from urllib.request import Request, urlopen


def measure(scope, unit, url, key, id_field):
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "Alexandria-catalogue-sample/1.0",
        },
    )
    with urlopen(request, timeout=30) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("Response too large")
    entries = json.loads(data)[key]
    if key == "record":
        entries = [entries]
    if not entries or len({entry[id_field] for entry in entries}) != len(entries):
        raise ValueError("Missing or repeated identifiers")
    content = b"".join(
        json.dumps(
            item,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        + b"\n"
        for item in entries
    )
    return [
        scope,
        unit,
        "UTF-8 JSONL",
        len(entries),
        len(content),
        hashlib.sha256(content).hexdigest(),
        url,
        "Local sample digest. Complete returned records without response envelope.",
    ]


def main():
    rows = []
    for work in ("OL45804W", "OL66534W", "OL27448W", "OL82563W"):
        rows.append(
            measure(
                "Open Library " + work,
                "edition",
                f"https://openlibrary.org/works/{work}/editions.json?limit=30",
                "entries",
                "key",
            )
        )
        time.sleep(1.1)
    for offset in (0, 15000, 30000, 45000, 60000):
        rows.append(
            measure(
                f"Cleveland offset {offset}",
                "museum object",
                f"https://openaccess-api.clevelandart.org/api/artworks/?limit=50&skip={offset}",
                "data",
                "id",
            )
        )
        time.sleep(1)
    for object_id in ("O507242", "O507241", "O507240", "O507239", "O507238"):
        rows.append(
            measure(
                "V&A " + object_id,
                "museum object",
                f"https://api.vam.ac.uk/v2/object/{object_id}",
                "record",
                "systemNumber",
            )
        )
        time.sleep(1)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        ["scope", "unit", "encoding", "records", "bytes", "sha256", "url", "notes"]
    )
    out.writerows(rows)


if __name__ == "__main__":
    main()
