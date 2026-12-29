"""Collect file-level measurements for four live routes. Use Python 3.12 and requests."""

import csv
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests


def get(url):
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r


def write(name, header, rows):
    with Path(name).open("w", newline="", encoding="utf8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def original_files(u):
    data = get(u).json()
    return [
        (
            2598,
            f["uuid"],
            f["sizeBytes"],
            f["checkSum"]["checkSumAlgorithm"],
            f["checkSum"]["value"],
            u,
        )
        for b in data["_embedded"]["bundles"]
        if b["name"] == "ORIGINAL"
        for f in b["_embedded"]["bitstreams"]["_embedded"]["bitstreams"]
    ]


def hungary(u):
    r = requests.head(u, timeout=30)
    if (
        r.status_code == 200
        and "Content-Length" in r.headers
        and "pdf" in r.headers.get("Content-Type", "")
    ):
        return (1325, u.split("/")[-3], int(r.headers["Content-Length"]), "", "", u)
    return None


real = "https://real.mtak.hu/cgi/oai2?verb=ListRecords&metadataPrefix=oai_dc"
sorer = (
    "https://sorer.somaliren.org.so/api/records/?communities=mu-research-unit&size=100"
)
zambia = "https://dspace.unza.zm/server/api/discover/search/objects?size=10"
with ThreadPoolExecutor(6) as pool:
    links = list(
        dict.fromkeys(
            re.findall(
                r"https://real\.mtak\.hu/[0-9]+/1/[A-Za-z0-9_.%-]+\.pdf", get(real).text
            )
        )
    )[:20]
    files = [row for row in pool.map(hungary, links) if row]
    items = get(zambia).json()["_embedded"]["searchResult"]["_embedded"]["objects"]
    urls = [
        r["_embedded"]["indexableObject"]["_links"]["bundles"]["href"]
        + "?embed=bitstreams"
        for r in items
    ]
    assert all(
        re.fullmatch(
            r"https://dspace\.unza\.zm/server/api/core/items/[a-f0-9-]+/bundles\?embed=bitstreams",
            url,
        )
        for url in urls
    )
    for batch in pool.map(original_files, urls):
        files.extend(batch)

seen = set()
for page in (1, 2):
    data = get(sorer + "&page=" + str(page)).json()["hits"]
    for entry in data["hits"]:
        assert {"id": "mu-research-unit"} in entry["metadata"]["communities"]
        assert entry["id"] not in seen
        seen.add(entry["id"])
        for f in entry.get("files", []):
            assert f["checksum"].startswith("md5:")
            files.append(
                (
                    2246,
                    entry["id"],
                    f["size"],
                    "MD5",
                    f["checksum"][4:],
                    f["links"]["self"],
                )
            )
assert len(seen) == data["total"]
for i, key, size, algo, h, u in files:
    assert size > 0
    if i != 1325:
        assert algo == "MD5" and re.fullmatch("[a-fA-F0-9]{32}", h)
write(
    "files.csv",
    ["id", "record_or_bitstream", "bytes", "algorithm", "digest", "url"],
    sorted(files),
)
for i in (1325, 2246, 2598):
    group = [f for f in files if f[0] == i]
    print(i, len(group), sum(f[2] for f in group), sum(bool(f[4]) for f in group))

digi = get(
    "https://digi.kansalliskirjasto.fi/interfaces/OAI-PMH?verb=ListRecords&metadataPrefix=oai_dc&set=col-1181:col-1284"
).content
root = ET.fromstring(digi)
records = root.findall(".//{*}record")
assert records and root.find(".//{*}resumptionToken") is None
print(1058, len(records), len(digi))
