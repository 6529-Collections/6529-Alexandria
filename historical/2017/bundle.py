"""Check each standard .ots receipt in a Prelinger bundle without extracting it."""

import argparse
import gzip
import hashlib
import io
from pathlib import Path
import tarfile

from verify import HERE, SAMPLES, check_header, check_proof, require

BUNDLE = HERE / "prelinger-2017.tar.gz"
RECEIPTS_SHA256 = "3894611f778b7ad34671162d9193d07b19aedb708f53c274c2882dfc8a11ef54"


def write_bundle(destination, receipts):
    # Keep journal order. Nearby receipts share most of their path.
    with destination.open("xb") as output:
        with gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.USTAR_FORMAT) as tar:
                for digest, raw in receipts.items():
                    info = tarfile.TarInfo(digest.hex() + ".ots")
                    info.size = len(raw)
                    tar.addfile(info, io.BytesIO(raw))


def check_bundle(path):
    header = check_header(bytes.fromhex((HERE / "465751.hex").read_text()))
    checked = set()
    inventory = hashlib.sha256()
    examples = {old: proof.read_bytes() for proof, _, old, _ in SAMPLES.values()}
    with tarfile.open(path, "r|gz") as tar:
        for member in tar:
            require(member.isfile() and member.size == 1746, "unexpected proof size or type")
            digest = bytes.fromhex(member.name.removesuffix(".ots"))
            require(len(digest) == 20 and member.name == digest.hex() + ".ots", "invalid proof name")
            require(digest not in checked, "repeated digest")
            raw = tar.extractfile(member).read()
            check_proof(raw, header, digest)
            if digest in examples:
                require(raw == examples[digest], "receipt differs from calendar export")
            checked.add(digest)
            inventory.update(raw)
    require(len(checked) == 6426 and inventory.hexdigest() == RECEIPTS_SHA256,
            "proof inventory differs from the original reconstruction")
    return checked, inventory.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?", default=BUNDLE)
    parser.add_argument("--find", type=Path, help="compare a local file with both records")
    args = parser.parse_args()
    checked, digest = check_bundle(args.archive)
    known = set()
    if args.find:
        current = hashlib.sha256()
        old = hashlib.sha1(usedforsecurity=False)
        with args.find.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                current.update(chunk)
                old.update(chunk)
    matches = []
    for name, (_, _, sample, _) in SAMPLES.items():
        file = HERE.parents[1] / "evidence/lists" / (name + ".tsv")
        rows = file.read_text().splitlines()[3:]
        values = {bytes.fromhex(row.split("\t")[1]) for row in rows}
        if args.find and f"{current.hexdigest()}\t{old.hexdigest()}" in rows:
            matches.append(name)
        known.update(values)
        require(sample in checked, "sample missing")
        print(name, len(values & checked), "of", len(values))
    require(checked <= known, "proof outside the three lists")
    print(len(checked), "verified proofs. SHA-256 of concatenated receipts:", digest)
    if args.find:
        if not matches:
            raise SystemExit("No matching fingerprint pair in the three 2026 lists.")
        print("2026 list match:", ", ".join(matches))
        if old.digest() not in checked:
            raise SystemExit("No 2017 proof for this entry in the bundle.")
        print("Matching 2017 proof:", old.hexdigest() + ".ots")


if __name__ == "__main__":
    main()
