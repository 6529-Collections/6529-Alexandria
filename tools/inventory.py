"""Deterministic inventory of the December evidence and Tito's original census files."""

import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "SHA256SUMS"


def inventory():
    names = [p for p in (ROOT / "evidence").rglob("*") if p.is_file()]
    names.extend(ROOT / "tools/census" / n for n in ("LICENSE", "hash_items.py", "test_hash_items.py"))
    entries = []
    for path in sorted(names, key=lambda p: p.relative_to(ROOT).as_posix()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        entries.append(f"{digest}  {path.relative_to(ROOT).as_posix()}\n")
    return "".join(entries).encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    if parser.parse_args().write:
        OUT.write_bytes(inventory())
    if OUT.read_bytes() != inventory():
        raise SystemExit("Evidence inventory differs from SHA256SUMS")
    print("SHA256SUMS:", hashlib.sha256(OUT.read_bytes()).hexdigest())
