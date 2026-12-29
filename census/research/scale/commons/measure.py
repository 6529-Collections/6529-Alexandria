"""Measure current files in scoped Commons categories. No media bytes are requested."""

import csv
import hashlib
import json
import re
import time
from pathlib import Path

import requests

CATEGORIES = {
    150: "Images from Wiki Loves Monuments 2025 in Sweden",
    151: "Images from Wiki Loves Monuments 2025 in Poland",
    152: "Images from Wiki Loves Monuments 2025 in Germany",
    153: "Images from Wiki Loves Monuments 2025 in the United Kingdom",
    155: "Images from the Rijksmuseum",
    1876: "Historical images of Norfolk Island",
    2105: "Books donated by Historical Archive in Pirot",
    2159: "Cultural heritage monuments in Sudan",
}
session = requests.Session()
session.headers["User-Agent"] = (
    "AlexandriaCensus/1.0 (https://github.com/6529-Collections/alexandria)"
)
ROOT = Path("cache")
ROOT.mkdir(exist_ok=True)


def fetch(lead, index, name, extra):
    path = ROOT / f"{lead}-{index:03d}.json"
    params = {
        "action": "query",
        "generator": "categorymembers",
        "gcmtitle": "Category:" + name,
        "gcmtype": "file",
        "gcmlimit": 500,
        "prop": "imageinfo",
        "iiprop": "size|sha1",
        "format": "json",
        "maxlag": 5,
    }
    params.update(extra)
    if not path.exists():
        for attempt in range(4):
            time.sleep(0.45)
            response = session.get(
                "https://commons.wikimedia.org/w/api.php", params=params, timeout=40
            )
            if response.status_code in (429, 502, 503, 504):
                time.sleep(
                    max(10 * (attempt + 1), int(response.headers.get("retry-after", 0)))
                )
                continue
            response.raise_for_status()
            if response.json().get("error", {}).get("code") == "maxlag":
                time.sleep(10)
                continue
            if "error" in response.json():
                raise ValueError(response.json()["error"])
            path.write_bytes(response.content)
            break
    return path.read_bytes()


def measure(lead, name):
    files = {}
    hashes = set()
    extra = {}
    missing = 0
    for index in range(600):
        raw = fetch(lead, index, name, extra)
        page = json.loads(raw)
        for obj in page.get("query", {}).get("pages", {}).values():
            fileinfo = obj.get("imageinfo", [{}])[0]
            if not fileinfo.get("size") or not re.fullmatch(
                "[0-9a-f]{40}", fileinfo.get("sha1", "")
            ):
                missing += 1
                continue
            files[obj["pageid"]] = (fileinfo["size"], fileinfo["sha1"])
            hashes.add(fileinfo["sha1"])
        if index % 20 == 0:
            print(lead, index, len(files), flush=True)
        if not page.get("continue"):
            if not files:
                raise ValueError("No files")
            total = sum(size for size, _ in files.values())
            with (ROOT / f"{lead}.tsv").open("wb") as target:
                for key, (size, digest) in sorted(files.items()):
                    target.write(f"{key}\t{size}\t{digest}\n".encode())
            print(lead, len(files), total, len(hashes), missing, flush=True)
            return [
                lead,
                name,
                len(files),
                total,
                len(hashes),
                missing,
                hashlib.sha256((ROOT / f"{lead}.tsv").read_bytes()).hexdigest(),
            ]
        extra = page["continue"]
    raise ValueError("Too many pages")


def union(leads):
    files = {}
    for lead in leads:
        for line in (ROOT / f"{lead}.tsv").read_text(encoding="utf8").splitlines():
            page, size, digest = line.split()
            current = (int(size), digest)
            if files.setdefault(page, current) != current:
                raise ValueError("Conflicting observations for one page")
    return (
        len(files),
        sum(v[0] for v in files.values()),
        len({v[1] for v in files.values()}),
    )


if __name__ == "__main__":
    measurements = [measure(lead, name) for lead, name in CATEGORIES.items()]
    print(
        "Four national categories (pages, bytes, distinct SHA-1)",
        union(range(150, 154)),
    )
    print("All categories (pages, bytes, distinct SHA-1)", union(CATEGORIES))
    with Path("measured.csv").open("w", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "id",
                "category",
                "files",
                "bytes",
                "distinct_sha1",
                "omitted",
                "tsv_sha256",
            ]
        )
        writer.writerows(measurements)
