"""Read public DSpace metadata with Python 3.12 and Requests. Use a fresh folder to refresh the cache."""

import csv
import json
import re
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path

import requests


def fetch(s, u, p):
    if not p.exists():
        r = s.get(u, timeout=40)
        r.raise_for_status()
        d = r.json()
        p.write_bytes(r.content)
        return d
    return json.loads(p.read_bytes())


def sample(job):
    i, _, url = job
    cache = Path("cache") / str(i)
    cache.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        search = fetch(session, url, cache / "search.json")["_embedded"]["searchResult"]
        items = search["_embedded"]["objects"]
        total = search["page"]["totalElements"]
        prefix = url.split("/discover")[0]
        manifest = {}

        for obj in items:
            item = obj["_embedded"]["indexableObject"]["uuid"]
            assert re.fullmatch("[a-f0-9-]{36}", item)
            endpoint = prefix + "/core/items/" + item + "/bundles?embed=bitstreams"
            try:
                page = fetch(session, endpoint, cache / (item + ".json"))
                bundles = page["_embedded"]["bundles"]
                for bundle in bundles:
                    if bundle["name"] != ("ORE" if i == 2442 else "ORIGINAL"):
                        continue
                    bits = bundle["_embedded"]["bitstreams"]["_embedded"]["bitstreams"]
                    for b in bits:
                        n = b["sizeBytes"]
                        checksum = b["checkSum"]
                        digest = checksum["value"].lower()
                        algo = checksum["checkSumAlgorithm"]
                        assert re.fullmatch("[a-f0-9]+", digest)
                        assert (
                            len(digest)
                            == {"md5": 32, "sha256": 64, "sha1": 40}[
                                algo.lower().replace("-", "")
                            ]
                        )
                        key = b["uuid"]
                        assert re.fullmatch("[a-f0-9-]{36}", key)
                        record = (i, item, key, n, algo, digest, endpoint)
                        existing = manifest.setdefault(key, record)
                        assert existing == record
            except (requests.RequestException, KeyError, TypeError) as e:
                print(i, item, type(e).__name__, flush=True)
                raise

    return job, total, items, manifest, (cache / "search.json").stat().st_size


JOBS = [
    (
        660,
        "Université du Burundi, Bibliothèque centrale",
        "https://repository.ub.edu.bi/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail&scope=fb413ee6-b284-4d6b-a362-0ffd31ab8e71",
    ),
    (
        897,
        "Instituto Tecnológico de Costa Rica",
        "https://repositoriotec.tec.ac.cr/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        983,
        "Pontificia Universidad Católica Madre y Maestra (PUCMM)",
        "https://repositorioinvestigare.pucmm.edu.do/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        1003,
        "Universidad Central del Ecuador",
        "https://www.dspace.uce.edu.ec/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        1004,
        "Universidad de Cuenca",
        "https://dspace.ucuenca.edu.ec/server/api/discover/search/objects?dsoType=item&size=5",
    ),
    (
        1461,
        "Egerton University Library",
        "https://ir.egerton.ac.ke/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        1809,
        "Mzuzu University Library",
        "https://repository.mzuni.ac.mw/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        1843,
        "University of Namibia Library",
        "https://repository.unam.edu.na/server/api/discover/search/objects?dsoType=item&size=5",
    ),
    (
        1844,
        "Namibia University of Science and Technology Library",
        "https://ir.nust.na/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        2217,
        "Njala University",
        "https://dspace.njala.edu.sl/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        2279,
        "Universidad de El Salvador",
        "https://repositorio.ues.edu.sv/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        2285,
        "Instituto de Historia de El Salvador / Universidad de El Salvador",
        "https://repositorio.ues.edu.sv/server/api/discover/search/objects?dsoType=item&size=5&query=%22An%C3%A1lisis%20hist%C3%B3rico%20del%20desarrollo%20acad%C3%A9mico%20de%20la%20Universidad%20de%20El%20Salvador%22",
    ),
    (
        2298,
        "جامعة دمشق",
        "https://repository.damascusuniversity.edu.sy/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        2442,
        "Tanzania Commission for Science and Technology",
        "https://repository.costech.or.tz/server/api/discover/search/objects?dsoType=item&size=5",
    ),
    (
        2456,
        "Makerere University Library",
        "https://makir.mak.ac.ug/server/api/discover/search/objects?dsoType=item&size=5",
    ),
    (
        2593,
        "University of Pretoria Libraries",
        "https://repository.up.ac.za/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        2798,
        "Universidad Tecnológica de Panamá – Biblioteca",
        "https://ridda2.utp.ac.pa/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail",
    ),
    (
        2834,
        "Sol Plaatje University Library",
        "https://openhub.spu.ac.za/server/api/discover/search/objects?dsoType=item&size=25&embed=thumbnail&scope=ed4fad0f-d9f7-4fc9-8cc6-b1c4d758fdda",
    ),
]

LIMITS = {
    660: "The search is scoped to collection fb413ee6-b284-4d6b-a362-0ffd31ab8e71.",
    2285: "Title search for the history of the University of El Salvador. Related historical publications only. Instituto de Historia attribution remains open.",
    2442: "ORE metadata only. No original papers measured. The COSTECH repository name and its relationship to TaCRI remain to be confirmed.",
    2456: "University institutional repository linked from https://mulib.mak.ac.ug/digitisation/ . The library's other digital collections fall outside this sample.",
    2834: "Search scoped to ed4fad0f-d9f7-4fc9-8cc6-b1c4d758fdda. These two items do not establish language coverage.",
}


def write(filename, headers, rows):
    with Path(filename).open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        w.writerows(rows)


def main():
    results = []
    files = []
    scenarios = []
    with ThreadPoolExecutor(6) as p:
        for (i, org, url), total, items, manifest, response_bytes in p.map(
            sample, JOBS
        ):
            n = len(items)
            assert n > 0 and total >= n and manifest
            kind = "ORE" if i == 2442 else "ORIGINAL"
            algorithms = sorted({row[4] for row in manifest.values()})
            length = sum(row[3] for row in manifest.values())
            notes = (
                f"First search page of {n} items out of {total}. Only distinct {kind} bitstreams on the first embedded bundle and bitstream pages. No payloads read. "
                + LIMITS.get(i, "")
            )
            results.append(
                [
                    i,
                    "live",
                    f"{org} DSpace {kind} sample",
                    len(manifest),
                    "bitstreams",
                    length,
                    len(manifest),
                    ", ".join(algorithms),
                    url,
                    notes.strip(),
                ]
            )
            files.extend(sorted(manifest.values()))
            if n < total:
                estimate = Decimal(response_bytes) * total / n / 10**12
                scenarios.append(
                    [i, n, response_bytes, total, format(estimate, ".12f"), url]
                )
    write(
        "results.csv",
        [
            "id",
            "status",
            "scope",
            "items",
            "unit",
            "bytes",
            "hash_count",
            "algorithm",
            "url",
            "notes",
        ],
        results,
    )
    write(
        "files.csv",
        ["id", "item", "bitstream", "bytes", "algorithm", "digest", "url"],
        files,
    )
    write(
        "scenarios.csv",
        [
            "id",
            "sample_rows",
            "decoded_json_bytes",
            "query_total",
            "metadata_tb",
            "url",
        ],
        scenarios,
    )


if __name__ == "__main__":
    main()
