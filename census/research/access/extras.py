"""Read one Archive file list and export the Sanborn key list without reading media."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import requests


def write(name, headers, rows):
    with Path(name).open("x", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


def fetch(url):
    r = requests.get(url, timeout=90)
    r.raise_for_status()
    return r.content


def main():
    raw = (
        Path(sys.argv[1]).read_bytes()
        if len(sys.argv) > 1
        else fetch("https://loc-sanborn-maps.s3.amazonaws.com/manifest.json")
    )
    print("Sanborn input SHA-256", hashlib.sha256(raw).hexdigest())
    m = json.loads(raw)
    assert m["cols"] == ["filename", "item_id", "md5", "size", "object_key"]
    sizes = {}
    digests = {}
    for _, _, md5, n, key in m["rows"]:
        assert sizes.setdefault(key, int(n)) == int(n)
        if md5:
            assert re.fullmatch("[0-9a-f]{32}", md5)
            assert digests.setdefault(key, md5) == md5
    assert sizes.keys() == digests.keys()
    write(
        "sanborn.csv",
        ["key", "bytes", "md5"],
        ((k, sizes[k], digests[k]) for k in sorted(sizes)),
    )
    print(
        "Sanborn table SHA-256",
        hashlib.sha256(Path("sanborn.csv").read_bytes()).hexdigest(),
    )
    ia = json.loads(fetch("https://archive.org/metadata/DPRKTexts/files"))["result"]
    rows = []
    for r in ia:
        if (
            r.get("source") != "original"
            or r.get("private")
            or not r.get("size")
            or not r["name"].lower().endswith(".pdf")
        ):
            continue
        assert re.fullmatch("[a-f0-9]{32}", r["md5"]) and re.fullmatch(
            "[a-f0-9]{40}", r["sha1"]
        )
        rows.append((r["name"], int(r["size"]), r["md5"], r["sha1"]))
    assert rows and len(rows) == len({r[0] for r in rows})
    write("originals.csv", ["file", "bytes", "md5", "sha1"], sorted(rows))
    print(len(rows), sum(r[1] for r in rows))


if __name__ == "__main__":
    main()
