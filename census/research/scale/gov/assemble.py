import collections
import csv
import datetime
import json
import re
from pathlib import Path

import requests

reports = {
    594: "Azerbaijan Statistical Indicators 2026",
    637: "Burkina Faso post-primary and secondary education statistical yearbook 2022/23",
    692: "Bermuda Monetary Authority 2025 Annual Report",
    2566: "Samoa Population and Housing Census 2021 report",
    617: "Bangladesh Statistical Yearbook 2025",
    636: "Burkina Faso fifth population and housing census statistical tables",
    737: "Bahamas 2022 census second release on household and dwelling characteristics",
    853: "Cook Islands National Health Information Bulletin 2025",
    854: "Cook Islands Education Statistics Report 2023",
    963: "Djibouti private sector panorama 2021",
    1253: "Guam Statistical Yearbook 2024",
    1504: "Saint Kitts and Nevis population and housing census summary report",
    1695: "Madagascar third population and housing census provisional results",
    1813: "Malawi Households and Living Conditions Report",
    2443: "Tanzania census results report (matokeo.pdf)",
    2444: "Bank of Tanzania annual report, English edition, file 2025122912344593",
    2463: "Bank of Uganda Annual Integrated Report 2025/26",
    2757: "Morocco HCP regional atlas, Laâyoune regional office (atlas_final_r02.pdf)",
    2772: "United States Census Bureau 1980 Northern Mariana Islands census publication",
    2787: "Central Bank of Nigeria 2025 Annual Report and Statement of Accounts",
}
out = []
manifest = []
today = datetime.datetime.now(datetime.UTC).date().isoformat()


def add(i, scope, n, unit, size, access, hashes, url, note):
    out.append(
        [
            i,
            scope,
            n,
            unit,
            size,
            f"{size / 10**12:.12f}",
            access,
            hashes,
            url,
            today + " UTC. " + note,
        ]
    )


urls = json.loads(Path("probe.json").read_text())
for i, size, h, headers in json.loads(Path("result.json").read_text()):
    if int(i) not in reports or not size:
        continue
    assert re.fullmatch("[0-9a-f]{64}", h)
    digest = "Local SHA-256 " + h + ". "
    if headers.get("Content-MD5"):
        digest += (
            "Storage endpoint Content-MD5 (base64) " + headers["Content-MD5"] + "."
        )
    else:
        digest += "Publisher checksum unknown."
    add(
        int(i),
        "One PDF sample. " + reports[int(i)],
        1,
        "PDF file",
        size,
        "Public HTTPS PDF",
        digest,
        urls[i],
        "Full response body counted locally. No extrapolation to other publications or underlying data.",
    )

for i, k, name in [
    (386, "tran", "Munich transport"),
    (387, "mobilitat", "Zürich mobility"),
    (1632, "lu", "Luxembourg STATEC"),
]:
    if k == "lu":
        url = "https://data.public.lu/api/1/datasets/?organization=56f3c3390d6ceb1b0b4030e8&page_size=100"
        datasets = json.loads(Path("lu.json").read_text())
    else:
        url, datasets = json.loads(Path(k + ".json").read_text())
    assert len({d["id"] for d in datasets}) == len(datasets)
    items = [(d["id"], r) for d in datasets for r in d["resources"]]
    selected = []
    counts = collections.Counter()
    for ds, r in items:
        size = int(r.get("filesize" if k == "lu" else "size") or 0)
        if size <= 0:
            continue
        if k == "lu":
            check = r.get("checksum") or {}
            alg, value = check.get("type", ""), check.get("value", "")
        else:
            value = r.get("hash") or ""
            alg = "unspecified" if value else ""
        if value:
            assert re.fullmatch("[0-9a-fA-F]+", value)
            counts[alg] += 1
        selected.append([i, ds, r["id"], size, alg, value, r["url"], today])
    assert len({x[6] for x in selected}) == len(selected)
    manifest.extend(selected)
    digest = (
        "Publisher catalogue fields among sized resources. "
        + ", ".join(
            f"{count} hashes with algorithm {alg}" for alg, count in counts.items()
        )
        + ". Values not independently checked."
    )
    add(
        i,
        name + " catalogue subset with positive resource sizes",
        len(selected),
        "catalogue resources",
        sum(x[3] for x in selected),
        "Public JSON catalogue",
        digest,
        url,
        f"{len(datasets)} datasets and {len(items)} resource entries. Sum excludes {len(items) - len(selected)} missing or zero sizes. Distinct URLs may have overlapping data. No payload downloads.",
    )

for i, k in [(382, "JORF"), (2692, "CASS"), (2693, "JORF")]:
    url = f"https://echanges.dila.gouv.fr/OPENDATA/{k}/Freemium_{k.lower()}_global_20261108-140000.tar.gz"
    r = requests.head(url, headers={"Accept-Encoding": "identity"}, timeout=15)
    if r.status_code != 200:
        continue
    note = "HTTP HEAD Content-Length only. Excludes later updates. "
    note += (
        "IDs 382 and 2693 identify this same file. Count once."
        if k == "JORF"
        else "CASS only, excluding other judicial series."
    )
    add(
        i,
        "French DILA " + k + " global snapshot of 8 November 2026",
        1,
        "compressed archive",
        int(r.headers["Content-Length"]),
        "Public HTTPS metadata",
        "",
        "" + url,
        note,
    )


def save(path, keys, rows):
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(keys.split())
        w.writerows(sorted(rows))


save("gov.csv", "id scope records unit bytes tb access hashes url notes", out)
save(
    "gov-resources.csv",
    "id dataset_id resource_id bytes publisher_algorithm publisher_value url date_utc",
    manifest,
)
