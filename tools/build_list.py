"""Build a draft list from Tito Jankowski's sha256-census output."""

import argparse
import re
from pathlib import Path

from verify import list_root, require, sha


def build(label, inputs):
    require(re.fullmatch(r"[ -~]+", label) and label == label.strip(), "use a plain ASCII label")
    rows = {}
    for source in inputs:
        problems = Path(str(source) + ".problems")
        require(problems.stat().st_size == 0, f"review problems in {problems}")
        with source.open(encoding="utf-8") as stream:
            for n, line in enumerate(stream, 1):
                fields = line.rstrip("\n").split("\t")
                require(line.endswith("\n") and len(fields) in (4, 6), f"incomplete row {source}:{n}")
                digest, size, _, reference = fields[:4]
                require(re.fullmatch("[a-f0-9]{64}", digest) and re.fullmatch("[0-9]+", size)
                        and re.fullmatch("[a-f0-9]{40}", reference), f"invalid row {source}:{n}")
                require(rows.setdefault(digest, (size, reference)) == (size, reference),
                        f"inconsistent metadata for {digest}")
    require(rows, "no files")
    header = f"# Archive: Internet Archive\n# Collection: {label}\nsha256\tsha1\n"
    body = "".join(f"{key}\t{rows[key][1]}\n" for key in sorted(rows))
    return (header + body).encode(), list_root(bytes.fromhex(key) for key in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument("output", type=Path)
    parser.add_argument("inputs", nargs="+", type=Path)
    args = parser.parse_args()
    data, root = build(args.label, args.inputs)
    with args.output.open("xb") as stream:
        stream.write(data)
    print("Draft only. No signature, timestamp or coverage claim.")
    print("List-File-SHA-256:", sha(data).hex())
    print("List-Root:", root)


if __name__ == "__main__":
    main()
