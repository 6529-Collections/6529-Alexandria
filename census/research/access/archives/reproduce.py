"""Read archive metadata with Python 3.12 and requests in a fresh directory."""

import csv
import json
import re
from pathlib import Path

import requests

rows = []
files = []
session = requests.Session()


def get(name, url):
    p = Path("cache") / name
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        response = session.get(url, timeout=35)
        response.raise_for_status()
        p.write_bytes(response.content)
    return p.read_bytes()


def add(i, title, n, unit, size, url, note, hashed=False):
    rows.append(
        [
            i,
            "live",
            title,
            n,
            unit,
            size,
            1 if hashed else "",
            "SHA-1 and MD5" if hashed else "",
            url,
            note,
        ]
    )


uk = "https://discovery.nationalarchives.gov.uk/API/records/v1/details/C12269323"
data = get("uk2", uk)
uk_record = json.loads(data)
assert (
    uk_record["citableReference"] == "FCO 141"
    and "British Indian Ocean Territories (BIOT)" in uk_record["arrangement"]
)
add(
    1373,
    "UK National Archives FCO 141 series description",
    1,
    "catalogue response",
    len(data),
    uk,
    "Decoded JSON for the whole series description mentioning BIOT. Excludes child records and media.",
)

base = "https://nara-national-archives-catalog.s3.amazonaws.com/"
authority = (
    base + "authority-records/geographic-reference/geographic-reference-307.jsonl"
)
hit = [
    line
    for line in get("geographic-reference-307.jsonl", authority).splitlines()
    if json.loads(line)["record"]["naId"] == 10037202
]
assert len(hit) == 1
place = json.loads(hit[0])["record"]
assert "Diego Garcia" in place["heading"]
add(
    1376,
    "NARA Diego Garcia geographic authority 10037202",
    1,
    "authority record",
    len(hit[0]),
    authority,
    f"Public bulk metadata alternative to the keyed API. One JSON line excluding newline. Its {place['linkCounts']['totalDescriptions']} linked descriptions are outside this count.",
)

rg = base + "descriptions/record-groups/rg_330/rg_330-1.jsonl"
selected = [
    line
    for line in get("rg", rg).splitlines()
    if "Korea" in json.loads(line)["record"].get("title", "")
]
assert selected
add(
    1514,
    "NARA RG 330 titles containing Korea in shard 1",
    len(selected),
    "catalogue records",
    sum(map(len, selected)),
    rg,
    "Public bulk alternative to the keyed API. Case-sensitive substring. JSON line bytes exclude line endings. Includes postwar material. No scans or other shards counted.",
)

rows.append(
    [
        1954,
        "documented",
        "Qatar Digital Library IIIF presentation manifests",
        "",
        "",
        "",
        "",
        "",
        "https://www.qdl.qa/en/image-options",
        "HTTP 403 for the instructions and four manifest examples. No Oman-specific inventory confirmed.",
    ]
)

ia = "https://archive.org/metadata/schoolinginsouth0000evan"
f = next(
    file
    for file in json.loads(get("ia", ia))["files"]
    if file["name"] == "schoolinginsouth0000evan_orig_jp2.tar"
)
assert f["source"] == "original" and f["private"] == "true"
for k, length in [("sha1", 40), ("md5", 32)]:
    assert re.fullmatch("[a-f0-9]{" + str(length) + "}", f[k])
files.append([2186, f["name"], f["size"], f["sha1"], f["md5"], ia])
add(
    2186,
    "Internet Archive original JP2 package for Schooling in the South Atlantic Islands",
    1,
    "restricted TAR package",
    f["size"],
    ia,
    "Public metadata for one restricted book package covering several islands. No file download or independent digest check.",
    True,
)

base = "https://eap.bl.uk/archive-file/EAP914-1-"
total = 0
canvases = set()
parts = ["1-2-1", "1-6-1", "1-6-3", "2-1-1", "2-1-2"]
for part in parts:
    data = get("bl" + part, base + part + "/manifest")
    manifest = json.loads(data)
    assert manifest["id"] == base + part + "/manifest"
    for canvas in manifest["items"]:
        assert canvas["type"] == "Canvas" and canvas["id"] not in canvases
        canvases.add(canvas["id"])
    total += len(data)
add(
    2319,
    "British Library EAP914/1 Turks and Caicos five IIIF manifests",
    len(canvases),
    "IIIF canvases",
    total,
    base + parts[0] + "/manifest",
    "Decoded JSON only. URL points to first manifest. File suffixes "
    + ", ".join(parts)
    + ". Excludes image bytes.",
)

for filename, cols, values in [
    (
        "results.csv",
        "id,status,scope,items,unit,bytes,hash_count,algorithm,url,notes",
        rows,
    ),
    ("files.csv", "id,file,bytes,sha1,md5,url", files),
]:
    with Path(filename).open("w", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(cols.split(","))
        writer.writerows(values)
