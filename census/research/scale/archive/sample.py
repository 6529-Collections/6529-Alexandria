"""Look for checksums on one item from each measured IA search."""

import json
import re
from pathlib import Path
from urllib.parse import quote

from survey import COLLECTIONS, SUBJECTS, get


def sample(i):
    d = json.loads(Path(f"{i}.json").read_bytes())
    items = sorted(
        d["items"], key=lambda k: (abs(d["items"][k].get("files_count", 0) - 12), k)
    )
    for key in items[:3]:
        data, url = get(
            "https://archive.org/metadata/" + quote(key, safe="") + "/files"
        )
        originals = [
            r
            for r in data["result"]
            if r.get("source") == "original"
            and not r.get("private")
            and re.fullmatch("[a-f0-9]{40}", r.get("sha1", ""))
            and re.fullmatch("[a-f0-9]{32}", r.get("md5", ""))
            and not r.get("name", "").endswith(
                ("_meta.xml", "_meta.sqlite", "_files.xml", ".torrent", "_reviews.xml")
            )
        ]
        if not originals:
            continue
        chosen = max(originals, key=lambda r: int(r.get("size") or 0))
        return {
            "id": i,
            "url": url,
            "file_bytes": int(chosen.get("size") or 0),
            "format": chosen.get("format", ""),
            "sha1": chosen["sha1"],
            "md5": chosen["md5"],
        }
    return None


def run():
    folder = Path("examples")
    folder.mkdir(exist_ok=True)
    for i in sorted({**COLLECTIONS, **SUBJECTS}):
        p = Path(f"{i}.json")
        if not p.stem.isnumeric() or (folder / p.name).exists():
            continue
        checked = sample(i)
        if not checked:
            raise ValueError(f"No eligible checksum for {i}")
        (folder / p.name).write_text(json.dumps(checked))


if __name__ == "__main__":
    run()
