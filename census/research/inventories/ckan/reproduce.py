"""Read public CKAN resource metadata and Bundesarchiv directory entries only."""

import csv
import re
from datetime import UTC, datetime
from pathlib import Path

import requests

headers = [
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
date = datetime.now(UTC).date()
rows = []
digests = []
portals = {
    788: ("open.canada.ca/data", "fq=organization:statcan&q=census"),
    829: ("ckan.opendata.swiss", "q=Bundesarchiv"),
    2477: ("catalogodatos.gub.uy", "fq=organization:ine"),
    2677: (
        "www.govdata.de/ckan",
        "fq=organization:statistisches-bundesamt&q=GENESIS",
    ),
    2701: (
        "ckan.publishing.service.gov.uk",
        "fq=organization:office-for-national-statistics",
    ),
}


def keep(i, dataset, v):
    org = dataset["organization"]["name"]
    if i == 788:
        return (
            org == "statcan"
            and "census" in dataset["title"].lower()
            and "open-gc-ouvert/?CTLG=" in v["url"]
            and int(v.get("size") or 0) > 0
        )
    if i == 829:
        return (
            org == "schweizerisches-bundesarchiv-bar"
            and v.get("hash")
            and not v.get("ignore_hash")
        )
    if i == 2477:
        return (
            org == "ine"
            and dataset["title"].startswith("Encuesta")
            and int(v.get("size") or 0) > 0
        )
    if i == 2677:
        return (
            org == "statistisches-bundesamt"
            and "genesis.destatis.de/genesisWS/downloads/" in v["url"]
        )
    return (
        org == "office-for-national-statistics" and "guide" in dataset["title"].lower()
    )


def catalogue(i, host, query):
    limit = 100 if i == 829 else 500
    url = f"https://{host}/api/3/action/package_search?rows={limit}&{query}"
    r = requests.get(url, timeout=45)
    r.raise_for_status()
    result = r.json()["result"]
    data = result["results"]
    entries = [v for d in data for v in d["resources"] if keep(i, d, v)]
    assert entries
    hashes = [v for v in entries if v.get("hash")]
    alg = ""
    for v in hashes:
        value = v["hash"]
        alg = "MD5" if re.fullmatch("md5:[a-f0-9]{32}", value) else "unspecified"
        digests.append([i, v["url"], value])
    sizes = [int(v.get("size") or 0) for v in entries]
    if i == 2477:
        assert len(hashes) == len(entries) and all(
            re.fullmatch("md5:[a-f0-9]{32}", v["hash"]) for v in hashes
        )
    if i == 829:
        assert all(re.fullmatch("[a-f0-9]{32}", v["hash"]) for v in hashes)
    size = sum(sizes) if min(sizes) > 0 else ""
    scope = {
        788: "Statistics Canada census table catalogue links with a positive size",
        829: "Swiss Federal Archives consultation and federal inventory exports with active hash fields",
        2477: "Uruguay INE survey resources with positive size",
        2677: "Destatis GENESIS download links",
        2701: "ONS publication resources with guide in the dataset title",
    }[i]
    extra = {
        829: " Excludes one field marked ignore_hash. Algorithm unspecified.",
        788: " Sizes attached to catalogue links. Multiple formats can repeat material.",
        2677: " Links include formats of the same tables.",
    }.get(i, "")
    notes = (
        f"{date}. Filtered first {len(data)} of {result['count']} datasets. Counts resource rows. Blank size means incomplete. Digest count covers populated fields only."
        + extra
    )
    rows.append(
        [i, scope, len(entries), "resource rows", size, len(hashes), alg, url, notes]
    )


def federal():
    url = "https://open-data.bundesarchiv.de/ddb-bestand/"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    names = re.findall(r'href="(DE-1958_[^"/]+[.]xml)"', r.text)
    for i, code in [(130, ""), (124, "RH_"), (125, "R_")]:
        group = sorted(n for n in names if n.startswith("DE-1958_" + code))
        selected = group[0]
        h = requests.head(url + selected, timeout=30)
        assert h.status_code == 200
        size = int(h.headers["Content-Length"])
        rows.append(
            [
                i,
                "Bundesarchiv Invenio metadata sample " + selected,
                1,
                "XML file",
                size,
                "",
                "",
                url + selected,
                f"{date}. First sorted file among {len(group)} entries with prefix DE-1958_{code} at {url} Content-Length only. Rows 124 and 125 sample subsets of 130. No content checks.",
            ]
        )


if __name__ == "__main__":
    for lead, (domain, q) in portals.items():
        catalogue(lead, domain, q)
    federal()
    for name, head, values in [
        ("inventory.csv", headers, rows),
        ("digests.csv", ["id", "url", "publisher_hash"], digests),
    ]:
        with Path(name).open("w", encoding="utf8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(values)
