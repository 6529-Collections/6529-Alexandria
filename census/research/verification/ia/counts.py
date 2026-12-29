"""Read IA search totals for the collection ID suggested for each non-custodian candidate."""

import csv
import json
import re
import time
from pathlib import Path
from urllib.parse import unquote

import requests


def enrich():
    with Path("ia.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    cache = Path("sample-counts")
    cache.mkdir(exist_ok=True)
    result = []
    for r in rows:
        if r["status"].startswith("custodian") or r["status"] == "no_candidate":
            continue
        key = unquote(r["example"].split("/")[-1])
        if not re.fullmatch("[A-Za-z0-9_.-]+", key):
            continue
        name = cache / (key + ".json")
        q = 'collection:"' + key + '" AND NOT mediatype:collection'
        if not name.exists():
            time.sleep(1)
            res = requests.get(
                "https://archive.org/advancedsearch.php",
                params={
                    "q": q,
                    "rows": 1,
                    "fl[]": ["identifier", "title"],
                    "output": "json",
                },
                timeout=35,
            )
            res.raise_for_status()
            name.write_bytes(res.content)
        x = json.loads(name.read_bytes())["response"]
        result.append(
            {
                "id": r["id"],
                "query": q,
                "ia_candidate": key,
                "ia_result_count": x["numFound"],
                "sample": x["docs"][0]["identifier"] if x["docs"] else "",
            }
        )
        print(r["id"], key, x["numFound"], flush=True)
    with open("observed-counts.csv", "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0]))
        w.writeheader()
        w.writerows(result)


if __name__ == "__main__":
    enrich()
