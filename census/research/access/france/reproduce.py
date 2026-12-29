"""Check public endpoints on the dated survey. Run with Python 3.12 and Requests."""

import csv
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests


def get(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response


def head(url):
    response = requests.head(url, timeout=30)
    response.raise_for_status()
    assert response.status_code == 200
    return int(response.headers["Content-Length"])


rows = []
files = []


def write(filename, header, records):
    with Path(filename).open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(sorted(records))


def louvre():
    url = "https://collections.louvre.fr/ark:/53355/cl010091983.json"
    record = get(url).json()
    assert "Sculptures" in record["collection"]
    images = sorted({e["urlImage"] for e in record["image"]})
    assert images and all(
        x.startswith("https://collections.louvre.fr/media/cache/") for x in images
    )
    with ThreadPoolExecutor(4) as pool:
        sizes = list(pool.map(head, images))
    files.extend([121, x, n, "", ""] for x, n in zip(images, sizes, strict=True))
    rows.append(
        [
            121,
            "live",
            "Louvre sculpture Hercule, cl010091983, published image links",
            len(images),
            "image files",
            sum(sizes),
            "",
            "",
            url,
            "Public record JSON. HEAD Content-Length for distinct published image URLs on this record only. No image bodies.",
        ]
    )


def swiss():
    url = "https://www.helveticat.ch/view/oai/41SNL_51_INST/request?verb=ListRecords&metadataPrefix=marc21&set=xdigicoll"
    response = get(url)
    tree = ET.fromstring(response.content)
    records = tree.findall("{*}ListRecords/{*}record")
    assert records and tree.find("{*}ListRecords/{*}resumptionToken") is not None
    rows.append(
        [
            830,
            "live",
            "Helveticat xdigicoll first OAI-PMH MARC21 page",
            len(records),
            "record elements",
            len(response.content),
            "",
            "",
            url,
            "Decoded XML response including envelope. Continuation available. Excludes digitised book files.",
        ]
    )


def cass():
    url = "https://echanges.dila.gouv.fr/OPENDATA/CASS/Freemium_cass_global_20261108-140000.tar.gz"
    rows.append(
        [
            2692,
            "live",
            "DILA CASS global export of 8 November 2026",
            1,
            "compressed archive",
            head(url),
            "",
            "",
            url,
            "Public bulk alternative for Cour de cassation decisions. HEAD Content-Length only. Excludes updates and other courts. The PISTE API requires registration.",
        ]
    )


def lux():
    api = "https://viewer.eluxemburgensia.lu/api/viewer2/cms/v2/digitalcollections"
    assert get(api).json()["data"]
    url = "https://data.public.lu/api/1/datasets/?organization=5ba250ce277cb031a5fb6b0f&page_size=100"
    dataset = next(
        d
        for d in get(url).json()["data"]
        if d["acronym"] == "bnl-historical-newspapers"
    )
    for r in dataset["resources"]:
        checksum = r["checksum"]
        if (
            checksum
            and checksum["type"] == "sha1"
            and re.fullmatch("[a-f0-9]{40}", checksum["value"])
        ):
            files.append([1627, r["url"], r["filesize"], "SHA-1", checksum["value"]])
    selected = [r for r in files if r[0] == 1627]
    assert len(selected) == 2
    rows.append(
        [
            1627,
            "live",
            "BnL historical newspapers 1841 to 1881, XML and JSONL ZIP catalogue entries",
            2,
            "ZIP descriptions",
            sum(r[2] for r in selected),
            2,
            "SHA-1",
            url,
            f"Publisher metadata only. Formats overlap. Both ZIP links returned HTTP 404 on HEAD on 29 December 2026. Other malformed SHA-1 fields excluded. Collection API responded at {api}",
        ]
    )


def gallica():
    for i, suffix in ((237, "typedoc:manuscrits"), (1203, "corpus:Guadeloup1")):
        url = (
            "http://oai.bnf.fr/oai2/OAIHandler?verb=ListRecords&metadataPrefix=oai_dc&set=gallica:"
            + suffix
        )
        response = get(url)
        tree = ET.fromstring(response.content)
        records = tree.findall("{*}ListRecords/{*}record")
        token = tree.find("{*}ListRecords/{*}resumptionToken")
        assert records and token is not None
        total = int(token.attrib["completeListSize"])
        rows.append(
            [
                i,
                "live",
                "Gallica OAI-PMH gallica:" + suffix + " first page",
                len(records),
                "record elements",
                len(response.content),
                "",
                "",
                url,
                f"HTTP only. Decoded Dublin Core XML response with envelope. Source reports {total} records across all pages. Excludes media.",
            ]
        )


with ThreadPoolExecutor(5) as pool:
    list(pool.map(lambda function: function(), [louvre, swiss, cass, lux, gallica]))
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
    rows,
)
write("files.csv", ["id", "url", "bytes", "algorithm", "digest"], files)
