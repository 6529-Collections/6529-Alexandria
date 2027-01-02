import concurrent.futures as cf
import csv
import io
import re
import zipfile
from pathlib import Path

import requests

brazil = "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2010/Resultados_Gerais_da_Amostra/Microdados/"
us = "https://www2.census.gov/library/publications/decennial/1930/"
acs = "https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/"


def packages():
    result = {}
    result[723] = [
        brazil + n + ".zip"
        for n in [
            "AC",
            "AL",
            "AM",
            "AP",
            "BA",
            "CE",
            "DF",
            "ES",
            "GO",
            "MA",
            "MG",
            "MS",
            "MT",
            "PA",
            "PB",
            "PE",
            "PI",
            "PR",
            "RJ",
            "RN",
            "RO",
            "RR",
            "RS",
            "SC",
            "SE",
            "SP1",
            "SP2_RM",
            "TO",
        ]
    ]
    result[413] = [
        us + f"manufactures-volume-{n}/03450419v{n}.zip" for n in [1, 2, 3]
    ] + [us + "mines/03450424.zip"]
    result[412] = [
        us + "population-volume-" + v
        for v in [
            "1/03815512v1.zip",
            "2/16440598v2.zip",
            "3/10612963v3p1.zip",
            "3/10612982v3p2.zip",
        ]
    ]
    result[2812] = [acs + f"{n}YRData/{n}YRData.zip" for n in [1, 5]]
    return result


def tail(url):
    length = 262144 if "YRData" in url else 65536
    with requests.get(
        url,
        stream=True,
        timeout=25,
        headers={"Range": f"bytes=-{length}", "Accept-Encoding": "identity"},
    ) as r:
        assert r.status_code == 206
        start, end, total = map(
            int,
            re.fullmatch(
                "bytes ([0-9]+)-([0-9]+)/([0-9]+)", r.headers["Content-Range"]
            ).groups(),
        )
        assert end + 1 == total and end - start + 1 <= length
        data = r.raw.read(length)
        assert len(data) == total - start
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        files = [
            (f.filename, f.file_size, f"{f.CRC:08x}")
            for f in z.infolist()
            if not f.is_dir()
        ]
        assert len(files) == len({f[0] for f in files}) > 0
    return total, files


def size(url):
    with requests.get(
        url,
        headers={"Range": "bytes=0-1023", "Accept-Encoding": "identity"},
        timeout=(20, 25),
        stream=True,
    ) as r:
        r.raise_for_status()
        if r.headers.get("Content-Encoding", "identity") != "identity":
            raise ValueError("encoding")
        if r.status_code == 206:
            n = int(
                re.fullmatch("bytes 0-[0-9]+/([0-9]+)", r.headers["Content-Range"])[1]
            )
        elif r.status_code == 200:
            n = int(r.headers.get("Content-Length", 0))
        else:
            raise ValueError("status")
        s = r.raw.read(1024)
        if b"%PDF-" in s:
            kind = "PDF"
        elif s.startswith(b"PK\x03\x04"):
            kind = "ZIP"
        else:
            raise ValueError("filetype")
        assert n > 1024
        return (
            n,
            kind,
            {
                k: v
                for k, v in r.headers.items()
                if "digest" in k.lower()
                or "md5" in k.lower()
                or "hash" in k.lower()
                or "checksum" in k.lower()
            },
        )


