"""Check saved evidence and optionally extend the inventory export. No network calls."""

import base64
import csv
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
GROUPS = ["archives", "asia", "catalogues", "france", "ocean", "stats", "usdata"]
RESPONSE = {
    "31",
    "226",
    "237",
    "355",
    "830",
    "1041",
    "1058",
    "1203",
    "1373",
    "1376",
    "1412",
    "1514",
    "1941",
    "2319",
}
TOTALS = {"31": 120, "237": 166028, "355": 1551, "1203": 2259, "1941": 37091314}


def read(file):
    with (ROOT / file).open(encoding="utf-8-sig", newline="") as source:
        return list(
            csv.DictReader(
                source, delimiter="\t" if Path(file).suffix == ".tsv" else ","
            )
        )


def index(rows):
    result = {r["id"]: r for r in rows}
    assert len(result) == len(rows)
    return result


def tb(n):
    return format(Decimal(n) / 10**12, ".12f")


def url(s):
    u = urlsplit(s)
    assert u.scheme in {"http", "https"} and u.hostname and not u.username


def check_files(routes):
    groups = defaultdict(list)
    for group in GROUPS:
        if group == "stats":
            continue
        for r in read(group + "/files.csv"):
            assert routes[r["id"]]["group"] == group
            groups[r["id"]].append(r)
    for i, r in routes.items():
        if not r["algorithm"]:
            continue
        rows = groups[i]
        values = []
        for f in rows:
            if i == "2186":
                assert re.fullmatch("[0-9a-f]{40}", f["sha1"])
                value = f["md5"]
            else:
                value = f["digest"]
                if value:
                    assert f["algorithm"] == r["algorithm"]
            if not value:
                continue
            if i == "100":
                assert len(base64.b64decode(value, validate=True)) == 8
            else:
                size = {
                    "CRC32": 8,
                    "MD5": 32,
                    "SHA-1 and MD5": 32,
                    "Git blob SHA-1": 40,
                    "SHA-1": 40,
                }[r["algorithm"]]
                assert re.fullmatch("[0-9a-fA-F]+", value) and len(value) == size
            values.append(value)
        if i == "223":
            assert len(rows) == len(values) == 50
            continue
        assert len(values) == int(r["hash_count"]) and len(rows) == int(r["items"])
        size_field = "zip_bytes" if i == "1445" else "bytes"
        assert sum(int(f[size_field]) for f in rows) == (
            4840247011 if i == "49" else int(r["bytes"])
        )
    originals = read("originals.csv")
    assert len({r["file"] for r in originals}) == len(originals) == 371
    assert sum(int(r["bytes"]) for r in originals) == 4965343104
    for r in originals:
        assert re.fullmatch("[a-f0-9]{32}", r["md5"]) and re.fullmatch(
            "[a-f0-9]{40}", r["sha1"]
        )


def coverage(prior, routes, extra):
    sizes = set()
    hashes = set()
    for i, r in prior.items():
        if (
            r["previous_decimal_tb"]
            or (i not in {"167", "173"} and (r["volume_tb"] or r["observed_tb"]))
            or (r["inventory_relation"] == "scoped" and r["inventory_bytes"])
        ):
            sizes.add(i)
        observed = r["observed_hashes"]
        if (
            r["previous_hash_evidence"]
            or (
                i not in {"167", "173"}
                and (
                    r["hash_kind"] not in {"", "internal fixity"}
                    or (
                        observed
                        and (
                            not observed.startswith("Local ")
                            or "Storage endpoint Content-MD5" in observed
                        )
                    )
                )
            )
            or (r["inventory_relation"] == "scoped" and r["inventory_algorithm"])
        ):
            hashes.add(i)
    assert (len(sizes), len(hashes)) == (203, 112)
    sizes.update(i for i, r in routes.items() if r["bytes"] and i not in RESPONSE)
    sizes.update(extra)
    hashes.update(i for i, r in routes.items() if r["algorithm"])
    hashes.add("1516")
    assert (len(sizes), len(hashes)) == (221, 121)
    print("Cumulative size and checksum leads", len(sizes), len(hashes))


def main():
    search = index(read("../inventories/search.tsv"))
    review = index(read("attribution.tsv"))
    routes = index([dict(r, group=g) for g in GROUPS for r in read(g + "/results.csv")])
    extra = index(read("additional.csv"))
    assert set(review) == {i for i, r in search.items() if r["result"] == "related"}
    assert set(routes) == {
        i
        for i, r in search.items()
        if r["result"] in {"collection", "subset"}
        and r["route"] in {"bulk", "API", "inventory"}
    }
    for i, r in review.items():
        assert r["requested_title"] == search[i]["collection"]
        assert bool(r["scope"]) == bool(r["source"]) == (r["result"] != "pending")
        if r["source"]:
            url(r["source"])
    for i, r in routes.items():
        url(r["url"])
        assert r["scope"] and r["notes"]
        assert bool(r["bytes"]) == (r["status"] == "live")
        assert bool(r["algorithm"]) == (int(r["hash_count"] or 0) > 0)
        r["size_scope"] = (
            "response" if i in RESPONSE else "listed files" if r["bytes"] else ""
        )
        r["decimal_tb"] = tb(r["bytes"]) if r["bytes"] else ""
        r["scenario_total"] = str(TOTALS.get(i, ""))
        r["scenario_tb"] = (
            tb(Decimal(r["bytes"]) * TOTALS[i] / int(r["items"])) if i in TOTALS else ""
        )
    for i, r in extra.items():
        assert review[i]["result"] in {"exact", "subset"}
        url(r["url"])
        r["decimal_tb"] = tb(r["bytes"])
    assert int(extra["2201"]["bytes"]) == round(Decimal("127.98") * 2**20)
    assert int(extra["1516"]["bytes"]) == 4965343104
    assert len(review) == 460 and len(routes) == 46
    check_files(routes)
    samples = read("ocean/samples.csv")
    assert sum(int(r["bytes"]) for r in samples) == int(routes["1941"]["bytes"])
    assert sum(int(r["rows"]) for r in samples) == int(routes["1941"]["items"])
    assert all(int(r["total_results"]) == TOTALS["1941"] for r in samples)
    print(
        Counter(r["status"] for r in routes.values()),
        Counter(r["result"] for r in review.values()),
    )
    if len(sys.argv) == 1:
        return
    previous = index(read(Path(sys.argv[1]).resolve()))
    assert previous.keys() == index(read("../verification/screen.tsv")).keys()
    coverage(previous, routes, extra)
    rows = []
    for i, old in previous.items():
        row = {k: old[k] for k in ("id", "custodian", "collection")}
        for prefix, table in [
            ("tested", routes),
            ("attribution", review),
            ("additional", extra),
        ]:
            for key in next(iter(table.values())):
                if key not in {"id", "requested_title", "requested_owner"}:
                    row[prefix + "_" + key] = table.get(i, {}).get(key, "")
        row.update(old)
        rows.append(
            {
                k: "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v
                for k, v in row.items()
            }
        )
    with Path(sys.argv[2]).open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
