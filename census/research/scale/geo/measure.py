import base64
import concurrent.futures as cf
import csv
import hashlib
import io
import json
import re
import xml.etree.ElementTree as et
from decimal import Decimal
from pathlib import Path

import requests

rows = []
hashes = []


def add(i, scope, n, unit, size, access, h, url, note):
    rows.append(
        [
            i,
            scope,
            n,
            unit,
            size if size else "",
            format(Decimal(size) / 10**12, "f") if size else "",
            access,
            h,
            url,
            note,
        ]
    )


def save():
    for name, data, fields in [
        ("geo.csv", rows, "id scope records unit bytes tb access hashes url notes"),
        ("published.csv", hashes, "id key algorithm digest"),
    ]:
        with open(name, "w", encoding="utf8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(fields.split())
            w.writerows(sorted(data))


def get(name, url):
    p = Path("cache") / name
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        r = requests.get(url, timeout=40)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p.read_bytes()


def obj(name, url):
    return json.loads(get(name, url))


def length(name, url):
    p = Path("cache") / name
    if not p.exists():
        r = requests.head(url, timeout=25)
        if r.status_code != 200:
            raise ValueError(url)
        p.write_text(str(int(r.headers["Content-Length"])))
    return int(p.read_text())


def land():
    name = "LC09_L2SR_081122_20261227_20261228_02_T2_SR"
    url = (
        "https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l2-sr/items/"
        + name
    )
    data = obj("landsat", url)["assets"]
    for i in [93, 346, 426, 433]:
        n = 0
        for a in data.values():
            if "file:checksum" in a:
                d = a["file:checksum"]
                assert re.fullmatch("1340[0-9a-fA-F]{128}", d)
                hashes.append([i, a["href"], "SHA-512", d[4:]])
                n += 1
        add(
            i,
            "USGS Landsat 9 C2 surface reflectance, path 081 row 122, 27 Dec 2026",
            n,
            "checksum-bearing assets",
            None,
            "LandsatLook STAC, data access separate",
            "SHA-512 multihash per asset. See published.csv",
            url,
            "One scene only. Rows 93, 346, 426 and 433 test the same scene, not distinct coverage. Alternate S3 locations do not establish access.",
        )


def cdse():
    for i, n, key, mark in [
        (425, 2, "f02ccb14-b81f-42d2-9b7a-7ef069fbb134", r"S2A_MSIL2A_"),
        (429, 1, "164c2fa8-f965-435d-86d2-db039fd04b1c", r"S1A_\w\w_GRD[HMF]_"),
        (432, 3, "d85dead8-3eac-46ee-9611-7e98fc8a2da4", r"S3A_(OL|SL)_2_"),
    ]:
        url = (
            "https://api.csv.dataspace.copernicus.eu/odata/v1/Csvs%28"
            + key
            + "%29/$value"
        )
        data = get("s" + str(n), url)
        d = hashlib.sha256(data).hexdigest()
        assert (
            d
            == {
                1: "0ed6cba8d2c3b02a91d2c7c7b088f70e8dd5ce008e5a3641ab7297c5519d1cf3",
                2: "7934647b274757f2c862e8a1cd4175b14d2f6bc03f6ad9533c47b204e1cf8912",
                3: "ff4bcb962f29a74380b89fffe115e4e20f04783a4e88c1eeda53c557466995b9",
            }[n]
        )
        lines = [
            r
            for r in csv.DictReader(io.StringIO(data.decode()), delimiter=";")
            if re.match(mark, r["name"])
        ]
        assert lines and all(
            r["checksumalgorithm"] == "MD5"
            and re.fullmatch("[a-fA-F0-9]{32}", r["checksumvalue"])
            for r in lines
        )
        add(
            i,
            f"Sentinel-{n}A on 1 June 2026, names matching " + mark,
            len(lines),
            "product rows",
            sum(int(r["contentlength"]) for r in lines),
            "Daily public CSV, product S3 paths",
            "MD5 per product in CSV, local catalogue SHA-256 " + d,
            url,
            "Only one platform and day. Products can contain many files. A product MD5 does not identify the individual stored objects.",
        )


def uk():
    for i, t, n in [
        (2702, "BoundaryLine", "bdline_essh_gb.zip"),
        (435, "BGS_Geology_625k", "digmap625_bedrock_arc.zip"),
    ]:
        url = "https://api.os.uk/downloads/v1/products/" + t + "/downloads"
        x = next(a for a in obj(t, url) if a["fileName"] == n)
        add(
            i,
            "Great Britain " + n,
            1,
            "ZIP file",
            x["size"],
            "OS Data Hub API",
            "MD5 " + x["md5"],
            url,
            "One format of one publicly listed product. Other formats excluded.",
        )


def swiss():
    url = "https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.pixelkarte-farbe-pk25.noscale/items/swiss-map-raster25_1984_1056"
    a = obj("sw", url)["assets"]
    size = 0
    for k, v in a.items():
        d = v["checksum:multihash"].lower()
        assert re.fullmatch("1220[0-9a-f]{64}", d)
        size += length(k, v["href"])
        hashes.append([228, v["href"], "SHA-256", d[4:]])
    add(
        228,
        "swisstopo Swiss Map Raster 25, 1984 sheet 1056",
        len(a),
        "TIFF assets",
        size,
        "STAC plus direct links",
        "SHA-256 multihash for each asset. See published.csv",
        url,
        "Sum of HTTP Content-Length for one sheet including variants. No claim about the rest of the series.",
    )


def osm():
    url = "https://download.geofabrik.de/australia-oceania/australia/christmas-island/christmas-island-261228.osm.pbf"
    d = get("osmmd5", url + ".md5").decode().split()[0]
    data = get("osm", url)
    assert d == hashlib.md5(data, usedforsecurity=False).hexdigest()
    add(
        926,
        "Christmas Island 28 December 2026 PBF",
        1,
        "file",
        len(data),
        "Geofabrik direct",
        "Publisher MD5 "
        + d
        + " verified. Local SHA-256 "
        + hashlib.sha256(data).hexdigest(),
        url + ".md5",
        "Regional OSM extract, not the source database. Measured complete PBF at same URL without .md5.",
    )


def era():
    url = "https://storage.googleapis.com/storage/v1/b/gcp-public-data-arco-era5/o?prefix=raw/date-variable-single_level/2020/01/01/"
    d = obj("era", url)
    assert "nextPageToken" not in d
    items = d["items"]
    for a in items:
        for k in ["md5Hash", "crc32c"]:
            hashes.append(
                [
                    417,
                    a["name"] + "#" + a["generation"],
                    k,
                    base64.b64decode(a[k]).hex(),
                ]
            )
    add(
        417,
        "ARCO ERA5 raw single level fields, 1 January 2020",
        len(items),
        "Google Cloud objects",
        sum(int(a["size"]) for a in items),
        "Public storage JSON API",
        "MD5 and CRC32C per object. See published.csv",
        url,
        "Google Cloud mirror. The lengths describe this representation only. Compare versions before attributing to the original producer.",
    )


def aws():
    prefix = "sentinel-s2-l2a-cogs/9/U/WB/2026/12/S2B_9UWB_20261229_0_L2A/"
    url = (
        "https://sentinel-cogs.s3.us-west-2.amazonaws.com/?list-type=2&prefix=" + prefix
    )
    a = et.fromstring(get("aws", url))
    assert a.findtext("{*}IsTruncated") == "false"
    items = a.findall("{*}Contents")
    assert items
    add(
        345,
        "Sentinel-2B COG tile 9UWB 29 December 2026",
        len(items),
        "S3 objects",
        sum(int(x.findtext("{*}Size")) for x in items),
        "Public S3 prefix listing",
        "",
        url,
        "One Earth Search Sentinel-2 tile including metadata. ETags excluded. Different tile, date and packaging from lead 425.",
    )


def run(tasks):
    Path("cache").mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(5) as pool:
        jobs = [(f, pool.submit(f)) for f in tasks]
        for f, j in jobs:
            j.result()
    save()


def wod():
    base = "https://www.ncei.noaa.gov/data/oceans/ncei/wod/"
    url = base + "MD5SUMS"
    files = re.findall(
        r"^([\da-f]{32})\s+(2020/[\w.]+\.nc)$", get("wod", url).decode(), re.MULTILINE
    )
    assert files
    size = sum(length("wod" + k.split("/")[1], base + k) for _, k in files)
    for d, k in files:
        hashes.append([438, base + k, "MD5", d])
    add(
        438,
        "World Ocean Database 2020 directory",
        len(files),
        "NetCDF files",
        size,
        "NCEI HTTP directory",
        "MD5 per file. See published.csv",
        url,
        "Files in 2020/ listed in MD5SUMS. Sum of HTTP Content-Length values only.",
    )


def noaa():
    for i, extra in [(419, ""), (420, "2")]:
        url = (
            "https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis"
            + extra
            + "/surface/"
        )
        text = get("psl" + extra, url).decode()
        files = re.findall(
            r'href="([\w.]+\.nc)".*?indexcolsize">\s*([\d.]+)([KMG]?)</td>', text
        )
        assert len(files) > 100
        size = sum(Decimal(s) * 1024 ** (" KMG".index(u or " ")) for _, s, u in files)
        rows.append(
            [
                i,
                "NCEP Reanalysis " + (extra or "1") + " surface directory",
                len(files),
                "NetCDF files",
                "",
                format(size / 10**12, ".4f"),
                "NOAA PSL public directory",
                "",
                url,
                "Estimate from rounded size labels, assuming binary K/M/G. Excludes other directories.",
            ]
        )


def met():
    url = "https://www.metoffice.gov.uk/hadobs/hadcrut5/data/HadCRUT.5.1.0.0/analysis/diagnostics/HadCRUT.5.1.0.0.analysis.summary_series.global.monthly.nc"
    size = length("met", url)
    add(
        422,
        "HadCRUT 5.1.0.0 global monthly analysis summary",
        1,
        "NetCDF file",
        size,
        "Direct HTTPS",
        "",
        url,
        "HTTP Content-Length for one summary series. Excludes grids and ensemble members.",
    )


def nasa():
    for i, key, v in [(427, "MOD09A1", "061"), (431, "VNP09GA", "002")]:
        url = f"https://cmr.earthdata.nasa.gov/search/granules.umm_json?short_name={key}&version={v}&temporal=2024-06-01T00:00:00Z,2024-06-30T23:59:59Z&page_size=100"
        a = obj(key, url)["items"]
        assert len(a) == 100
        files = [
            x["umm"]["DataGranule"]["ArchiveAndDistributionInformation"] for x in a
        ]
        assert all(len(x) == 1 and x[0]["SizeUnit"] == "MB" for x in files)
        mb = sum(x[0]["Size"] for x in files)
        rows.append(
            [
                i,
                key + " v" + v + " June 2024 temporal query, first page",
                len(a),
                "granules",
                "",
                format(mb * 1024**2 / 1e12, ".7f"),
                "Earthdata CMR metadata",
                "",
                url,
                f"Estimate from {mb:.4f} MB, assuming binary MB. Temporal matches include intersecting periods. No full archive extrapolation.",
            ]
        )


def usgs():
    url = "https://tnmaccess.nationalmap.gov/api/v1/products?datasets=Historical%20Topographic%20Maps&max=100&outputFormat=JSON"
    x = obj("tnm", url)
    items = x["items"]
    assert len(items) == 100 and all(int(v["sizeInBytes"]) > 0 for v in items)
    add(
        2815,
        "Historical Topographic Maps, first results page",
        len(items),
        "products",
        sum(int(v["sizeInBytes"]) for v in items),
        "The National Map API",
        "",
        url,
        f"Query returned {x['total']} total matches. Size covers the first 100 only.",
    )


def mariana():
    url = "https://pubs.usgs.gov/pubs-services/publication/?q=Northern+Mariana+Islands&page_size=200"
    data = get("mariana", url)
    a = json.loads(data)
    assert len(a["records"]) == a["recordCount"]
    add(
        2771,
        "USGS Publications Warehouse Northern Mariana Islands keyword results",
        a["recordCount"],
        "metadata records",
        len(data),
        "USGS JSON API",
        "",
        url,
        "JSON response size only. Search results may include incidental references. Full texts excluded.",
    )


def loc():
    for i, key, suffix in [
        (112, "loc", "&c=1"),
        (223, "loc", "&c=1"),
        (547, "locam", "&fa=location:american+samoa&c=100"),
    ]:
        url = "https://www.loc.gov/maps/?fo=json" + suffix
        x = obj(key, url)
        add(
            i,
            "Library of Congress online maps"
            + (" tagged American Samoa" if i == 547 else ""),
            x["pagination"]["total"],
            "search results",
            None,
            "LoC JSON API",
            "",
            url,
            "Format search only. Division attribution and aerial coverage unresolved. Rows 112 and 223 use the same result.",
        )


def rum():
    url = "https://www.davidrumsey.com/"
    n = int(
        re.search("Browse ([0-9,]+) Maps and Images", get("rum", url).decode())
        .group(1)
        .replace(",", "")
    )
    add(
        225,
        "David Rumsey Map Collection online browser",
        n,
        "maps and images",
        None,
        "Web catalogue",
        "",
        url,
        "Count displayed by collection. Multiple images can describe one map.",
    )


def gmw():
    url = "https://zenodo.org/api/records/6894273"
    x = obj("gmw", url)
    files = x["files"]
    assert "Global Mangrove Watch" in x["metadata"]["title"]
    for v in files:
        assert re.fullmatch("md5:[0-9a-f]{32}", v["checksum"])
        hashes.append([430, v["links"]["self"], "MD5", v["checksum"][4:]])
    add(
        430,
        x["metadata"]["title"],
        len(files),
        "published files",
        sum(v["size"] for v in files),
        "Zenodo record API",
        "MD5 per file. See published.csv",
        url,
        "All files of this derivative release including alternative formats. Excludes JAXA source imagery.",
    )


def aus():
    base = "https://dea-public-data.s3.ap-southeast-2.amazonaws.com/"
    prefix = "baseline/ga_ls8c_ard_3/079/080/2013/08/11/"
    url = base + "?list-type=2&prefix=" + prefix
    a = et.fromstring(get("dea", url))
    assert a.findtext("{*}IsTruncated") == "false"
    files = {
        x.findtext("{*}Key"): int(x.findtext("{*}Size"))
        for x in a.findall("{*}Contents")
    }
    manifest = next(k for k in files if k.endswith(".sha1"))
    pairs = [
        line.split() for line in get("deasha", base + manifest).decode().splitlines()
    ]
    missing = [k for d, k in pairs if prefix + k not in files]
    pairs = [(d, k) for d, k in pairs if prefix + k in files]
    for d, k in pairs:
        assert prefix + k in files and re.fullmatch("[a-f0-9]{40}", d)
        hashes.append([437, base + prefix + k, "SHA-1", d])
    add(
        437,
        "Digital Earth Australia Landsat 8 ARD 079080 on 11 August 2013",
        len(files),
        "S3 objects",
        sum(files.values()),
        "Public S3 listing",
        f"SHA-1 for {len(pairs)} files. See published.csv",
        url,
        "Single scene. Excludes "
        + str(len(missing))
        + " manifest entries missing from this listing. Manifest at "
        + base
        + manifest,
    )


def japan():
    url = "https://maps.gsi.go.jp/xyz/std/0/0/0.png"
    data = get("jp", url)
    assert data.startswith(b"\x89PNG")
    add(
        2745,
        "GSI standard map z0 x0 y0",
        1,
        "PNG tile",
        len(data),
        "Public XYZ tile",
        "",
        url,
        "Single zoom-zero tile. Local SHA-256 "
        + hashlib.sha256(data).hexdigest()
        + ". Publisher checksums unresolved.",
    )


def landera():
    url = "https://cds.climate.copernicus.eu/api/catalogue/v1/collections/reanalysis-era5-land"
    d = obj("cdsh", url)
    assert d["id"] == "reanalysis-era5-land"
    start, end = d["extent"]["temporal"]["interval"][0]
    add(
        418,
        d["title"],
        None,
        "",
        None,
        "CDS catalogue API and request service",
        "",
        url,
        "Catalogue interval "
        + start
        + " to "
        + end
        + ". Data requests and checksums untested.",
    )


if __name__ == "__main__":
    run(
        [
            uk,
            era,
            swiss,
            cdse,
            land,
            osm,
            aws,
            wod,
            noaa,
            met,
            nasa,
            usgs,
            mariana,
            loc,
            rum,
            gmw,
            aus,
            japan,
            landera,
        ]
    )
