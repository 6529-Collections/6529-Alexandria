"""Run with Python 3.12 and requests in a fresh directory. Reuse cache/ for local replay.

The original observation took place on 29 December 2026. A live run replaces both CSVs.
"""

import csv
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

import requests


def get(name, url, head=False):
    p = Path("cache") / name
    if not p.exists():
        r = requests.request("HEAD" if head else "GET", url, timeout=22)
        r.raise_for_status()
        p.write_bytes(r.headers["Content-Length"].encode() if head else r.content)
    return p.read_bytes()


Path("cache").mkdir(exist_ok=True)
base = "https://smithsonian-open-access.s3.amazonaws.com/"


def bucket(prefix):
    args = {"list-type": 2, "prefix": prefix, "max-keys": 1000}
    sizes = {}
    for page in range(20):
        key = prefix.replace("/", "-") + str(page)
        root = ET.fromstring(get(key, base + "?" + urlencode(args)))
        for item in root.findall("{*}Contents"):
            size = int(item.findtext("{*}Size"))
            if size:
                sizes[item.findtext("{*}Key")] = size
        if root.findtext("{*}IsTruncated") == "false":
            break
        args["continuation-token"] = root.findtext("{*}NextContinuationToken")
    print(prefix, len(sizes), sum(sizes.values()), flush=True)
    return len(sizes), sum(sizes.values())


groups = {9: ["3d/"], 297: ["media/saam/", "media/npg/"], 2820: ["media/nmai/"]}
with ThreadPoolExecutor(4) as pool:
    totals = dict(
        zip(
            groups,
            [[pool.submit(bucket, p) for p in group] for group in groups.values()],
        )
    )
eu = "https://download.europeana.eu/"


def package(job):
    folder, name = job
    url = eu + folder + "/" + name
    key = folder.replace("/", "-") + name
    digest = get(key + ".md5", url + ".md5sum").decode().split()[0]
    if not re.fullmatch("[0-9a-fA-F]{32}", digest):
        digest = ""
    size = int(get(key + ".length", url, True))
    return url, size, digest


parts = {6: "dataset/XML", 160: "dataset/TTL", 267: "newspapers/metadata"}
tables = {}
for lead, folder in parts.items():
    listing = get(str(lead) + ".html", eu + folder + "/").decode()
    names = set(re.findall('href="([0-9]+[.]zip(?:[.]md5sum)?)"', listing))
    paired = sorted(n for n in names if n + ".md5sum" in names)
    print(lead, len(paired), flush=True)
    with ThreadPoolExecutor(5) as pool:
        tables[lead] = list(pool.map(package, [(folder, n) for n in paired[:16]]))
    print(lead, sum(x[1] for x in tables[lead]), flush=True)

for i, n in [(558, "09403"), (2006, "1306")]:
    tables[i] = [package(("dataset/XML", n + ".zip"))]
rows = []
for i, prefixes in groups.items():
    values = [f.result() for f in totals[i]]
    url = (
        base
        + "?"
        + urlencode({"list-type": 2, "prefix": prefixes[0], "max-keys": 1000})
    )
    rows.append(
        [
            i,
            "Smithsonian Open Access " + ", ".join(prefixes),
            sum(v[0] for v in values),
            "nonempty S3 objects",
            sum(v[1] for v in values),
            "",
            "",
            url,
            "At most 20 listing pages per prefix. ETags excluded. Link opens first prefix. No object payloads read.",
        ]
    )
with open("packages.csv", "w", newline="", encoding="utf8") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["id", "url", "bytes", "md5"])
    for i, table in tables.items():
        for line in table:
            writer.writerow([i, *line])
        folder = parts.get(i, "dataset/XML")
        scope = {
            558: "Austria, 09403_Ag_AT_ELocal",
            2006: "Poland, 1306_Muzeum_Fotografii_w_Krakowie",
        }.get(i, folder + " up to 16 first paired ZIP names in lexical order")
        url = eu + folder + "/" if i in parts else table[0][0] + ".md5sum"
        rows.append(
            [
                i,
                "Europeana " + scope,
                len(table),
                "ZIP files",
                sum(v[1] for v in table),
                sum(bool(v[2]) for v in table),
                "MD5",
                url,
                "Metadata only. HEAD lengths. Count only 32 hexadecimal digits from .md5sum files. XML and TTL overlap."
                + {
                    558: " Austrian example https://www.europeana.eu/item/09403/https___gams_uni_graz_at_o_beurb_00061_CHO",
                    2006: " Polish example https://www.europeana.eu/item/1306/_1031e5fd63b71e1916c2",
                }.get(i, ""),
            ]
        )
url = "https://iiif.europeana.eu/presentation/446/IT_PI112_MF_673_72_3/manifest"
body = get("san", url)
assert b"San Marino" in body
rows.append(
    [
        2231,
        "San Marino, Biblioteca Universitaria, Pisa, record 446/IT_PI112_MF_673_72_3",
        1,
        "IIIF manifest",
        len(body),
        "",
        "",
        url,
        "Decoded metadata response only. A title match, no geographical attribution or media measurement.",
    ]
)
with open("inventory.csv", "w", newline="", encoding="utf8") as stream:
    writer = csv.writer(stream, lineterminator="\n")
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
    writer.writerows(sorted(rows))
