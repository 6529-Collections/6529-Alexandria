"""Check the dated recheck offline and optionally extend a previous access export."""

import csv
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def read(name):
    path = ROOT / name
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ","))
    by_id = {row["id"]: row for row in rows}
    assert len(by_id) == len(rows)
    return by_id


def check_examples(survey):
    examples = read("examples.csv")
    assert set(examples) == {"115", "138", "401", "532", "1031", "1579", "2230", "2258"}
    assert set(examples) <= survey.keys()
    assert examples["115"]["bytes"] == "1263913477"
    assert examples["138"]["items"] == "12" and not examples["138"]["bytes"]
    for i, row in examples.items():
        assert row["scope"] and row["url"].startswith("https://")
        if i in ("115", "138"):
            assert not row["md5"] and not row["sha1"]
            continue
        assert row["url"].startswith("https://archive.org/metadata/") and row[
            "url"
        ].endswith("/files")
        assert row["unit"] in {"TAR", "PDF"} and row["items"] == "1"
        assert int(row["bytes"]) > 0
        assert re.fullmatch("[0-9a-f]{32}", row["md5"])
        assert re.fullmatch("[0-9a-f]{40}", row["sha1"])
        if i != "401":
            assert urlsplit(survey[i]["source"]).path == row["url"].replace(
                "https://archive.org/metadata/", "/details/"
            ).removesuffix("/files")
    return examples


def check():
    search = read("../inventories/search.tsv")
    access = read("../access/attribution.tsv")
    prior = {i: "open" for i, r in search.items() if r["result"] == "open"}
    prior.update({i: "pending" for i, r in access.items() if r["result"] == "pending"})
    assert Counter(prior.values()) == {"pending": 378, "open": 411}
    survey = read("attribution.tsv")
    assert survey.keys() == prior.keys()
    for i, row in survey.items():
        assert row["prior"] == prior[i]
        assert row["local_query"] and row["release_query"] and row["next_check"]
        assert all(
            value and not value.startswith(("=", "-", "+", "@"))
            for value in row.values()
            if value != ""
        )
        if row["result"] == "pending":
            assert (
                row["confidence"] == "unresolved"
                and not row["source"]
                and not row["scope"]
            )
        else:
            assert row["result"] in ("exact", "subset", "proposed correction")
            assert row["confidence"] == "provisional" and row["scope"]
            url = urlsplit(row["source"])
            assert url.scheme in ("https", "http") and url.hostname and not url.username
    counts = Counter((r["prior"], r["result"]) for r in survey.values())
    assert counts == {
        ("open", "pending"): 378,
        ("open", "exact"): 1,
        ("open", "subset"): 22,
        ("open", "proposed correction"): 10,
        ("pending", "pending"): 360,
        ("pending", "subset"): 15,
        ("pending", "proposed correction"): 3,
    }
    print(counts)
    return survey, check_examples(survey)


def export(previous, destination, survey, examples):
    rows = read(Path(previous).resolve())
    assert rows.keys() == read("../verification/screen.tsv").keys()
    assert {
        i
        for i, r in rows.items()
        if r["search_result"] == "open" or r["attribution_result"] == "pending"
    } == survey.keys()
    fields = [k for k in next(iter(survey.values())) if k != "id"]
    sample_fields = [k for k in next(iter(examples.values())) if k != "id"]
    output = []
    for i, r in rows.items():
        row = {k: r[k] for k in ("id", "custodian", "collection")}
        row.update({"recheck_" + k: survey.get(i, {}).get(k, "") for k in fields})
        row.update(
            {"example_" + k: examples.get(i, {}).get(k, "") for k in sample_fields}
        )
        assert not (set(r) & set(row)) - {"id", "custodian", "collection"}
        row.update(r)
        output.append(
            {
                k: "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v
                for k, v in row.items()
            }
        )
    with Path(destination).open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=output[0])
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    survey, examples = check()
    if len(sys.argv) == 3:
        export(*sys.argv[1:], survey, examples)
    elif len(sys.argv) != 1:
        raise SystemExit("Expected either no arguments or input and output CSV paths")
