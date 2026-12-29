"""Measure named IA deposits and bounded subject searches, never the underlying media."""

import hashlib
import json
import time
from pathlib import Path

import requests

COLLECTIONS = {
    65: "dataverse.harvard.edu",
    103: "toronto",
    157: "wikimediacommons",
    167: "wikipediadumps",
    210: "TV-CNN",
    225: "david-rumsey-map-collection",
    360: "pub_archives-parlementaires",
    382: "pub_journal-officiel-de-la-republique-francaise",
    401: "nle-historicaltextbooks",
    568: "arubiana",
    1371: "digitallibraryindia",
    2693: "pub_journal-officiel-de-la-republique-francaise",
    2700: "pub_london-gazette",
    75: "fao",
    76: "worldhealthorganization",
    304: "buddhist-digital-resource-center",
    572: "monumentsfundaruba",
    788: "statisticscanada",
    2624: "statisticscanada",
    2630: "australian-statistics",
    2730: "karnataka_state_archives",
    2774: "micronesian_seminar",
}
SUBJECTS = {
    460: "Andorra",
    478: "Afghanistan",
    532: "Antarctica",
    549: "American Samoa",
    684: "Saint Barthélemy",
    701: "Brunei",
    781: "Belize",
    810: "Democratic Republic of the Congo",
    819: "Central African Republic",
    924: "Christmas Island",
    978: "Dominica",
    1031: "Western Sahara",
    1038: "Eritrea",
    1079: "Falklands War",
    1085: "Trust Territory of the Pacific Islands",
    1236: "South Sandwich Islands",
    1263: "Guinea-Bissau",
    1516: "North Korea",
    1579: "Saint Lucia",
    1698: "Madagascar",
    1804: "Maldives",
    1838: "Mozambique",
    1929: "Nauru",
    1938: "Niue",
    1971: "French Polynesia",
    2015: "Saint Pierre and Miquelon",
    2060: "Palau",
    2186: "Tristan da Cunha",
    2230: "San Marino",
    2258: "Suriname",
    2330: "Chad",
    2339: "Kerguelen",
    2368: "Tokelau",
    2378: "Timor-Leste",
    2399: "Tonga",
    2536: "United States Virgin Islands",
    2554: "Vanuatu",
}
SESSION = requests.Session()
CACHE = Path("cache")
CACHE.mkdir(exist_ok=True)


def get(url, params=None):
    request = requests.Request("GET", url, params=params).prepare()
    path = CACHE / (hashlib.sha256(request.url.encode()).hexdigest() + ".json")
    if not path.exists():
        for t in range(3):
            time.sleep(0.6 + 5 * t)
            response = SESSION.get(url, params=params, timeout=65)
            if response.status_code in (429, 503):
                continue
            response.raise_for_status()
            data = response.json()
            if "error" in data:
                raise ValueError(str(data["error"])[:80])
            path.write_bytes(response.content)
            break
    return json.loads(path.read_bytes()), request.url


def scan(i, term):
    kind = "collection" if i in COLLECTIONS else "subject"
    q = f'{kind}:"{term}" AND NOT mediatype:collection'
    if kind == "subject":
        q += " AND mediatype:texts"
    p = {"q": q, "fields": "identifier,item_size,files_count,mediatype", "count": 10000}
    items = {}
    for n in range(15):
        page, url = get("https://archive.org/services/search/v1/scrape", p)
        if n == 0:
            first = url
            total = page["total"]
        for item in page["items"]:
            if item["identifier"] in items:
                raise ValueError("duplicate")
            items[item["identifier"]] = item
        if not page.get("cursor") or (i not in {225, 568, 2700} and n == 0):
            break
        p["cursor"] = page["cursor"]
    if not items:
        return
    with Path(f"{i}.json").open("w") as f:
        json.dump({"items": items, "url": first, "total": total}, f)
    print(
        i,
        len(items),
        total,
        sum(d.get("item_size", 0) for d in items.values()),
        flush=True,
    )


if __name__ == "__main__":
    for i, term in {**COLLECTIONS, **SUBJECTS}.items():
        if Path(f"{i}.json").exists():
            continue
        scan(i, term)
