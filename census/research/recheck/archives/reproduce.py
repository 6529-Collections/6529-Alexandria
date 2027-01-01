"""Read Archive metadata and Library of Congress BagIt declarations only."""

import csv
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ITEMS = {
    "460": ["andorra0000came"],
    "478": ["micro_IA41160224_0007", "micro_IA40244301_0321"],
    "532": ["isbn_9781552975459"],
    "549": ["naeb-b018-f04", "coralreefecosyst0000russ"],
    "701": ["micro_IA41948414_0031"],
    "810": ["micro_IA41948452_0187", "micro_IA40706409_0181"],
    "819": ["micro_IA41948422_0050", "micro_IA41153450_0485"],
    "924": ["b28075274", "monographofchris00andruoft"],
    "978": ["micro_IA41948431_0282"],
    "1031": ["micro_IA41948449_0212", "micro_IA41948452_0175"],
    "1038": ["historicaldictio0000conn"],
    "1079": ["aboveallcouragep0000arth", "operationcorpora0000midd"],
    "1085": ["micro_IA41153757_0892", "micro_IA41152657_0397"],
    "1236": [
        "1989-1995-south-georgia-and-south-sandwich-islands-territorial-sea-order-1989.-pdf"
    ],
    "1263": ["lineagesofstatef0000forr"],
    "1579": [
        "micro_IA41948411_0088",
        "batssaintlucial71pede",
        "McGillLibrary-108619-371",
    ],
    "1698": ["gri_33125010287049"],
    "1704": ["mindd", "micro_IA41152808_0158", "micro_IA41948445_0151"],
    "1804": ["spectrumguidetom0000unse_i2z2"],
    "1838": ["micro_IA40244301_0110"],
    "1929": ["oceanislandnauru0000albe", "DTIC_ADA073445"],
    "1938": ["DTIC_ADA073446", "historytradition0000unse", "savageislandacco0000thom"],
    "1971": ["rootsofreorganiz0000butt"],
    "2015": ["newfoundlandlabr0000unse_e4e0"],
    "2060": [
        "micro_IA41152638_0810",
        "birdsbatsofpalau0000prat",
        "archaeologyofpal0000osbo",
    ],
    "2230": ["gri_33125002907612", "sanmarinomitoest0000aldo"],
    "2258": ["bub_gb_LPlUAAAAcAAJ", "bub_gb_YL4EAAAAYAAJ"],
    "2330": ["micro_IA41948420_0052"],
    "2339": ["contributionston00kidd_0", "IA41539901_0028"],
    "2368": ["ethnologyoftokel0000gord", "micro_IA41152601_0131"],
    "2378": ["micro_IA40706427_0382", "micro_IA40706419_0065"],
    "2399": ["b22022107_0002", "b22022107_0001"],
    "2536": ["virginislandsofu00zabruoft", "1980censusofpo80155unse"],
    "2554": ["artsofvanuatu0000unse", "vanuatupoliticse0000unse"],
}
BASE = "https://chroniclingamerica.loc.gov/data/batches/"
table = []
files = []


def read(label, url):
    p = Path("cache") / label
    if not p.exists():
        r = requests.get(url, timeout=45)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p.read_bytes()


def dump(name, keys, data):
    with Path(name + ".csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(keys.split(","))
        writer.writerows(data)


def archive(ident):
    url = "https://archive.org/metadata/" + ident
    obj = json.loads(read(ident + ".raw", url))
    assert obj["metadata"]["identifier"] == ident
    out = []
    for f in obj["files"]:
        name = f["name"]
        if (
            f.get("source") != "original"
            or not name.lower().endswith((".zip", ".tar", ".pdf"))
            or name.endswith(("thumb_avif.zip", "scandata.zip"))
        ):
            continue
        n = int(f.get("size", 0))
        if n <= 0:
            continue
        assert re.fullmatch("[0-9a-f]{32}", f["md5"]) and re.fullmatch(
            "[0-9a-f]{40}", f["sha1"]
        )
        marked = (
            str(f.get("private")).lower() == "true"
            or str(obj["metadata"].get("access-restricted-item")).lower() == "true"
        )
        out.append((url, name, n, f["md5"], f["sha1"], int(marked)))
    assert out
    return out


def bag(k):
    url = BASE + k
    data = read(k[:-1] + ".txt", url + "bag-info.txt")
    m = re.search(rb"Payload-Oxum: (\d+)\.(\d+)", data)
    assert m
    return url, int(m[1]), int(m[2])


def main():
    Path("cache").mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for lead, idents in ITEMS.items():
            sample = sorted(row for group in pool.map(archive, idents) for row in group)
            assert len(sample) == len({(x[0], x[1]) for x in sample})
            files.extend((lead, *x) for x in sample)
            restricted = sum(x[-1] for x in sample)
            scope = "Archive original PDF, ZIP or TAR files in " + ", ".join(idents)
            note = f"Selected item metadata by title. Restriction flags on {restricted} files. Access untested. Excludes derivatives, thumb_avif.zip and scandata.zip. See files.csv for every URL. No national or partner holdings inferred."
            table.append(
                (
                    lead,
                    "live",
                    scope,
                    len(sample),
                    "files",
                    sum(x[2] for x in sample),
                    len(sample),
                    "MD5 and SHA-1",
                    sample[0][0],
                    note,
                )
            )
        listing = read("probe0", BASE).decode()
        names = sorted(set(re.findall('href="([0-9A-Za-z_]+_ver[0-9]+/)"', listing)))
        assert names[0] == "ak_albatross_ver01/"
        bags = list(pool.map(bag, names[::39]))
    url, _, count = bags[0]
    manifest = read("manifest.raw", url + "manifest-md5.txt")
    tags = read("tags.raw", url + "tagmanifest-md5.txt")
    digest = hashlib.md5(manifest, usedforsecurity=False).hexdigest()
    assert (digest + "  manifest-md5.txt").encode() in tags.splitlines()
    lines = manifest.splitlines()
    assert len(lines) == count and all(
        re.fullmatch(rb"[0-9a-f]{32}  data/.+", line) for line in lines
    )
    size = sum(b[1] for b in bags)
    total = sum(b[2] for b in bags)
    note = f"Payload-Oxum for every 39th sorted versioned directory from index zero, {len(bags)} of {len(names)}. The first bag lists {count} MD5 entries and its manifest matches tag MD5 {digest}. Other digests uncounted. Versions can overlap. Sample mean scaled to all versioned directories gives {size * len(names) / len(bags) / 1e12:.3f} TB as a scenario only. See bags.csv."
    table.append(
        (
            107,
            "live",
            "Chronicling America sampled BagIt payloads",
            total,
            "declared payload files",
            size,
            count,
            "MD5",
            BASE,
            note,
        )
    )
    dump("bags", "url,bytes,files", bags)
    dump("files", "id,url,file,bytes,md5,sha1,restriction_flag", files)
    dump(
        "results",
        "id,status,scope,items,unit,bytes,hash_count,algorithm,url,notes",
        sorted(table, key=lambda r: int(r[0])),
    )
    print(
        "Projected bytes across versioned directories at sample mean",
        round(size * len(names) / len(bags)),
    )


if __name__ == "__main__":
    main()
