import csv
import re
from decimal import Decimal


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


gov = load("gov.csv")
resources = load("gov-resources.csv")
assert len({row["id"] for row in gov}) == len(gov)
for row in gov:
    assert Decimal(row["tb"]) * 10**12 == int(row["bytes"])
    if row["unit"] == "catalogue resources":
        eligible = [item for item in resources if item["id"] == row["id"]]
        assert len(eligible) == int(row["records"])
        assert sum(int(item["bytes"]) for item in eligible) == int(row["bytes"])
    if row["unit"] == "PDF file":
        assert re.search("Local SHA-256 [0-9a-f]{64}", row["hashes"])
for item in resources:
    assert (
        re.fullmatch("[a-f0-9]{32,40}", item["publisher_value"])
        if item["publisher_algorithm"]
        else not item["publisher_value"]
    )
    assert item["url"].startswith(("http://", "https://")) and "?" not in item["url"]
    if item["publisher_algorithm"] in ["sha1", "md5"]:
        assert (
            len(item["publisher_value"])
            == {"sha1": 40, "md5": 32}[item["publisher_algorithm"]]
        )
print(len(gov), len(resources), sum(bool(r["publisher_value"]) for r in resources))
