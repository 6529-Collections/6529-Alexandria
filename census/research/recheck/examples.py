"""Print a fresh CSV from three public metadata sources. No media requests."""

import csv
import re
import sys

import requests


def fetch(url):
    r = requests.get(url, timeout=45)
    r.raise_for_status()
    return r


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "items", "unit", "bytes", "md5", "sha1", "url", "scope"])
    url = "https://www.data.gouv.fr/api/1/datasets/5b448216a3a729752eb11d6f/"
    joconde = fetch(url).json()
    assert "Joconde" in joconde["title"]
    assert joconde["organization"]["name"] == "Ministère de la Culture"
    (resource,) = [r for r in joconde["resources"] if r["title"] == "base-joconde.csv"]
    assert not resource.get("checksum")
    writer.writerow(
        [
            115,
            1,
            "CSV",
            int(resource["filesize"]),
            "",
            "",
            url,
            "Ministry of Culture catalogue export. Excludes images.",
        ]
    )
    url = "https://jorinfo.dos.gov.jo/Databank/pxweb/en/PopulationStatistics/PopulationStatistics__Education"
    page = fetch(url).text
    tables = set(
        re.findall(r'href="[^"]*/PopulationStatistics__Education/(Edu_\d+\.px)/"', page)
    )
    assert "Edu_01.px" in tables and "Total enrollment" in page
    writer.writerow(
        [
            138,
            len(tables),
            "table links",
            "",
            "",
            "",
            url,
            "Jordan Department of Statistics education directory. Includes subjects beyond school enrollment.",
        ]
    )
    for lead, identifier, filename in [
        (401, "bigideasmathcour0000lars", "bigideasmathcour0000lars_orig_jp2.tar"),
        (532, "throughfirstant00cookgoog", "throughfirstant00cookgoog.pdf"),
        (1031, "westernsaharacom0000sipe", "westernsaharacom0000sipe_orig_jp2.tar"),
        (1579, "blue-book-st-lucia-1938", "BlueBookStLucia1938.pdf"),
        (2230, "republicsanmari00brucgoog", "republicsanmari00brucgoog.pdf"),
        (2258, "surinamefolklore0027hers", "surinamefolklore0027hers_orig_jp2.tar"),
    ]:
        url = f"https://archive.org/metadata/{identifier}/files"
        (item,) = [f for f in fetch(url).json()["result"] if f["name"] == filename]
        assert item["source"] == "original"
        access = (
            "Restricted"
            if item.get("private") in (True, "true")
            else "No private flag for"
        )
        writer.writerow(
            [
                lead,
                1,
                filename.split(".")[-1].upper(),
                int(item["size"]),
                item["md5"],
                item["sha1"],
                url,
                f"{access} {filename}. Public metadata only.",
            ]
        )


if __name__ == "__main__":
    main()
