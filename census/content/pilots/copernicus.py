"""Check the pinned 1 June 2026 CSV catalogues. Never fetch satellite products."""

import csv
import hashlib
import io
import re
from urllib.request import urlopen

FILES = [
    ("S1A", "164c2fa8-f965-435d-86d2-db039fd04b1c",
     "0ed6cba8d2c3b02a91d2c7c7b088f70e8dd5ce008e5a3641ab7297c5519d1cf3"),
    ("S2A", "f02ccb14-b81f-42d2-9b7a-7ef069fbb134",
     "7934647b274757f2c862e8a1cd4175b14d2f6bc03f6ad9533c47b204e1cf8912"),
    ("S3A", "d85dead8-3eac-46ee-9611-7e98fc8a2da4",
     "ff4bcb962f29a74380b89fffe115e4e20f04783a4e88c1eeda53c557466995b9"),
]


def measure(platform, identifier, expected):
    url = f"https://api.csv.dataspace.copernicus.eu/odata/v1/Csvs%28{identifier}%29/$value"
    with urlopen(url, timeout=60) as response:
        raw = response.read(5_000_000)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{platform} catalogue changed")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf8")), delimiter=";"))
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Repeated product")
    for row in rows:
        if not (row["checksumalgorithm"] == "MD5" and row["s3path"].startswith("s3://")
                and re.fullmatch("[0-9a-fA-F]{32}", row["checksumvalue"])):
            raise ValueError("Unexpected checksum or storage reference")
    print(platform, len(raw), len(rows), sum(int(row["contentlength"]) for row in rows))


if __name__ == "__main__":
    print("platform CSV_bytes rows reported_product_bytes")
    for entry in FILES:
        measure(*entry)
