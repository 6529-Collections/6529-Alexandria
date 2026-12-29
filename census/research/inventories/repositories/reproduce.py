"""Read repository manifests only. Run with Python 3.12 and requests in a fresh directory."""

import csv
import hashlib
import io
import re

import requests

# Candidate ID, release, scope, qualifications.
ZEN = [
    (
        67,
        17725827,
        "OpenAIRE Research Graph 10.6.0",
        "One Zenodo community release, overlapping later releases.",
    ),
    (
        71,
        20428976,
        "OpenAIRE Graph 11.1.1",
        "Related data release only. Coverage of the Explore portal remains open.",
    ),
    (
        115,
        3986498,
        "Joconde RDF conversion",
        "Third-party transformation of the national database. Louvre attribution remains open.",
    ),
    (
        219,
        18689778,
        "Bionomia linked collectors for Australian Museum OZCAM records",
        "Volunteer enrichment only. Collection Explorer coverage remains open.",
    ),
    (
        354,
        18607862,
        "Delpher newspaper collection datasheet",
        "Documentation PDF only. Excludes newspapers.",
    ),
    (
        563,
        20281169,
        "RecordSearch series statistics 2016 through 2025",
        "Derived statistics only. Excludes archive objects.",
    ),
    (
        1497,
        10039785,
        "Indian Ocean Commission climate vulnerability reports",
        "Regional release includes Comoros and other islands.",
    ),
    (
        1728,
        1202320,
        "Ancient Burmese Inscriptions scans and transcripts",
        "Related six-volume edition. Departmental collection identity remains open.",
    ),
    (
        1895,
        25214848,
        "REPUBLIC States General resolutions segmentation v8",
        "Derived transcription dataset. Exact source series remains open. SHA256SUMS listed.",
    ),
    (2602, 7543819, "Tonga broadcast speech segments", "One audio package only."),
    (
        2764,
        25336671,
        "Official Moroccan Curricular Corpus",
        "Research compilation only. Ministry custody remains open.",
    ),
]


def get(url):
    r = requests.get(url, timeout=45)
    r.raise_for_status()
    return r


def measure():
    for i, k, title, note in ZEN:
        url = f"https://zenodo.org/api/records/{k}"
        obj = get(url).json()
        assert obj["id"] == k
        files = [
            (f["key"], f["size"], f["checksum"].removeprefix("md5:"))
            for f in obj["files"]
            if f["checksum"].startswith("md5:")
        ]
        assert len(files) == len(obj["files"])
        yield i, title, note, url, files, "MD5"
    url = "https://dataverse.fiu.edu/api/datasets/2572/versions/1.0"
    data = get(url).json()["data"]
    assert data["datasetPersistentId"] == "doi:10.34703/gzx1-9v95/QCSF89"
    files = []
    for entry in data["files"]:
        f = entry["dataFile"]
        assert f["checksum"]["type"] == "MD5"
        files.append((f["filename"], f["filesize"], f["checksum"]["value"]))
    yield (
        1318,
        "FIU Dataverse Nouvelliste 1.0",
        "Haitian newspaper deposit in dLOC as Data. Same title as ID 1315. Excludes other holdings.",
        url,
        files,
        "MD5",
    )
    url = "https://zenodo.org/api/records/24077637/files/manifest.csv/content"
    raw = get(url).content
    assert (
        hashlib.sha256(raw).hexdigest()
        == "5e668444b5a5e6da80af77fcd6afac4b99f4e53be413a534cb2d37374824572b"
    )
    files = [
        (r["file"], int(r["bytes"]), r["sha256"])
        for r in csv.DictReader(io.StringIO(raw.decode()))
    ]
    yield (
        363,
        "Australian Parliamentary Hansard 2026.11 XML inputs",
        "Australian Parliamentary Speech project manifest. Uncompressed XML only. Trove attribution remains open.",
        url,
        files,
        "SHA-256",
    )


def main():
    results = []
    records = []
    for i, title, note, url, files, algo in measure():
        assert files and len({k for k, n, h in files}) == len(files)
        for key, n, h in files:
            assert (
                key
                and n >= 0
                and re.fullmatch("[0-9a-f]{32}" if algo == "MD5" else "[0-9a-f]{64}", h)
            )
            records.append((i, key, n, algo, h))
        results.append(
            (
                i,
                title,
                len(files),
                "files",
                sum(n for k, n, h in files),
                len(files),
                algo,
                url,
                note,
            )
        )
    with open("files.csv", "w", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["id", "file", "bytes", "algorithm", "digest"])
        writer.writerows(sorted(records))
    with open("inventory.csv", "w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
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
        w.writerows(sorted(results))


if __name__ == "__main__":
    main()
