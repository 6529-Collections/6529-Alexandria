import json
from pathlib import Path

import requests


def get_group(root, key):
    url = root + "/api/3/action/package_search?fq=groups:" + key + "&rows=500"
    d = requests.get(url, timeout=40).json()["result"]
    print(key, d["count"], len(d["results"]))
    assert d["count"] == len(d["results"])
    return url, d["results"]


for key, root in [
    ("tran", "https://opendata.muenchen.de"),
    ("mobilitat", "https://data.stadt-zuerich.ch"),
]:
    url, d = get_group(root, key)
    Path(key + ".json").write_text(json.dumps([url, d]))
