"""Read public manifest metadata with Python 3.12 and requests."""

import csv
import hashlib
import re
import xml.etree.ElementTree as ET

import requests

rows = []
manifest = []


def get(url):
    response = requests.get(url, timeout=35)
    response.raise_for_status()
    return response


def add(i, scope, sizes, algo, url, note):
    assert sizes and min(sizes) > 0
    rows.append(
        [i, scope, len(sizes), "files", sum(sizes), len(sizes), algo, url, note]
    )


def check(value, n):
    assert re.fullmatch("[0-9a-f]{" + str(n) + "}", value)


for lead, project in [
    (165, "enwiki"),
    (3, "enwikisource"),
    (180, "frwikisource"),
    (170, "wikidatawiki"),
    (172, "commonswiki"),
]:
    url = f"https://dumps.wikimedia.your.org/{project}/20261201/dumpstatus.json"
    files = {}
    for job in get(url).json()["jobs"].values():
        if job["status"] != "done":
            continue
        for name, record in job.get("files", {}).items():
            if not (record.get("size") and record.get("md5") and record.get("sha1")):
                continue
            check(record["sha1"], 40)
            check(record["md5"], 32)
            assert files.setdefault(name, record) == record
    for name, r in files.items():
        manifest.append([lead, name, r["size"], r["md5"], r["sha1"], ""])
    add(
        lead,
        project + " database dump, 1 December 2026",
        [r["size"] for r in files.values()],
        "MD5 and SHA-1",
        url,
        "One mirrored project. Distinct names in completed jobs with both digests and positive size. Includes alternate encodings and overlapping content. No original media.",
    )

url = "https://databus.dbpedia.org/dbpedia/generic/labels/2022.12.01"
text = get(url).text
sizes = []
for part in re.split(r"\n(?=<https://)", text):
    if ":byteSize" in part:
        values = re.findall(r":byteSize\s+(\d+)", part)
        digests = re.findall(r':sha256sum\s+"([a-f0-9]{64})"', part)
        assert len(values) == len(digests) == 1
        sizes.append(int(values[0]))
        names = re.findall(r":downloadURL\s+<([^>]+)>", part)
        assert len(names) == 1
        manifest.append([168, names[0], sizes[-1], "", "", digests[0]])
assert len(sizes) == text.count(":byteSize")
add(
    168,
    "DBpedia labels, 1 December 2022",
    sizes,
    "SHA-256",
    url,
    "Databus Turtle distribution records. Payload availability untested.",
)

url = "https://download.kiwix.org/zim/wikipedia/wikipedia_en_all_maxi_2026-12.zim.meta4"
entry = ET.fromstring(get(url).content).find("{*}file")
check(entry.find("{*}hash[@type='sha-256']").text, 64)
manifest.append(
    [
        169,
        entry.get("name"),
        int(entry.findtext("{*}size")),
        "",
        "",
        entry.find("{*}hash[@type='sha-256']").text,
    ]
)
add(
    169,
    entry.get("name"),
    [int(entry.findtext("{*}size"))],
    "SHA-256",
    url,
    "Metalink whole-file hash only. Piece digests excluded.",
)

for lead, item, suffix in [
    (149, "CC-MAIN-2026-34-1786091385689.11-0019", (".warc.gz",)),
    (167, "incr-angwiki-20210507", (".xml.bz2", ".xml.gz")),
]:
    url = "https://archive.org/metadata/" + item
    files = [
        r
        for r in get(url).json()["files"]
        if r["name"].endswith(suffix) and r["source"] == "original"
    ]
    for r in files:
        check(r["md5"], 32)
        check(r["sha1"], 40)
        manifest.append([lead, r["name"], int(r["size"]), r["md5"], r["sha1"], ""])
    note = "One Internet Archive deposit. "
    note += (
        "WARC files only. Metadata is public but file access is restricted."
        if lead == 149
        else "Old English Wikipedia incremental XML exports from wikimediadownloads. The candidate wikipedia identifier remains unresolved."
    )
    add(lead, item, [int(r["size"]) for r in files], "MD5 and SHA-1", url, note)

url = "https://data.commoncrawl.org/crawl-data/CC-MAIN-2026-51/croissant.json"
files = get(url).json()["distribution"]
for lead, group in [
    (141, ["warc"]),
    (142, ["cc-index", "cc-index-table"]),
    (144, ["wet"]),
    (148, ["robotstxt", "non200responses", "wat"]),
]:
    sizes = []
    for name in group:
        filename = name + ".paths.gz"
        entry = next(a for a in files if a["@id"] == filename)
        contents = get(url.replace("croissant.json", filename)).content
        assert hashlib.sha256(contents).hexdigest() == entry["sha256"]
        sizes.append(len(contents))
        manifest.append([lead, filename, len(contents), "", "", entry["sha256"]])
    add(
        lead,
        "CC-MAIN-2026-51 compressed path manifests for " + ", ".join(group),
        sizes,
        "SHA-256",
        url,
        "Recomputed from path lists only. Underlying crawl files excluded.",
    )

with open("inventory.csv", "w", encoding="utf8", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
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

with open("manifest.csv", "w", encoding="utf8", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["id", "file", "bytes", "md5", "sha1", "sha256"])
    writer.writerows(sorted(manifest))
for lead, _, count, _, size, *_ in rows:
    members = [r for r in manifest if r[0] == lead]
    assert count == len({r[1] for r in members}) == len(members)
    assert size == sum(r[2] for r in members)
