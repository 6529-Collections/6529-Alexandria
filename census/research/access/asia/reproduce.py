import concurrent.futures as cf
import csv
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

ndl = "https://www.ndl.go.jp/en/dlib/standards/opendataset"
oa = "https://ndlsearch.ndl.go.jp/api/oaipmh?verb=ListIdentifiers&metadataPrefix=dcndl_v3&set=ndl-dl&from=2026-01-30&until=2026-01-30"
sg = "https://api-open.data.gov.sg/v1/public/api/datasets/d_837344f69211296ed8c03b7c2553a34f/poll-download"
pm = "https://codh.rois.ac.jp/pmjt/"


def header(url):
    with requests.get(url, stream=True, timeout=25) as r:
        r.raise_for_status()
        b = r.raw.read(256)
        assert b.startswith(b"PK\x03\x04") and r.status_code == 200
        assert not b[6] & 8
        crc, packed, size, n = struct.unpack_from("<IIIH", b, 14)
        name = b[30 : 30 + n].decode()
        assert (
            name.endswith(".tsv")
            and size > 0
            and 0 < packed < int(r.headers["Content-Length"])
        )
        return [
            1445,
            url,
            int(r.headers["Content-Length"]),
            name,
            size,
            "CRC32",
            format(crc, "08x"),
        ]


def measure():
    page = requests.get(ndl, timeout=30)
    page.raise_for_status()
    urls = sorted(
        set(
            re.findall(
                r'href="(https://dl.ndl.go.jp/static/files/dataset/dataset_202602_[a-z0-9_]+[.]zip)"',
                page.text,
            )
        )
    )
    print(len(urls), flush=True)
    with cf.ThreadPoolExecutor(4) as p:
        rows = list(p.map(header, urls))
    assert rows
    with Path("files.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "id",
                "zip_url",
                "zip_bytes",
                "member",
                "member_bytes",
                "algorithm",
                "digest",
            ]
        )
        w.writerows(rows)
    print(sum(r[2] for r in rows))

    return rows


def summarize(files):
    rows = []

    def add(i, state, scope, num, unit, size, url, notes, count="", algo=""):
        rows.append([i, state, scope, num, unit, size, count, algo, url, notes])

    add(
        1445,
        "live",
        "NDL February 2026 digital collections metadata TSV downloads",
        len(files),
        "ZIP packages",
        sum(int(r[2]) for r in files),
        ndl,
        "Content-Length covers ZIPs. Each CRC32 covers the first TSV member in the ZIP local header. Read only 256 bytes per archive. No scans or duplicate XLSX exports.",
        len(files),
        "CRC32",
    )
    data = requests.get(oa, timeout=30)
    data.raise_for_status()
    root = ET.fromstring(data.content)
    n = len(root.findall(".//{*}header"))
    assert n
    total = int(root.find(".//{*}resumptionToken").attrib["completeListSize"])
    add(
        355,
        "live",
        "NDL Digital Collections OAI-PMH identifiers dated 30 January 2026",
        n,
        "identifier headers",
        len(data.content),
        oa,
        f"Decoded XML on first page of {total} matching identifiers. Response size can vary. Same service family as ID 1445.",
    )
    job = requests.get(sg, timeout=30)
    job.raise_for_status()
    link = job.json()["data"]["url"]
    assert link.startswith("https://")
    with requests.get(link, stream=True, timeout=30) as r:
        r.raise_for_status()
        assert r.raw.read(14) == b"identifier_uri"
        size = int(r.headers["Content-Length"])
    for i in (337, 2172):
        add(
            i,
            "live",
            "National Library Singapore Digitised Books and Magazines 2024 metadata",
            1,
            "CSV",
            size,
            sg,
            "IDs 337 and 2172 share this metadata sample. Content-Length after poll-download. Checked CSV prefix only. No book payloads or full portal inventory.",
        )
    sizes = []
    for part in ("metadata", "text", "tag"):
        r = requests.head(pm + "package/" + part + ".zip", timeout=30)
        assert r.status_code == 200
        sizes.append(int(r.headers["Content-Length"]))
    add(
        1452,
        "live",
        "CODH Japan Classical Books ancillary metadata, text and tag packages",
        3,
        "ZIP packages",
        sum(sizes),
        pm,
        "Sum of three HEAD lengths for package/metadata.zip, package/text.zip and package/tag.zip. Excludes images and per-work ZIPs.",
    )
    add(
        878,
        "unconfirmed",
        "CADAL API integration guide",
        "",
        "",
        "",
        "https://cadal.edu.cn/upload/specificationDocument/OpenAPIJoint.pdf",
        "Guide returned HTTP 403. No API test or conclusion about public holdings.",
    )
    add(
        2749,
        "documented",
        "Korean legal information API service guide",
        "",
        "",
        "",
        "https://open.law.go.kr/LSO/openApi/guideList.do",
        "Guide lists search and document services. Application process linked. No authenticated data request.",
    )
    add(
        2750,
        "documented",
        "KOSIS statistical data and bulk services",
        "",
        "",
        "",
        "https://kosis.kr/openapi/introduce/introduce_01List.do",
        "Guide describes SDMX, JSON, XLS and XML with rate and cell limits. No authenticated data request.",
    )
    with Path("results.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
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
            ]
        )
        w.writerows(sorted(rows))


if __name__ == "__main__":
    summarize(measure())
