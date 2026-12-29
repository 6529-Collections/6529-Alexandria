import json

import requests

url = "https://data.public.lu/api/1/datasets/?organization=56f3c3390d6ceb1b0b4030e8&page_size=100"
out = []
while url:
    p = requests.get(url, timeout=20).json()
    out.extend(p["data"])
    print(len(out), p["total"], flush=True)
    url = p["next_page"]
    if url and not url.startswith("https://data.public.lu/"):
        raise ValueError(url)
assert len(out) == p["total"]
with open("lu.json", "w", encoding="utf8") as stream:
    stream.write(json.dumps(out))
