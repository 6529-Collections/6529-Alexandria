"""Collect public US catalogue responses, transfer lengths and publisher checksums."""

import base64
import csv
import json
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import requests

results = []
files = []


def add(i, title, n, unit, size, count, algo, url, note):
    results.append([i, "live", title, n, unit, size, count, algo, url, note])


def get(url):
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    return r.content


def length(url):
    with requests.get(
        url,
        headers={"Accept-Encoding": "identity", "Range": "bytes=0-0"},
        stream=True,
        timeout=30,
    ) as r:
        assert r.status_code == 206
        return int(re.fullmatch(r"bytes 0-0/(\d+)", r.headers["Content-Range"])[1])


def nara():
    base = "https://nara-national-archives-catalog.s3.amazonaws.com/"
    url = base + "?list-type=2&prefix=zip/"
    root = ET.fromstring(get(url))
    assert root.findtext("{*}IsTruncated") == "false"
    objects = {
        r.findtext("{*}Key"): int(r.findtext("{*}Size"))
        for r in root.findall("{*}Contents")
        if int(r.findtext("{*}Size")) > 0
    }

    def header(key):
        link = base + quote(key)
        r = requests.head(link, headers={"x-amz-checksum-mode": "ENABLED"}, timeout=30)
        r.raise_for_status()
        assert int(r.headers["Content-Length"]) == objects[key]
        digest = ""
        if r.headers.get("x-amz-checksum-type") == "FULL_OBJECT":
            digest = r.headers["x-amz-checksum-crc64nvme"]
            assert len(base64.b64decode(digest, validate=True)) == 8
        return [100, link, objects[key], "CRC64NVME" if digest else "", digest]

    with ThreadPoolExecutor(8) as p:
        rows = list(p.map(header, sorted(objects)))
    files.extend(rows)
    add(
        100,
        "NARA public catalogue export under zip/",
        len(objects),
        "nonempty objects",
        sum(objects.values()),
        sum(bool(r[-1]) for r in rows),
        "CRC64NVME",
        url,
        "Public bulk alternative to catalogue API. Includes JSONL and alternate formats. Full-object Base64 headers only. No ETags or payload checks.",
    )


def sanborn():
    url = "https://loc-sanborn-maps.s3.amazonaws.com/manifest.json"
    manifest = json.loads(get(url))
    assert manifest["cols"] == ["filename", "item_id", "md5", "size", "object_key"]
    sizes = {}
    digests = {}
    for filename, item, md5, n, key in manifest["rows"]:
        assert sizes.setdefault(key, n) == n
        if md5:
            assert re.fullmatch("[0-9a-f]{32}", md5)
            assert digests.setdefault(key, md5) == md5
    assert sizes.keys() == digests.keys()
    for key in sorted(sizes)[:50]:
        files.append([223, key, sizes[key], "MD5", digests[key]])
    add(
        223,
        "Library of Congress Sanborn Maps manifest",
        len(sizes),
        "distinct object keys",
        sum(sizes.values()),
        len(digests),
        "MD5",
        url,
        f"{len(manifest['rows'])} rows. Repeated keys agree in size. Ignore blank digests where another row supplies the value. {len(set(digests.values()))} distinct MD5s. Includes side files. First 50 sorted keys in files.csv. No media read.",
    )


def other():
    url = "https://www.loc.gov/collections/?fo=json&c=5"
    data = get(url)
    obj = json.loads(data)
    add(
        31,
        "Library of Congress collections JSON, first page",
        len(obj["results"]),
        "collection entries",
        len(data),
        "",
        "",
        url,
        f"Decoded response only. Pagination reports {obj['pagination']['total']} results for this query. Excludes files and other pages.",
    )
    url = "https://texashistory.unt.edu/explore/collections/UTAM/opensearch/?q=&pw=1&format=json"
    data = get(url)
    obj = json.loads(data)["feed"]
    add(
        226,
        "University of Texas at Arlington UTAM OpenSearch, first page",
        len(obj["entry"]),
        "entries",
        len(data),
        "",
        "",
        url,
        "Decoded JSON response only. Excludes map images and other pages.",
    )
    url = "https://www2.census.gov/programs-surveys/susb/datasets/2023/msa_3digitnaics_2023.txt"
    add(
        409,
        "2023 SUSB metropolitan areas at three-digit NAICS",
        1,
        "text file",
        length(url),
        "",
        "",
        url,
        "HTTP Content-Range. Same release as the earlier census.",
    )
    url = "https://pubs.usgs.gov/pubs-services/publication/?q=Saipan&mimeType=json&page_size=10"
    record = next(
        r for r in json.loads(get(url))["records"] if r["indexId"] == "pp1879v2D"
    )
    pdf = "https://pubs.usgs.gov/pp/1879/v2/d/pp1879v2d.pdf"
    assert any(x["url"] == pdf for x in record["links"])
    add(
        2771,
        "USGS Professional Paper 1879 volume 2 chapter D, Saipan",
        1,
        "PDF",
        length(pdf),
        "",
        "",
        url,
        "One report via USGS Publications Warehouse. HTTP Content-Range for " + pdf,
    )
    url = "https://www.govinfo.gov/bulkdata/FR/2025/FR-2025.zip"
    r = requests.head(url, timeout=30)
    assert r.status_code == 200
    add(
        2813,
        "Federal Register 2025 ZIP",
        1,
        "archive",
        int(r.headers["Content-Length"]),
        "",
        "",
        url,
        "Annual bulk export. HTTP Content-Length only. Same package as lead 383.",
    )


def write(name, fields, rows):
    with Path(name).open("w", encoding="utf8", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(fields.split(","))
        w.writerows(sorted(rows))


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as p:
        tasks = [p.submit(fn) for fn in (nara, sanborn, other)]
        for t in tasks:
            t.result()
    write(
        "results.csv",
        "id,status,scope,items,unit,bytes,hash_count,algorithm,url,notes",
        results,
    )
    write("files.csv", "id,key_or_url,bytes,algorithm,digest", files)
