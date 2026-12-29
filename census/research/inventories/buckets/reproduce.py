"""Measure bounded S3 listings with checksum-enabled HEAD requests. Requires requests."""

import base64
import concurrent.futures as cf
import csv
import threading
import xml.etree.ElementTree as ET
from urllib.parse import quote

import requests

# Lead, public bucket, prefix, maximum pages, checksum sample cap.
JOBS = [
    (92, "noaa-goes19", "ABI-L1b-RadF/2026/001/", 4, 2500),
    (344, "unidata-nexrad-level2", "2025/01/01/KTLX/", 2, 300),
    (95, "spacenet-dataset", "AOIs/AOI_1_Rio/", 10, 5),
    (349, "spacenet-dataset", "SpaceNet_Off-Nadir_Dataset/", 1, 1),
    (345, "sentinel-s2-l2a", "products/2025/1/1/", 100, 5),
    (98, "gbif-open-data-us-east-1", "occurrence/2026-12-01/", 100, 15000),
    (416, "noaa-isd-pds", "data/2024/", 40, 15000),
    (421, "noaa-ghcn-pds", "csv.gz/2", 2, 300),
    (424, "ncar-cesm-lens", "atm/", 100, 8),
    (350, "deafrica-services", "gm_ls8_annual_lowres/", 8, 10),
]
local = threading.local()


def session():
    if not hasattr(local, "s"):
        local.s = requests.Session()
        local.s.mount("https://", requests.adapters.HTTPAdapter(max_retries=2))
    return local.s


def head(pair):
    url, length = pair
    r = session().head(url, headers={"x-amz-checksum-mode": "ENABLED"}, timeout=12)
    r.raise_for_status()
    assert int(r.headers["Content-Length"]) == length
    if r.headers.get("x-amz-checksum-type") == "FULL_OBJECT":
        for alg, n in [
            ("sha256", 32),
            ("sha1", 20),
            ("crc64nvme", 8),
            ("crc32c", 4),
            ("crc32", 4),
        ]:
            value = r.headers.get("x-amz-checksum-" + alg)
            if value:
                assert len(base64.b64decode(value, validate=True)) == n
                return alg.upper(), value
    return "", ""


def measure(job):
    i, bucket, prefix, limit, cap = job
    region = ".af-south-1" if bucket.startswith("deafrica") else ""
    base = f"https://{bucket}.s3{region}.amazonaws.com/"
    params = {"list-type": 2, "prefix": prefix, "max-keys": 1000}
    objects = {}
    for page in range(limit):
        r = session().get(base, params=params, timeout=20)
        r.raise_for_status()
        if page == 0:
            link = r.url
        root = ET.fromstring(r.content)
        for item in root.findall("{*}Contents"):
            key = item.findtext("{*}Key")
            assert key.startswith(prefix) and key not in objects
            objects[key] = int(item.findtext("{*}Size"))
        truncated = root.findtext("{*}IsTruncated") == "true"
        if not truncated:
            break
        params["continuation-token"] = root.findtext("{*}NextContinuationToken")
        assert params["continuation-token"]
    assert objects
    selected = [(base + quote(k), v) for k, v in sorted(objects.items()) if v][:cap]
    with cf.ThreadPoolExecutor(4) as pool:
        sample = [
            (i, u, v, a, d)
            for (u, v), (a, d) in zip(selected, pool.map(head, selected))
        ]
    algs = sorted({v[3] for v in sample if v[3]})
    scope = f"{bucket} / {prefix}"
    count = sum(bool(v[3]) for v in sample)
    extent = (
        f"First {limit} listing pages only"
        if truncated
        else "All listed keys for prefix"
    )
    notes = f"{extent}. HEAD checked first {len(selected)} nonempty keys. Digest count covers full-object headers only."
    print(i, len(objects), sum(objects.values()), count, algs, flush=True)
    return [
        i,
        scope,
        len(objects),
        "S3 objects",
        sum(objects.values()),
        count,
        " + ".join(algs),
        link,
        notes,
    ], sample


def save(name, fields, rows):
    with open(name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split(","))
        w.writerows(rows)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(5) as p:
        futures = [p.submit(measure, job) for job in JOBS]
        results = [f.result() for f in futures]
    save(
        "inventory.csv",
        "id,scope,items,unit,bytes,digest_count,algorithm,url,notes",
        [r for r, s in results],
    )
    save(
        "headers.csv",
        "id,url,bytes,algorithm,base64",
        [row for r, s in results for row in s],
    )
