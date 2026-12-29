import csv
import datetime
import gzip
import json
import pathlib

import requests

sources = json.loads(pathlib.Path("sources.json").read_text())
rows = []
today = datetime.datetime.now(datetime.UTC).date()


def add(
    ids,
    scope,
    key,
    size="",
    count="",
    unit="",
    access="HTTP download",
    hashes="",
    note="",
    estimate="",
):
    for i in ids:
        rows.append(
            (
                i,
                scope,
                count,
                unit,
                size,
                f"{size / 1e12:.12f}" if size else estimate,
                access,
                hashes,
                sources[key],
                f"{today} UTC. {note}".strip(),
            )
        )


def get(key):
    with requests.get(sources[key], timeout=30, stream=True) as response:
        response.raise_for_status()
        data = response.raw.read(2000001, decode_content=True)
        assert len(data) <= 2000000
        return data if key == "cc" else json.loads(data)


def head(url):
    response = requests.head(
        url,
        allow_redirects=True,
        headers={"Accept-Encoding": "identity", "x-amz-checksum-mode": "ENABLED"},
        timeout=30,
    )
    assert (
        response.status_code == 200 and "html" not in response.headers["Content-Type"]
    )
    return response.headers


graph = get("zen")
files = graph["files"]
assert graph["metadata"]["version"] == "12.0.0" and len(files) == 70
with open("openaire.tsv", "w", newline="", encoding="utf8") as f:
    out = csv.writer(f, delimiter="\t", lineterminator="\n")
    out.writerow(["filename", "bytes", "checksum"])
    for item in files:
        assert item["checksum"].startswith("md5:")
        out.writerow([item["key"], item["size"], item["checksum"]])
add(
    [82],
    "OpenAIRE Graph 12.0.0",
    "zen",
    sum(item["size"] for item in files),
    len(files),
    "files",
    "Zenodo bulk files",
    "MD5 per file including datasource.tar "
    + next(item["checksum"] for item in files if item["key"] == "datasource.tar"),
    "All files in release 23496168. File count excludes internal entity counts.",
)
add(
    [67],
    "Zenodo public community search",
    "zencom",
    count=get("zencom")["hits"]["total"],
    unit="communities",
    access="REST API",
    note="Search hits count communities, not deposits.",
)
add(
    [65, 72],
    "Harvard Dataverse dataset metric",
    "harvard",
    count=get("harvard")["data"]["count"],
    unit="datasets",
    access="REST API",
    note="IDs 65 and 72 share a single inventory.",
)
sample = next(x for x in get("fig")["files"] if x["id"] == 73127929)
assert sample["computed_md5"] == sample["supplied_md5"]
add(
    [68],
    "Figshare sample file 73127929 only",
    "fig",
    sample["size"],
    hashes="MD5 " + sample["computed_md5"],
    note="Computed and supplied MD5 agree for this sample. No repository total inferred.",
)
hathi = next(x for x in get("hathi") if x["filename"] == "hathi_full_20261201.txt.gz")
add(
    [5, 37, 2817],
    "HathiFiles full catalogue 2026-12-01",
    "hathi",
    hathi["size"],
    note="Compressed metadata only. IDs 5, 37 and 2817 share the same file.",
)
pairs = []
for name in ["authorities", "descriptions"]:
    headers = head(
        sources["nara"].split("?")[0] + f"zip/nac_export_{name}_2026-09-14.zip"
    )
    pairs.append(
        (name, int(headers["Content-Length"]), headers["x-amz-checksum-crc64nvme"])
    )
add(
    [30, 100],
    "NARA catalogue ZIP exports 2026-09-14",
    "nara",
    sum(n for _, n, _ in pairs),
    2,
    "ZIP files",
    "Public S3",
    "CRC64NVME full object Base64 "
    + ", ".join(f"{name} {digest}" for name, _, digest in pairs),
    "IDs 30 and 100 share these metadata exports. HEAD with x-amz-checksum-mode ENABLED. "
    + ", ".join(f"{name} {n} bytes" for name, n, _ in pairs)
    + ".",
)
joc = next(x for x in get("joc")["resources"] if x["title"] == "base-joconde.csv")
add(
    [115],
    "Base Joconde national catalogue CSV",
    "joc",
    joc["filesize"],
    note="French Ministry of Culture. Correct the Louvre attribution before promotion. No images included.",
)
paths = gzip.decompress(get("cc")).splitlines()
assert len(paths) == 341
add(
    [143],
    "CC-NEWS November 2026 compressed WARC files",
    "cc",
    count=len(paths),
    unit="WARC paths",
    estimate="0.364",
    note="Approximate conversion of 0.331 TiB reported at https://data.commoncrawl.org/crawl-data/CC-NEWS/2026/index.html",
)
for i, key, label in [
    (407, "econ1", "2022 Economic Census EC2200BASIC ZIP"),
    (408, "county", "2023 County Business Patterns county ZIP"),
    (409, "susb1", "2023 SUSB metro three-digit NAICS text file"),
    (410, "nes1", "2023 nonemployer county ZIP"),
    (411, "bds", "Business Dynamics Statistics time series ZIP"),
    (414, "bls", "2025 QCEW annual single file ZIP"),
    (383, "fr", "Federal Register 2025 ZIP excluding court opinions"),
    (384, "vbb", "VBB static GTFS ZIP excluding realtime feeds"),
]:
    add(
        [i],
        label,
        key,
        int(head(sources[key])["Content-Length"]),
        note="HTTP HEAD Content-Length for one package only.",
    )
with open("releases.csv", "w", newline="", encoding="utf8") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "id",
            "scope",
            "records",
            "unit",
            "bytes",
            "tb",
            "access",
            "hashes",
            "url",
            "notes",
        ]
    )
    out.writerows(sorted(rows))
