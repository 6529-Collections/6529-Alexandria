"""Repeat Tito's workflow on a synthetic item without access to an archive."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from build_list import build
from verify import DATA, fingerprints, require, sha

TOOLS = Path(__file__).resolve().parent


def main():
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        item = work / "sample"
        item.mkdir()
        (item / "sample_meta.xml").write_text("<metadata><mediatype>movies</mediatype></metadata>")
        xml = []
        for name, data in [("a", b"abc"), ("b", b""), ("copy", b"abc")]:
            (item / name).write_bytes(data)
            ref = hashlib.sha1(data, usedforsecurity=False).hexdigest()
            xml.append(f'<file name="{name}"><size>{len(data)}</size><sha1>{ref}</sha1></file>')
        (item / "sample_files.xml").write_text("<files>" + "".join(xml) + "</files>")
        census = work / "results.tsv"
        command = [sys.executable, TOOLS / "census/hash_items.py", census, item, "--check", "--no-names"]
        subprocess.run(command, check=True)
        before = census.read_bytes()
        subprocess.run(command, check=True)
        require(census.read_bytes() == before and len(before.splitlines()) == 3, "resume changed rows")
        data, root = build("Example", [census])
        require(fingerprints(data) == sorted([sha(b"abc"), sha(b"")]), "wrong sample")
        print("Three sample files, two distinct fingerprints.")
        print(data.decode(), "Root:", root)

        # Reconstruct the serialization from the published pairs, without claiming a new file read.
        ledger = json.loads((DATA / "index.json").read_text())
        for name, entry in ledger["lists"].items():
            if entry["profile"] != "prelinger":
                continue
            original = (DATA / "lists" / f"{name}.tsv").read_bytes()
            lines = original.decode().splitlines()
            label = lines[1].removeprefix("# Collection: ")
            pairs = [line.split("\t") for line in reversed(lines[3:])]
            replay = work / f"{name}.tsv"
            replay.write_text("".join(f"{a}\t0\tunknown\t{b}\n" for a, b in pairs))
            Path(str(replay) + ".problems").touch()
            rebuilt, _ = build(label, [replay])
            require(rebuilt == original, f"{name}: different serialization")
            print(f"{name}: reproduced all {len(original)} bytes from the published pairs")


if __name__ == "__main__":
    main()
