import base64
import concurrent.futures as cf
import hashlib
import json
from pathlib import Path

import requests


def fetch(pair):
    i, url = pair
    try:
        with requests.get(
            url, headers={"Accept-Encoding": "identity"}, stream=True, timeout=(8, 20)
        ) as r:
            r.raise_for_status()
            if (
                r.status_code != 200
                or r.headers.get("Content-Encoding", "identity") != "identity"
            ):
                raise ValueError("unexpected encoding or status")
            length = int(r.headers.get("Content-Length", "0"))
            stream = r.iter_content(chunk_size=131072)
            chunk = next(stream)
            if b"%PDF-" not in chunk[:1024]:
                raise ValueError("wrong file")
            fields = {
                k: r.headers[k]
                for k in (
                    "Content-MD5",
                    "Digest",
                    "Content-Digest",
                    "x-amz-checksum-sha256",
                    "x-goog-hash",
                )
                if k in r.headers
            }
            if length > 32_000_000:
                raise ValueError("cap")
            h = hashlib.sha256(chunk)
            md5 = hashlib.md5(chunk, usedforsecurity=False)
            n = len(chunk)
            for b in stream:
                n += len(b)
                if n > 32_000_000:
                    raise ValueError("cap")
                h.update(b)
                md5.update(b)
            if (
                fields.get("Content-MD5")
                and base64.b64encode(md5.digest()).decode() != fields["Content-MD5"]
            ):
                raise ValueError("MD5 mismatch")
            if length and length != n:
                raise ValueError("incomplete")
            return [i, n, h.hexdigest(), fields]
    except (requests.RequestException, ValueError, StopIteration) as e:
        return [i, 0, type(e).__name__, {}]


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(6) as pool:
        results = list(
            pool.map(fetch, json.loads(Path("probe.json").read_text()).items())
        )
        Path("result.json").write_text(json.dumps(results, indent=2))
        for i, n, h, k in results:
            print(i, n, h and h[:12], k)
