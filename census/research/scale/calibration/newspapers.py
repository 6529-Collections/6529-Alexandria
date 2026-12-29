"""Read Internet Archive newspaper manifests only. No page images or text downloads."""

import csv
import json
import sys
import time
from urllib.request import urlopen

IDS = [
    "per_american-volunteer_american-volunteer_1850-04-04_1",
    "per_jeffersonian-republican_jeffersonian-republican_1850-07-04_1",
    "per_kreuz-zeitung_neue-preuische-zeitung_1850-05-02_99",
    "bryan-morning-eagle-1900-05-05",
    "per_chicago-daily-tribune_1900-04-28_59_118",
    "per_chicago-daily-tribune_1900-05-13_59_133",
    "cc_dl_05766.030.07562",
    "cc_dl_05766.030.07632",
    "GCPR.1954.10.28",
    "GCPR.1954.12.16",
    "cc_dl_06832.182.28696",
    "cc_dl_06833.183.28816",
    "monitor_1980-12b",
    "ALutaDemocratica_RJ_1980_07918",
]


def measure(item):
    url = "https://archive.org/metadata/" + item
    with urlopen(url, timeout=20) as response:
        doc = json.load(response)

    files = doc["files"]
    (jp2,) = [f for f in files if f["format"] == "Single Page Processed JP2 ZIP"]
    images = int(jp2["filecount"])
    if images <= 0:
        raise ValueError(f"Page counts differ for {item}")
    text = [f for f in files if f["name"].endswith("_djvu.txt")]
    values = [item, images, jp2["size"], jp2["sha1"]]
    if len(text) == 1:
        values += [text[0]["size"], text[0]["sha1"]]
    else:
        values += ["", ""]
    return [*values, url]


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "issue",
            "pages",
            "jp2_zip_bytes",
            "jp2_zip_sha1",
            "ocr_txt_bytes",
            "ocr_txt_sha1",
            "url",
        ]
    )
    for identifier in IDS:
        out.writerow(measure(identifier))
        sys.stdout.flush()
        time.sleep(0.6)
