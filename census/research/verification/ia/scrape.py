import hashlib
import json
import pathlib
import time

import requests

Q = "mediatype:collection AND NOT identifier:fav-*"


def download():
    p = {
        "q": Q,
        "count": 10000,
        "fields": "identifier,title,creator,contributor,collection",
    }
    d = pathlib.Path("snap")
    d.mkdir(exist_ok=True)
    with requests.Session() as s:
        for i in range(15):
            path = d / f"{i:02d}.json"
            if not path.exists():
                for t in range(5):
                    try:
                        r = s.get(
                            "https://archive.org/services/search/v1/scrape",
                            params=p,
                            timeout=60,
                        )
                        r.raise_for_status()
                        x = r.json()
                        if abs(x["total"] - (100353 - i * 10000)) > 500:
                            raise ValueError(x["total"])
                        path.write_bytes(r.content)
                        break
                    except (requests.RequestException, ValueError) as e:
                        if t == 4:
                            raise
                        print(type(e), str(e)[:100], flush=True)
                        time.sleep(5 + t * 5)
                time.sleep(1)
            x = json.loads(path.read_bytes())
            print(
                i,
                len(x["items"]),
                x["total"],
                hashlib.sha256(path.read_bytes()).hexdigest(),
                flush=True,
            )
            if not x.get("cursor"):
                break
            p["cursor"] = x["cursor"]


if __name__ == "__main__":
    download()
