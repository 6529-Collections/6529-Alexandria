"""Local title and custodian comparisons against the Internet Archive collection catalogue."""

import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote


def fold(s):
    chars = unicodedata.normalize("NFKD", s.casefold())
    return " ".join(
        "".join(
            c if c.isalnum() else " " for c in chars if not unicodedata.combining(c)
        ).split()
    )


def alias(s):
    names = [s, *re.split(r"\s+(?:[|/\u2013\u2014-]|aka)\s+|:\s+|\s*\([^()]+\)\s*", s)]
    return {fold(n) for n in names if len(fold(n)) >= 6}


# Generic headings and short labels are too ambiguous to compare alone.
STOP = {
    "a",
    "agency",
    "and",
    "archive",
    "archives",
    "assembly",
    "audio",
    "authority",
    "bank",
    "books",
    "broadcasting",
    "bureau",
    "catalog",
    "catalogue",
    "center",
    "central",
    "centre",
    "church",
    "city",
    "collection",
    "collectiones",
    "collections",
    "commission",
    "community",
    "corporation",
    "council",
    "court",
    "culture",
    "data",
    "database",
    "databases",
    "de",
    "del",
    "department",
    "der",
    "des",
    "digital",
    "digitized",
    "documents",
    "du",
    "education",
    "el",
    "elections",
    "electoral",
    "en",
    "et",
    "european",
    "federal",
    "film",
    "films",
    "finance",
    "fonds",
    "force",
    "gallery",
    "general",
    "government",
    "heritage",
    "historical",
    "history",
    "images",
    "indigenous",
    "institute",
    "international",
    "journal",
    "journals",
    "justice",
    "la",
    "le",
    "libraries",
    "library",
    "list",
    "los",
    "manuscripts",
    "maps",
    "media",
    "ministry",
    "museum",
    "national",
    "nature",
    "news",
    "newspapers",
    "of",
    "office",
    "official",
    "online",
    "open",
    "parliament",
    "photographs",
    "photos",
    "portal",
    "posters",
    "press",
    "project",
    "projects",
    "provincial",
    "public",
    "publications",
    "record",
    "records",
    "regional",
    "research",
    "royal",
    "science",
    "service",
    "services",
    "society",
    "state",
    "statistical",
    "statistics",
    "the",
    "tourism",
    "union",
    "university",
    "video",
    "website",
    "websites",
}
AMBIGUOUS = {
    "pandora",
    "discovery",
    "biblioteca digitale",
    "biblioteca digital",
    "diario oficial",
    "archivo historico",
    "bibliotheque numerique",
    "annual reports",
    "government gazette",
}


def useful(s):
    return s not in AMBIGUOUS and len(s) >= 6 and any(t not in STOP for t in s.split())


def many(x):
    return x if isinstance(x, list) else [x] if x else []


def read_catalog():
    entries = {}
    pages = sorted(Path("snap").glob("*.json"))
    manifest = []
    if not pages:
        raise ValueError("Fetch the public catalogue first")
    for p in pages:
        raw = p.read_bytes()
        chunk = json.loads(raw)
        manifest.append([p.name, len(chunk["items"]), hashlib.sha256(raw).hexdigest()])
        for d in chunk["items"]:
            if d["identifier"] in entries:
                raise ValueError("Repeated identifier")
            entries[d["identifier"]] = d
    if chunk.get("cursor") or len(entries) != 100353:
        raise ValueError("Changed or incomplete snapshot")
    Path("observed-pages.json").write_text(json.dumps(manifest, indent=2))
    return entries


def main():
    items = read_catalog()
    print(len(items))
    terms = defaultdict(set)
    data = {}
    for key, d in items.items():
        title = fold(d.get("title", ""))
        sources = {
            fold(str(v))
            for field in ("creator", "contributor")
            for v in many(d.get(field))
        }
        names = sources | {title, fold(key)}
        data[key] = title, sources, names
        for n in names:
            for word in n.split():
                terms[word].add(key)

    def candidates(label):
        if not useful(label):
            return set()
        indexes = sorted([terms[t] for t in label.split()], key=len)
        return {
            k
            for k in set.intersection(*indexes)
            if any(" " + label + " " in " " + s + " " for s in data[k][2])
        }

    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs.csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 2838:
        raise ValueError("Expected 2,838 input rows")
    out = []
    for i, r in enumerate(rows, 1):
        raworg, rawname = r["custodian_candidate"], r["collection_candidate"]
        org, name = fold(raworg), fold(rawname)
        orgs = {s for s in alias(raworg) if useful(s) and (s == org or len(s) >= 14)}
        names = {s for s in alias(rawname) if useful(s) and (s == name or len(s) >= 12)}
        orgs.discard("internet archive")
        orgs.discard("internet archive archive org")
        matchorg = set().union(*(candidates(s) for s in orgs))
        matchname = set().union(*(candidates(s) for s in names))
        path = re.fullmatch(
            r"https?://archive.org/details/([A-Za-z0-9_.-]+)/?", r["unverified_url"]
        )
        direct = {path[1]} if path and path[1] in data else set()
        scores = {}
        for k in matchorg | matchname | direct:
            t, sources, fields = data[k]
            nameexact = name == t and useful(name)
            orgexact = org in fields and org in orgs
            full = any(
                " " + name + " " in " " + s + " " for s in (t, fold(k))
            ) and useful(name)
            same = any(name == s or (" " + name + " ") in (" " + s + " ") for s in orgs)
            if k in direct:
                level, status = 9, "id_candidate"
            elif nameexact and not same:
                level, status = 8, "name_candidate"
            elif full and k in matchorg and not same:
                level, status = 7, "both_candidate"
            elif full and not same and (len(name) >= 12 or name == fold(k)):
                level, status = 6, "phrase_candidate"
            elif orgexact:
                level, status = 5, "custodian_candidate"
            elif (
                k in matchorg
                and org in orgs
                and any(" " + org + " " in " " + s + " " for s in fields)
            ):
                level, status = 4, "custodian_phrase"
            elif k in matchname and names & {t, fold(k)}:
                level, status = 3, "alias_candidate"
            else:
                continue
            scores[k] = (level, status)
        if scores:
            winner = min(
                scores,
                key=lambda k: (-scores[k][0], data[k][0] != org, len(data[k][0]), k),
            )
            status = scores[winner][1]
            doc = items[winner]
            title = " ".join(doc.get("title", "").split())
            desc = " ".join(
                str(x)
                for field in ("creator", "contributor")
                for x in many(doc.get(field))
            )
            note = (
                "Collection catalogue only. "
                + ("Related name only. " if status.startswith("custodian") else "")
                + "Exact file overlap unknown."
            )
            example = "https://archive.org/details/" + quote(winner, safe="")
        else:
            title = desc = example = ""
            status = "no_candidate"
            note = "No qualifying catalogue match. Exact file overlap unknown."
        query = json.dumps([raworg, rawname], ensure_ascii=False)
        out.append(
            {
                "id": i,
                "query": query,
                "status": status,
                "hits": len(scores),
                "example": example,
                "note": note,
                "ia_title": title,
                "ia_creator": desc[:240],
                "ids": " ".join(sorted(scores, key=lambda k: (-scores[k][0], k))[:20]),
            }
        )
    print(Counter(x["status"] for x in out))
    with open("ia.csv", "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
