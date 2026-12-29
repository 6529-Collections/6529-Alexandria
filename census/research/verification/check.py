"""Check the saved screening table without making network requests."""

import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(file):
    with (BASE / file).open(encoding="utf-8-sig", newline="") as stream:
        return list(
            csv.DictReader(stream, delimiter="\t" if file.endswith(".tsv") else ",")
        )


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    screen = load("screen.tsv")
    inputs = load("ia/inputs.csv")
    evidence = (
        load("culture/culture.csv")
        + load("culture/extra.csv")
        + load("scales/scales.csv")
    )
    observations = Counter(row["id"] for row in evidence)
    require(len(observations) == 105 and len(evidence) == 112, "source totals")
    for item in evidence:
        if item["bytes"]:
            require(Decimal(item["bytes"]) == Decimal(item["tb"]) * 10**12, item["id"])
    hits = {r["id"]: r for r in load("ia/candidate-counts.csv")}
    require(len(hits) == 22, "Archive candidate queries")
    require(len(screen) == 2838, "survey length")
    source_index = {(v["id"], v["field"], v["source"]) for v in load("sources.tsv")}
    for i, (row, candidate) in enumerate(zip(screen, inputs, strict=True), 1):
        key = str(i)
        require(row["id"] == key, f"row order {i}")
        for name in ("custodian_candidate", "collection_candidate"):
            require(row[name] == candidate[name], f"{name} {i}")
        require(
            int(row["source_observations"]) == observations[key], f"observations {i}"
        )
        require((row["status"] == "scoped") == bool(observations[key]), f"status {i}")
        if key in hits:
            require(
                row["ia_index_results"] == hits[key]["ia_result_count"], f"IA count {i}"
            )
        else:
            require(not row["ia_index_results"], f"unsupported IA count {i}")
        if row["decimal_tb"]:
            expected = round(Decimal(row["decimal_tb"]) * 20, 6)
            require(Decimal(row["transfer_scenario_usd"]) == expected, f"transfer {i}")
        else:
            require(not row["transfer_scenario_usd"], f"unknown size {i}")
        if row["records"]:
            require(row["unit"] and row["count_scope"], f"missing unit or scope {i}")
        for field, value, source in (
            ("identity", "source", "source"),
            ("count", "records", "count_url"),
            ("size", "decimal_tb", "size_url"),
            ("access", "access", "access_url"),
            ("hash", "hash_evidence", "hash_url"),
        ):
            if row[value]:
                require(
                    row[source].startswith(("https://", "http://")),
                    f"source {i} {field}",
                )
                if not observations[key]:
                    require(
                        (key, field, row[source]) in source_index,
                        f"citation {i} {field}",
                    )
                require(row["status"] != "unresolved", f"unresolved claim {i}")
    ranks = sorted(int(row["pilot_rank"]) for row in screen if row["pilot_rank"])
    require(ranks == list(range(1, 11)), "pilot ranks")
    print(Counter(row["status"] for row in screen))
    for field in ("records", "decimal_tb", "access", "hash_evidence"):
        print(field, sum(bool(row[field]) for row in screen))


if __name__ == "__main__":
    main()
