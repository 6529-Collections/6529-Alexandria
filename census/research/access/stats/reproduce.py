"""Run in an empty directory with Python 3.12 and requests. The metadata changes over time."""

import csv
import json
from pathlib import Path
from xml.etree import ElementTree

import requests

ine = "https://servicios.ine.es/wstempus/js/ES/SERIES_OPERACION/IPC?page=1"
istat = (
    "https://esploradati.istat.it/SDMXWS/rest/dataflow/IT1/all/latest?detail=allstubs"
)
hub = "https://data.europa.eu/api/hub/search/datasets/"


def fetch(url):
    with requests.get(url, timeout=120, stream=True) as response:
        response.raise_for_status()
        body = bytearray()
        for block in response.iter_content(65536):
            body.extend(block)
            if len(body) > 8_000_000:
                raise ValueError("unexpectedly large metadata")
        return bytes(body)


def main(read):
    greek = hub + "8febf894-e5de-48cf-a44b-084e297392c6"
    san = hub + "strumento"
    greek_data = json.loads(read(greek))["result"]["distributions"]
    assert any(
        "geodata.gov.gr" in u for x in greek_data for u in x.get("access_url", [])
    )
    san_data = json.loads(read(san))["result"]["distributions"]
    assert all(
        x["byte_size"] == 1024 and "dati.san.beniculturali.it" in x["download_url"][0]
        for x in san_data
    )
    page = read(ine)
    series = json.loads(page)
    assert series and all(x["COD"].startswith("IPC") for x in series)
    body = read(istat)
    stubs = ElementTree.fromstring(body).findall(".//{*}Dataflow")
    assert stubs and all(x.attrib["agencyID"] == "IT1" for x in stubs)
    rows = [
        [
            392,
            "documented",
            "Athens OASA transport stops in the European catalogue",
            len(greek_data),
            "distribution entries",
            "",
            "",
            "",
            greek,
            "The EU metadata API points to the Greek WMS. Direct Greek CKAN access timed out. No layer size established.",
        ],
        [
            540,
            "documented",
            "SInCA Mapa Cultural, Agentes y Actividades Culturales",
            "",
            "",
            "",
            "",
            "",
            "https://www.datos.gob.ar/ar/dataset/cultura-mapa-cultural-agentes-actividades-culturales",
            "The indexed national catalogue describes CSV resources. The direct page returned HTTP 502. No successful file download.",
        ],
        [
            1041,
            "live",
            "Spanish INE Tempus IPC series catalogue, page 1",
            len(series),
            "series descriptions",
            len(page),
            "",
            "",
            ine,
            "Decoded JSON body only. Excludes observations and other pages.",
        ],
        [
            1412,
            "live",
            "Istat SDMX current IT1 dataflow stubs",
            len(stubs),
            "dataflow references",
            len(body),
            "",
            "",
            istat,
            "Decoded XML body only. Excludes observations and data structures. The preparation timestamp changes.",
        ],
        [
            1413,
            "documented",
            "SAN archival finding aids in the European catalogue",
            len(san_data),
            "distribution entries",
            "",
            "",
            "",
            san,
            "The EU metadata API lists four formats with identical 1024-byte size fields. We excluded these suspect figures. The source host timed out.",
        ],
    ]
    with Path("results.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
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
        writer.writerows(rows)


if __name__ == "__main__":
    main(fetch)
