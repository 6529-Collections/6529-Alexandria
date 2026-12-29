"""Run with Python 3.12 and requests. Read metadata only, plus the last 64 KiB of a ZIP."""

import csv
import io
import re
import zipfile
from pathlib import Path

import requests

results = []
files = []
samples = []


def get(url):
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.json()


def write(name, header, rows):
    with Path(name).open("w", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


url = (
    "https://nlsfoundry.s3.amazonaws.com/metadata/nls-catalogue-published-material.zip"
)
with requests.get(url, headers={"Range": "bytes=-65536"}, stream=True, timeout=35) as r:
    assert r.status_code == 206
    length = int(r.headers["Content-Range"].split("/")[-1])
    data = r.content
    assert len(data) == 65536
with zipfile.ZipFile(io.BytesIO(data)) as z:
    members = [e for e in z.infolist() if not e.is_dir()]
    for e in members:
        files.append([49, e.filename, e.file_size, "CRC32", f"{e.CRC:08x}"])
results.append(
    [
        49,
        "live",
        "Data Foundry catalogue of published material ZIP",
        len(members),
        "non-directory members",
        length,
        len(members),
        "CRC32",
        url,
        f"Archive length from Content-Range. ZIP directory reports controls on {sum(e.file_size for e in members)} uncompressed bytes. CRCs cover members only. Includes metadata and ancillary files.",
    ]
)

url = "https://api.github.com/repos/statelibraryvic/opendata/git/trees/080a8ab72ffd7f2b91a8746247bc0d0b212703c7?recursive=1"
tree = get(url)
assert not tree["truncated"]
items = [e for e in tree["tree"] if e["type"] == "blob" and e["path"].endswith(".csv")]
for item in items:
    assert re.fullmatch("[0-9a-f]{40}", item["sha"])
    files.append([565, item["path"], item["size"], "Git blob SHA-1", item["sha"]])
results.append(
    [
        565,
        "live",
        "State Library Victoria opendata repository CSV exports",
        len(items),
        "CSV files",
        sum(e["size"] for e in items),
        len(items),
        "Git blob SHA-1",
        url,
        "Git identifiers cover the blob header plus file bytes. Excludes README and linked images.",
    ]
)

url = "https://www.data.qld.gov.au/api/3/action/package_show?id=queensland-state-archives-digitised-collection"
resource = next(
    r
    for r in get(url)["result"]["resources"]
    if r["id"] == "2bd374bc-ca0d-4903-ba54-11109f91cb88"
)
link = resource["url"]
assert link.startswith("https://www.data.qld.gov.au/")
head = requests.head(link, timeout=25, allow_redirects=True)
assert head.status_code == 200 and "csv" in head.headers["Content-Type"]
results.append(
    [
        2636,
        "live",
        "Queensland State Archives digitised collection index",
        1,
        "CSV file",
        int(head.headers["Content-Length"]),
        0 if not resource.get("hash") else "",
        "",
        link,
        "Content-Length of the CSV index. Excludes the images it references. CKAN resource hash field checked.",
    ]
)

for lead, query in [
    (104, "keyword=Australia"),
    (2021, "category=newspaper&l-articleType=Article&keyword=Pitcairn"),
]:
    url = "https://api.trove.nla.gov.au/v3/result?" + query
    response = requests.get(url, timeout=25)
    assert response.status_code == 401 and "API key" in response.text
    results.append(
        [
            lead,
            "restricted",
            "Trove v3 public search request",
            "",
            "",
            "",
            "",
            "",
            url,
            "HTTP 401 requesting an API key. No records obtained. No confirmation of matches to the search term.",
        ]
    )

url = "https://api.digitalnz.org/v3/records.json?per_page=100"
for page in [1, 25, 50, 75, 100]:
    link = url + "&page=" + str(page)
    r = requests.get(link, timeout=25)
    r.raise_for_status()
    q = r.json()["search"]
    assert q["page"] == page and len(q["results"]) == 100
    samples.append([page, 100, len(r.content), q["result_count"], link])
results.append(
    [
        1941,
        "live",
        "DigitalNZ v3 unfiltered metadata search, pages 1, 25, 50, 75 and 100",
        sum(e[1] for e in samples),
        "returned rows",
        sum(e[2] for e in samples),
        "",
        "",
        url,
        f"Decoded JSON responses including envelopes. First page reports {samples[0][3]} results. Early pages only. Excludes linked media.",
    ]
)
write("files.csv", ["id", "file", "bytes", "algorithm", "digest"], files)
write("samples.csv", ["page", "rows", "bytes", "total_results", "url"], samples)
write(
    "results.csv",
    [
        "id",
        "status",
        "scope",
        "items",
        "unit",
        "bytes",
        "hash_count",
        "algorithm",
        "url",
        "notes",
    ],
    sorted(results),
)
