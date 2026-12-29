"""Validate the dated evidence and regenerate the conditional transfer scenarios offline."""

import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
TB = 10**12


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t" if name.endswith(".tsv") else ","))


def unique(rows):
    by_id = {r["id"]: r for r in rows}
    assert len(by_id) == len(rows)
    return by_id


def scenarios(review):
    rates = defaultdict(list)
    for r in read("calibration/calibration.csv"):
        rates[r["unit"]].append((int(r["bytes"]), int(r["records"])))
    for r in read("calibration/newspapers.csv"):
        for key in ("jp2_zip", "ocr_txt"):
            rates[key].append((int(r[key + "_bytes"]), int(r["pages"])))
    for i, r in review.items():
        unit = r["count_unit"].lower()
        if unit in (
            "records",
            "metadata records",
            "digital records",
            "bibliographic records",
            "catalogue records",
            "catalog records",
            "archival descriptions",
            "specimen records",
        ):
            models = ("edition", "museum object")
        elif i in {"51", "203", "342", "1057", "2160"}:
            assert unit == "pages"
            models = ("jp2_zip", "ocr_txt")
        else:
            continue
        count = int(r["count_number"])
        for model in models:
            groups = rates[model]
            means = [Decimal(size) / n for size, n in groups]
            pooled = Decimal(sum(size for size, n in groups)) / sum(
                n for size, n in groups
            )
            yield dict(
                id=i,
                count=str(count),
                unit=unit,
                model=model,
                **{
                    label: format(rate * count / TB, ".12f")
                    for label, rate in zip(
                        ("low_tb", "pooled_tb", "high_tb"),
                        (min(means), pooled, max(means)),
                    )
                },
            )


def check_commons():
    groups = defaultdict(dict)
    hashes = set()
    for r in read("commons/files.csv"):
        digest = r["sha1"]
        assert re.fullmatch("[a-f0-9]{40}", digest) and digest not in hashes
        hashes.add(digest)
        groups[r["id"]][int(r["pageid"])] = (int(r["bytes"]), digest)
    assert len(hashes) == 59268
    summary = unique(read("commons/measured.csv"))
    assert groups.keys() == summary.keys()
    for i, group in groups.items():
        rows = "".join(
            f"{page}\t{size}\t{digest}\n"
            for page, (size, digest) in sorted(group.items())
        )
        assert hashlib.sha256(rows.encode()).hexdigest() == summary[i]["tsv_sha256"]
        assert len(group) == int(summary[i]["files"])
        assert sum(size for size, digest in group.values()) == int(summary[i]["bytes"])


def main():
    original = unique(read("../verification/screen.tsv"))
    review = unique(read("review.tsv"))
    assert set(review) == {i for i, r in original.items() if r["status"] != "scoped"}
    assert Counter(r["prior"] for r in review.values()) == {
        "screened": 886,
        "unresolved": 1847,
    }
    units = {"bytes": 1, "b": 1}
    for n, prefix in enumerate("kmgtpe", 1):
        units[prefix + "b"] = 1000**n
        units[prefix + "ib"] = 1024**n
    volumes, hashes = set(), set()
    for i, r in review.items():
        assert (
            r["prior"] == original[i]["status"]
            and r["collection"] == original[i]["collection_candidate"]
        )
        allowed = {"new"} if r["prior"] == "unresolved" else {"same page", "other page"}
        assert r["result"] in allowed | {"open"}
        assert bool(r["identity_url"]) == (r["result"] != "open")
        for key in ("identity", "count", "volume", "hash", "access"):
            link = r[key + "_url"]
            assert bool(link) == bool(r[key + "_scope"])
            if link:
                u = urlsplit(link)
                assert (
                    u.scheme in ("http", "https")
                    and u.hostname
                    and not u.username
                    and r["identity_url"]
                )
        if r["count_url"]:
            assert int(r["count_number"]) > 0 and r["count_unit"]
        if r["volume_url"]:
            assert r["volume_kind"] in {"holdings", "metadata", "release", "sample"}
            volumes.add(i)
            assert (
                Decimal(r["volume_number"]) * units[r["volume_unit"].lower()] / TB
                == Decimal(r["volume_tb"])
                > 0
            )
        if r["hash_url"]:
            assert r["hash_kind"] in {
                "published values",
                "sidecar",
                "API field",
                "internal fixity",
            }
            if r["hash_kind"] != "internal fixity":
                hashes.add(i)
    print(
        "Search evidence",
        len(volumes),
        "sizes,",
        len(hashes),
        "checksum leads excluding internal practice",
    )
    for group in ("commons", "geo", "gov", "releases", "archive"):
        rows = unique(read(f"{group}/{group}.csv"))
        assert rows.keys() <= review.keys()
        for i, r in rows.items():
            assert r["scope"] and r["url"].startswith(("https://", "http://"))
            if r["bytes"]:
                assert Decimal(r["bytes"]) / TB == Decimal(r["tb"]) > 0, (group, i)
        if group == "archive":
            assert unique(read("archive/examples.csv")).keys() == rows.keys()
            continue
        sizes = {i for i, r in rows.items() if r["tb"]}
        values = {
            i
            for i, r in rows.items()
            if r["hashes"]
            and (
                not r["hashes"].startswith("Local ")
                or "Storage endpoint Content-MD5" in r["hashes"]
            )
        }
        print(
            group,
            len(rows),
            "observations,",
            len(sizes),
            "sizes,",
            len(values),
            "checksum fields",
        )
        volumes.update(sizes - {"167", "173"})
        hashes.update(values - {"167", "173"})
    print(
        "Union excluding Archive survey and related samples 167 and 173",
        len(volumes),
        len(hashes),
    )
    assert len(volumes) == 123 and len(hashes) == 65
    assert len(volumes | {i for i, r in original.items() if r["decimal_tb"]}) == 185
    assert len(hashes | {i for i, r in original.items() if r["hash_evidence"]}) == 96
    for r in read("archive/examples.csv"):
        assert re.fullmatch("[a-f0-9]{40}", r["sha1"]) and re.fullmatch(
            "[a-f0-9]{32}", r["md5"]
        )
    lengths = {
        "crc32c": 8,
        "MD5": 32,
        "md5Hash": 32,
        "SHA-1": 40,
        "SHA-256": 64,
        "SHA-512": 128,
    }
    for r in read("geo/published.csv"):
        assert len(r["digest"]) == lengths[r["algorithm"]] and re.fullmatch(
            "[a-f0-9]+", r["digest"]
        )
    files = read("releases/openaire.tsv")
    assert len(files) == len({r["filename"] for r in files}) == 70
    assert sum(int(r["bytes"]) for r in files) == 388945479680
    assert all(re.fullmatch("md5:[a-f0-9]{32}", r["checksum"]) for r in files)
    check_commons()
    estimates = list(scenarios(review))
    if sys.argv[1:] == ["--write"]:
        with (ROOT / "estimates.tsv").open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=estimates[0], delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(estimates)
    assert estimates == read("estimates.tsv")
    print(len(estimates), "scenarios for", len({r["id"] for r in estimates}), "leads")


if __name__ == "__main__":
    main()
