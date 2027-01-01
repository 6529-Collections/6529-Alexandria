"""Reconcile the three groups of measurements with the recheck export."""

import csv
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    values = {}
    for group in ["universities", "government", "archives"]:
        files = defaultdict(list)
        for f in read(group + "/files.csv"):
            files[f["id"]].append(f)
        for r in read(group + "/results.csv"):
            i = r["id"]
            assert i not in values and r["url"].startswith(("https://", "http://"))
            rows = files.pop(i, [])
            if i == "107":
                rows = read("archives/bags.csv")
                assert len({v["url"] for v in rows}) == len(rows) == 81
                assert sum(int(v["files"]) for v in rows) == int(r["items"])
                assert int(rows[0]["files"]) == int(r["hash_count"])
            else:
                assert int(r["hash_count"] or 0) == len(rows)
            if group == "government":
                zips = {}
                for f in rows:
                    assert re.fullmatch("[a-f0-9A-F]{8}", f["crc32"])
                    assert zips.setdefault(f["url"], f["zip_bytes"]) == f["zip_bytes"]
                if zips:
                    assert len(zips) == int(r["items"]) and sum(
                        map(int, zips.values())
                    ) == int(r["bytes"])
            else:
                assert sum(int(f["bytes"]) for f in rows) == int(r["bytes"])
                if i != "107":
                    for f in rows:
                        assert re.fullmatch(
                            "[a-fA-F0-9]{32}", f.get("md5") or f.get("digest")
                        )
                        if group == "archives":
                            assert re.fullmatch("[0-9a-f]{40}", f["sha1"])
            r["group"] = group
            r["decimal_tb"] = format(Decimal(r["bytes"]) / 10**12, "f")
            r["relation"] = "related" if i in {"711", "2285"} else "sample"
            r["scenario_tb"] = ""
            r["scenario_scope"] = ""
            if i == "107":
                r["scenario_tb"] = format(Decimal(r["decimal_tb"]) * 3128 / 81, ".6f")
                r["scenario_scope"] = "Versioned directory payloads, including overlap"
            values[i] = r
        assert not files
    for s in read("universities/scenarios.csv"):
        r = values[s["id"]]
        estimate = (
            Decimal(s["decoded_json_bytes"])
            * int(s["query_total"])
            / int(s["sample_rows"])
            / 10**12
        )
        assert abs(estimate - Decimal(s["metadata_tb"])) <= Decimal("0.000000000001")
        r["scenario_tb"] = s["metadata_tb"]
        r["scenario_scope"] = "Search metadata with response envelopes"
    assert len(values) == 74
    print(
        "Observations",
        len(values),
        "with checksums",
        sum(bool(r["algorithm"]) for r in values.values()),
    )
    if len(sys.argv) == 1:
        return
    previous = read(Path(sys.argv[1]).resolve())
    assert len(previous) == len({r["id"] for r in previous}) == 2838
    assert values.keys() <= {r["id"] for r in previous}
    with Path(sys.argv[2]).open("x", encoding="utf-8-sig", newline="") as out:
        fields = ["sample_" + k for k in next(iter(values.values())) if k != "id"]
        w = csv.DictWriter(out, fieldnames=[*previous[0], *fields])
        w.writeheader()
        for row in previous:
            for k, v in values.get(row["id"], {}).items():
                if k != "id":
                    row["sample_" + k] = (
                        "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v
                    )
            w.writerow(row)


if __name__ == "__main__":
    main()
