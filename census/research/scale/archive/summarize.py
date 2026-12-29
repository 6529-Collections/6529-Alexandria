"""Summarize a dated IA search and one sample per candidate."""

import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

from survey import COLLECTIONS, SUBJECTS


def export():
    summaries = []
    evidence = []
    for i, term in sorted({**COLLECTIONS, **SUBJECTS}.items()):
        d = json.loads(Path(f"{i}.json").read_bytes())
        items = d["items"]
        count = len(items)
        total = d["total"]
        sizes = [v.get("item_size") for v in items.values()]
        if not all(isinstance(s, int) and s >= 0 for s in sizes):
            raise ValueError(f"Missing length for {i}")
        storage = sum(sizes)
        is_collection = i in COLLECTIONS
        group = "collection" if is_collection else "text subject"
        scope = f'IA {group} "{term}"'
        date = "2026-12-29"
        note = f"{date}. "
        if count != total:
            scope += f", first {count:,} of {total:,} results"
            note += "Partial page set. "
        if is_collection:
            note += "Archive deposit only. Check versions and relationship to source. "
        else:
            note += "Tag query only. Topics can be ambiguous. No assertion of origin or completeness. "
        note += "Indexed item sizes can include derivatives and restricted files. "
        if i in (788, 2624):
            note += "IDs 788 and 2624 use the same Statistics Canada deposit, not a census-only selection. "
        if i in (382, 2693):
            note += "IDs 382 and 2693 measure the same periodical. "
        if i == 1371:
            note += "Public Library of India deposit as a proxy only. "
        if i == 401:
            note += "Historical Textbooks only. "
        if i == 167:
            note += "Wikipedia Dumps only. "
        if i == 65:
            note += "One deposit cannot establish Harvard Dataverse coverage. "
        if i == 157:
            note += "The Wikimedia Commons Gargle collection only. "
        manifest = "".join(
            f"{key}\t{items[key]['item_size']}\n" for key in sorted(items)
        )
        digest = hashlib.sha256(manifest.encode()).hexdigest()
        sample = Path("examples") / f"{i}.json"
        ex = json.loads(sample.read_bytes()) if sample.is_file() else {}
        checks = ""
        if ex:
            checks = "Sample only. IA reports SHA-1 and MD5 for one original file. See examples.csv."
            if ex["url"].split("/")[-2] not in items:
                raise ValueError("sample outside results")
        evidence.append(
            dict(
                id=i,
                index_results=total,
                included=count,
                inventory_sha256=digest,
                **{
                    k: ex.get(k, "")
                    for k in ("url", "file_bytes", "format", "sha1", "md5")
                },
            )
        )
        summaries.append(
            {
                "id": i,
                "scope": scope,
                "records": count,
                "unit": "indexed IA items",
                "bytes": storage,
                "tb": format(Decimal(storage) / 10**12, "f"),
                "access": "IA scrape and item metadata APIs",
                "hashes": checks,
                "url": d["url"],
                "notes": note.strip(),
            }
        )
    for name, rows in [("archive.csv", summaries), ("examples.csv", evidence)]:
        with open(name, "w", encoding="utf8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(
        len(summaries),
        len(COLLECTIONS),
        len(SUBJECTS),
        sum(bool(v["sha1"]) for v in evidence),
    )


if __name__ == "__main__":
    export()
