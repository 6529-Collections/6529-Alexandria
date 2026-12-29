"""Collect NASA granule checksums and scoped map and ocean catalogue entries."""

import csv
import re
from pathlib import Path

import requests


def collect():
    manifest = []
    for i, name, collection, end, alg, length in [
        (427, "MOD10A1", "C2565093311-NSIDC_CPRD", 3, "SHA256", 64),
        (431, "VNP09", "C2849291562-LAADS", 7, "MD5", 32),
    ]:
        url = (
            "https://cmr.earthdata.nasa.gov/search/granules.umm_json?"
            f"collection_concept_id={collection}&page_size=2000&temporal=2024-01-01T00:00:00Z,2024-01-{end:02d}T23:59:59Z"
        )
        result = get(url).json()
        assert len(result["items"]) == result["hits"] > 0
        files = {}
        for granule in result["items"]:
            meta = granule["meta"]
            assert meta["collection-concept-id"] == collection
            record = granule["umm"]
            key = record["GranuleUR"]
            assert key not in files
            (info,) = record["DataGranule"]["ArchiveAndDistributionInformation"]
            value = info["Checksum"]["Value"]
            assert info["Checksum"]["Algorithm"] == alg
            assert len(value) == length and re.fullmatch("[0-9a-fA-F]+", value)
            files[key] = int(info["SizeInBytes"])
            assert files[key] > 0
            manifest.append(
                (
                    i,
                    meta["concept-id"],
                    meta["revision-id"],
                    key,
                    files[key],
                    alg,
                    value,
                )
            )
        yield (
            i,
            f"NASA Earthdata {name} granules intersecting 1 to {end} January 2024 UTC",
            len(files),
            "granules",
            sum(files.values()),
            len(files),
            alg,
            url,
            f"CMR {collection} only. Distribution sizes and checksums from NASA metadata. The provider differs from LP DAAC. No granule downloaded.",
        )
    with Path("granules.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["id", "concept", "revision", "granule", "bytes", "algorithm", "digest"]
        )
        w.writerows(sorted(manifest))
    url = "https://tnmaccess.nationalmap.gov/api/v1/products?bbox=-170.84,-14.40,-170.55,-14.20&max=100&datasets=Historical%20Topographic%20Maps"
    result = get(url).json()
    files = {v["downloadURL"]: int(v["sizeInBytes"]) for v in result["items"]}
    assert (
        not result["errors"]
        and len(files) == result["total"] > 0
        and min(files.values()) > 0
    )
    yield (
        2468,
        "USGS Historical Topographic Maps intersecting the Tutuila Island query box",
        len(files),
        "distinct download URLs",
        sum(files.values()),
        "",
        "",
        url,
        "National Map catalogue sizes. Two 1989 maps share a title and have different URLs and sizes.",
    )
    url = "https://api.npolar.no/dataset/?q=jan%20mayen&format=json&limit=50"
    entries = get(url).json()["items"]
    records = [
        v
        for v in entries
        if "Jan Mayen" in v["content"]["title"]
        and v["content"]["title"].startswith(
            ("J50 Raster", "Kartdata", "Bedrock geology map")
        )
    ]
    assert records and len(entries) < 50
    yield (
        2201,
        "Norwegian Polar Institute maps of Jan Mayen in the first 50 catalogue results",
        len(records),
        "dataset records",
        "",
        "",
        "",
        url,
        "Titles containing Jan Mayen beginning with Kartdata, J50 Raster or Bedrock geology map. No evidence here for historical documents.",
    )
    url = "https://api.ipma.pt/open-data/forecast/oceanography/daily/"
    matches = re.findall(
        r'href="(hp-daily-sea-forecast-day[0-9]+\.json)"', get(url).text
    )
    assert matches
    yield (
        442,
        "IPMA daily oceanography forecast directory",
        len(set(matches)),
        "JSON forecast files",
        "",
        "",
        "",
        url,
        "Rolling marine forecasts only. The directory gives rounded sizes. No claim about geology or historical retention.",
    )


def get(url):
    response = requests.get(url, timeout=50)
    response.raise_for_status()
    return response


if __name__ == "__main__":
    rows = list(collect())
    with Path("inventory.csv").open("w", encoding="utf8", newline="") as f:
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
        w.writerows(rows)
