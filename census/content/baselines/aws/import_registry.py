# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML==6.0.3"]
# ///
"""Read one public registry revision. No AWS credentials or bucket requests."""

import argparse
import csv
import hashlib
import io
import tarfile
from pathlib import Path
from urllib.request import urlopen

import yaml

REV = "4c094ab96b312233c4d7691b3d2b77e2bdbcc3e2"
SOURCE = f"https://codeload.github.com/awslabs/open-data-registry/tar.gz/{REV}"
LINK = f"https://github.com/awslabs/open-data-registry/blob/{REV}/datasets/"
PIN = "fb5dba8880b60fa3757593d145aa8ea7480a2191afa82feaf6e3d7ef48da9ce5"


def datasets(raw):
    digest = hashlib.sha256()
    prefix = f"open-data-registry-{REV}/datasets/"
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        for item in sorted(archive, key=lambda x: x.name):
            if not item.isfile() or not item.name.startswith(prefix):
                continue
            data = archive.extractfile(item).read()
            digest.update(item.name.encode() + b"\0" + hashlib.sha256(data).digest())
            yield item.name.removeprefix(prefix), yaml.safe_load(data)
    if digest.hexdigest() != PIN:
        raise ValueError("Unexpected registry dataset files")


def render(raw):
    table = io.StringIO()
    writer = csv.writer(table, delimiter="\t", lineterminator="\n")
    writer.writerow(["title", "source", "deprecated", "s3_rows", "regions", "controlled",
                     "requester_pays_yes", "requester_pays_no", "account_yes", "account_no"])
    for name, doc in datasets(raw):
        resources = [r for r in doc["Resources"] if r["Type"] == "S3 Bucket"]
        regions = ",".join(sorted({r["Region"] for r in resources}))
        counts = [sum(r.get(key) is state for r in resources)
                  for key in ("RequesterPays", "AccountRequired") for state in (True, False)]
        writer.writerow([" ".join(doc["Name"].split()), LINK + name, int(bool(doc.get("Deprecated"))),
                         len(resources), regions, sum(bool(r.get("ControlledAccess")) for r in resources),
                         *counts])
    return table.getvalue().encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path, help="Local copy of the pinned GitHub tar.gz")
    args = parser.parse_args()
    if args.archive:
        source = args.archive.read_bytes()
    else:
        with urlopen(SOURCE, timeout=60) as response:
            source = response.read()
    result = render(source)
    with args.output.open("xb") as out:
        out.write(result)
    print(len(result), "bytes, SHA-256", hashlib.sha256(result).hexdigest())
