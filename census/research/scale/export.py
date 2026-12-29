"""Join the lead register and the separate observation scopes into one spreadsheet."""

import csv
import sys
from collections import defaultdict

from check import read, unique


def export():
    prior = unique(read("../verification/screen.tsv"))
    search = unique(read("review.tsv"))
    details = defaultdict(dict)
    for group in ("releases", "commons", "geo", "gov", "archive"):
        for r in read(f"{group}/{group}.csv"):
            lead = r["id"]
            prefix = "ia" if group == "archive" else "observed"
            assert prefix + "_table" not in details[lead]
            details[lead][prefix + "_table"] = group
            details[lead].update(
                {prefix + "_" + k: v for k, v in r.items() if k != "id"}
            )
    for r in read("estimates.tsv"):
        details[r["id"]].update(
            {r["model"] + "_" + k: v for k, v in r.items() if k.endswith("_tb")}
        )
    for i, old in prior.items():
        row = {
            "id": i,
            "custodian": old["custodian_candidate"],
            "collection": old["collection_candidate"],
            "prior": old["status"],
            "result": "previously scoped",
        }
        row.update(search.get(i, {}))
        row.update(details[i])
        row.update(
            {
                "previous_" + k: v
                for k, v in old.items()
                if k
                not in {"id", "collection_candidate", "custodian_candidate", "status"}
            }
        )
        yield {
            k: "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v
            for k, v in row.items()
        }


if __name__ == "__main__":
    rows = list(export())
    fields = list(dict.fromkeys(key for row in rows for key in row))
    fields.sort(key=lambda k: k.startswith("previous_"))
    with open(sys.argv[1], "x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