reports = {
    711: (
        "Bolivia Chamber of Deputies, El Redactor March 2024",
        "https://diputados.gob.bo/wp-content/uploads/2025/02/5-REDACTOR-MARZO-2024.pdf",
    ),
    2078: (
        "Qatar Investment Authority DCH white paper 2025",
        "https://www.qia.qa/Resources/QIA_DCH_White%20Paper_2025.pdf",
    ),
    2137: (
        "Solomon Islands Attorney General, guide to digital legislation reprints",
        "https://attorneygenerals.gov.sb/wp-content/uploads/dlm_uploads/2026/10/Guide-to-the-Solomon-Islands-Digital-Legislation-Reprints.pdf",
    ),
    2802: (
        "Turkmenistan state news agency, Türkmenistan publication",
        "https://tdh.gov.tm/storage/app/uploads/public/609/28e/8b5/60928e8b5d341840169173.pdf",
    ),
    321: (
        "UNdata Energy Statistics Database notes",
        "https://data.un.org/_Docs/Energy_Statistics_Database_notes_UNdata.pdf",
    ),
    485: (
        "Antigua and Barbuda government 2020 budget summary",
        "https://ab.gov.ag/pdf/budget/2020/2020_budget_summary.pdf",
    ),
    520: (
        "Angola 2024 census summary report",
        "https://censo2024.ine.gov.ao/Relatorio_Sintese_Censo2024.pdf",
    ),
    663: (
        "Burundi statistical yearbook, 2023 edition",
        "https://www.insbu.bi/documents/Annuaires/Annuaire_Statistique_Burundi_Edition_2023.pdf",
    ),
    986: (
        "Central Bank of the Dominican Republic, Memoria 2025",
        "https://cdn.bancentral.gov.do/documents/transparencia/plan-estrategico/documents/Memoria-2025.pdf?v=1791072000178",
    ),
    1073: (
        "Falkland Islands National Archives collections guide 2.0",
        "https://nationalarchives.gov.fk/wp-content/uploads/2026/11/Collections-Guide_2.0.pdf",
    ),
    1217: (
        "Equatorial Guinea statistical yearbook 2026",
        "https://inege.org/wp-content/uploads/2026/08/AEGE-2026-Final.pdf",
    ),
    2344: (
        "Togo statistical yearbook, INSEED download 1700",
        "https://inseed.tg/download/1700",
    ),
    2369: (
        "Tokelau consumer price index release, first quarter 2024",
        "https://www.tokelau.org.nz/site/tokelau/2024q1-cpi-tokelau-info-release_Tok.pdf",
    ),
    2375: (
        "Timor-Leste in Numbers 2024",
        "https://inetl-ip.gov.tl/wp-content/uploads/2026/04/Timor-Leste-In-Number-2024.pdf",
    ),
    2386: (
        "Tunisia census presentation, RGPH",
        "https://www.ins.tn/sites/default/files-ftp3/files/2024-05/Pr%C3%A9sentation%20RGPH_3_Mouna%20Zgoulli.pdf",
    ),
    2458: (
        "Uganda census 2024 preliminary report",
        "https://www.ubos.org/wp-content/uploads/publications/National-Population-and-Housing-Census-2024-Preliminary-Report.pdf",
    ),
    2826: (
        "Mayotte agricultural statistics, Mémento 2025",
        "https://daaf.mayotte.agriculture.gouv.fr/IMG/pdf/memento_2025.pdf",
    ),
}

titles = {
    723: ("Brazil 2010 sample census microdata, 28 state and regional ZIPs", brazil),
    413: ("US 1930 census, three manufactures volumes and mines ZIP", us),
    412: ("US 1930 census, population volumes 1 to 3 in four ZIPs", us),
    2812: (
        "American Community Survey 2023 one-year and five-year summary file ZIPs",
        acs,
    ),
}


def write(name, header, rows):
    with Path(name + ".csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split(","))
        w.writerows(sorted(rows))


def tables(measurements, documents):
    results = []
    files = []
    for i, urls in packages().items():
        t, base = titles[i]
        total = 0
        count = 0
        for u in urls:
            length, members = measurements[u]
            total += length
            count += len(members)
            files.extend((i, u, length, name, n, crc) for name, n, crc in members)
        results.append(
            (
                i,
                "live",
                t,
                len(urls),
                "ZIP packages",
                total,
                count,
                "CRC32",
                base,
                "Bytes cover ZIP packages once each. CRC count covers non-directory members in the central directories. Only trailing ranges read. Overlap possible between releases.",
            )
        )
    for i, (title, url) in reports.items():
        n, kind, _ = documents[i]
        assert kind == "PDF"
        results.append(
            (
                i,
                "live",
                title,
                1,
                "PDF",
                n,
                "",
                "",
                url,
                "One publication only. Checked PDF signature and response length or Content-Range. No collection-wide estimate.",
            )
        )
    write(
        "results",
        "id,status,scope,items,unit,bytes,hash_count,algorithm,url,notes",
        results,
    )
    write("files", "id,url,zip_bytes,member,member_bytes,crc32", files)


if __name__ == "__main__":
    urls = [u for v in packages().values() for u in v]
    with cf.ThreadPoolExecutor(6) as pool:
        z = dict(zip(urls, pool.map(tail, urls)))
        d = dict(zip(reports, pool.map(size, [u for _, u in reports.values()])))
    tables(z, d)
