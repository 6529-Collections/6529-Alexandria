"""Reconcile inventories offline and optionally extend the previous census export."""

import base64
import csv
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
RELATED = {
    "71",
    "115",
    "167",
    "170",
    "219",
    "354",
    "363",
    "563",
    "1728",
    "1895",
    "2231",
    "2764",
}
GROUPS = ("buckets", "ckan", "dumps", "libraries", "osm", "repositories", "stac")


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as src:
        return list(
            csv.DictReader(src, delimiter="\t" if str(name).endswith(".tsv") else ",")
        )


def index(rows):
    by_id = {r["id"]: r for r in rows}
    assert len(by_id) == len(rows)
    return by_id


def url(s):
    u = urlsplit(s)
    assert u.scheme in ("https", "http") and u.hostname and not u.username


def digest(value, algorithm):
    sizes = {"md5": 32, "sha1": 40, "sha256": 64, "unspecified": 32}
    assert (
        re.fullmatch("[0-9A-Fa-f]+", value)
        and len(value) == sizes[algorithm.lower().replace("-", "")]
    )


def inventory():
    rows = []
    for group in GROUPS:
        for r in read(group + "/inventory.csv"):
            url(r["url"])
            assert r["scope"] and r["notes"] and int(r["items"]) > 0
            assert 0 <= int(r["digest_count"] or 0) <= int(r["items"])
            assert bool(r["algorithm"]) == (int(r["digest_count"] or 0) > 0)
            if r["bytes"]:
                assert int(r["bytes"]) > 0
            r["table"] = group
            r["relation"] = "related" if r["id"] in RELATED else "scoped"
            r["decimal_tb"] = (
                format(Decimal(r["bytes"]) / 10**12, "f") if r["bytes"] else ""
            )
            rows.append(r)
    return index(rows)


def reconcile(inv):
    seen = set()
    for name, key in (
        ("buckets/headers", "url"),
        ("ckan/digests", "url"),
        ("dumps/manifest", "file"),
        ("libraries/packages", "url"),
        ("repositories/files", "file"),
        ("stac/granules", "concept"),
        ("osm/snapshots", "url"),
    ):
        groups = defaultdict(list)
        for r in read(name + ".csv"):
            i = r.get("id", "385")
            assert inv[i]["table"] == name.split("/")[0]
            assert (i, r[key]) not in seen
            seen.add((i, r[key]))
            groups[i].append(r)
        for i, rs in groups.items():
            v = inv[i]
            count = 0
            for r in rs:
                if "url" in r:
                    url(r["url"])
                if name == "buckets/headers":
                    if r["base64"]:
                        assert r["algorithm"] == v["algorithm"]
                        assert (
                            len(base64.b64decode(r["base64"], validate=True))
                            == {"CRC32": 4, "CRC64NVME": 8}[r["algorithm"]]
                        )
                        count += 1
                    else:
                        assert not r["algorithm"]
                elif "publisher_hash" in r:
                    digest(r["publisher_hash"].removeprefix("md5:"), v["algorithm"])
                    count += 1
                elif "digest" in r:
                    assert r["algorithm"] == v["algorithm"]
                    digest(r["digest"], r["algorithm"])
                    count += 1
                else:
                    algorithms = {k for k in ("md5", "sha1", "sha256") if r.get(k)}
                    for algo in algorithms:
                        digest(r[algo], algo)
                    if name == "dumps/manifest":
                        assert algorithms == set(
                            v["algorithm"].lower().replace("-", "").split(" and ")
                        )
                    count += bool(algorithms)
                    if name == "osm/snapshots":
                        digest(r["piece_list_sha256"], "SHA-256")
                        n = int(r["piece_bytes"])
                        assert (int(r["bytes"]) + n - 1) // n == int(r["sha1_count"])
            assert count == int(v["digest_count"] or 0), i
            if count and name != "ckan/digests":
                assert len(rs) == int(v["items"])
                assert sum(int(r["bytes"]) for r in rs) == int(v["bytes"]), i
    assert {i for i, r in inv.items() if int(r["digest_count"] or 0)} <= {
        i for i, k in seen
    }


def main():
    prior = index(read("../scale/review.tsv"))
    search = index(read("search.tsv"))
    assert set(search) == {i for i, r in prior.items() if r["result"] == "open"}
    for i, r in search.items():
        assert r["collection"] == prior[i]["collection"]
        assert bool(r["scope"]) == bool(r["source"]) == (r["result"] != "open")
        assert bool(r["route"]) == bool(r["route_scope"]) == bool(r["route_url"])
        for link in ("source", "route_url"):
            if r[link]:
                url(r[link])
    counts = Counter(r["result"] for r in search.values())
    assert counts == {"collection": 180, "subset": 139, "related": 460, "open": 411}
    print(counts)
    inv = inventory()
    assert inv.keys() <= index(read("../verification/screen.tsv")).keys()
    reconcile(inv)
    assert (
        len(inv) == 59
        and sum(int(r["digest_count"] or 0) for r in inv.values()) == 49434
    )
    baseline = index(read("../verification/screen.tsv"))
    sizes = {i for i, r in baseline.items() if r["decimal_tb"]}
    hashes = {i for i, r in baseline.items() if r["hash_evidence"]}
    sizes.update(i for i, r in prior.items() if r["volume_tb"])
    hashes.update(
        i for i, r in prior.items() if r["hash_kind"] not in ("", "internal fixity")
    )
    for group_name in ("geo", "commons", "releases", "gov"):
        for row in read(f"../scale/{group_name}/{group_name}.csv"):
            i = row["id"]
            if i in ("167", "173"):
                continue
            if row["tb"]:
                sizes.add(i)
            evidence = row["hashes"]
            if evidence and (
                not evidence.startswith("Local ")
                or "Storage endpoint Content-MD5" in evidence
            ):
                hashes.add(i)
    assert (len(sizes), len(hashes)) == (185, 96)
    for i, r in inv.items():
        if r["relation"] == "scoped":
            if r["bytes"]:
                sizes.add(i)
            if r["algorithm"]:
                hashes.add(i)
    assert (len(sizes), len(hashes)) == (203, 112)
    print("Cumulative leads with sizes and checksums", len(sizes), len(hashes))
    print(
        "observations, sizes, checksum leads",
        len(inv),
        sum(bool(r["bytes"]) for r in inv.values()),
        sum(bool(r["algorithm"]) for r in inv.values()),
    )
    for label in ("scoped", "related"):
        group = [r for r in inv.values() if r["relation"] == label]
        print(
            label,
            len(group),
            sum(bool(r["bytes"]) for r in group),
            sum(bool(r["algorithm"]) for r in group),
        )
    if len(sys.argv) == 1:
        return
    previous = index(read(Path(sys.argv[1]).resolve()))
    assert previous.keys() == index(read("../verification/screen.tsv")).keys()
    assert {i for i, r in previous.items() if r["result"] == "open"} == search.keys()
    output = []
    for i, r in previous.items():
        record = {"id": i, "custodian": r["custodian"], "collection": r["collection"]}
        for prefix, table in (("search", search), ("inventory", inv)):
            for k in next(iter(table.values())):
                if k not in ("id", "collection"):
                    record[prefix + "_" + k] = table.get(i, {}).get(k, "")
        record.update(r)
        output.append(
            {
                k: "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v
                for k, v in record.items()
            }
        )
    with Path(sys.argv[2]).open("x", encoding="utf-8-sig", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=output[0])
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    main()
