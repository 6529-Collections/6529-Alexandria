"""Check Tito Jankowski's Alexandria lists, receipts and recorded Bitcoin headers."""

import argparse
import base64
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from bitcoin.core import CBlockHeader
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation, VerificationError
from opentimestamps.core.op import OpSHA256
from opentimestamps.core.serialize import BytesDeserializationContext, DeserializationError
from opentimestamps.core.timestamp import DetachedTimestampFile

DATA = Path(__file__).resolve().parents[1] / "evidence"
WALLET = "IDv8aBjXwTcj9g1NQR2-l74GJNAw84_9VGtJGDGrpQ0"
EXPLORERS = ("blockstream.info", "mempool.space")
LOST = "lost-landscapes"
FILMS = {LOST, "commercials", "coronet"}
CATALOGUES = {"hashes-0-7", "hashes-8-f"} | {f"part-{n}" for n in range(1, 6)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).digest()


def identifier(data):
    return base64.urlsafe_b64encode(sha(data)).decode().rstrip("=")


def list_root(values, legacy=False):
    """Tito's two published formats differ in how they mark leaves and nodes."""
    nodes = sorted(set(values))
    require(nodes, "empty list")
    if not legacy:
        nodes = [sha(b"\x00" + value) for value in nodes]
    prefix = b"" if legacy else b"\x01"
    while len(nodes) > 1:
        paired = [sha(prefix + nodes[i] + nodes[i + 1]) for i in range(0, len(nodes) - 1, 2)]
        nodes = paired + (nodes[-1:] if len(nodes) % 2 else [])
    return nodes[0].hex()


def fingerprints(data, legacy=False):
    lines = data.splitlines()
    if legacy:
        require(lines[0] == b"# Alexandria-List: 1.0", "wrong Gutenberg version")
        rows = [line for line in lines if not line.startswith(b"#")]
        require(all(row.count(b"\t") == 9 for row in rows), "wrong Gutenberg columns")
    else:
        require(lines[2:3] == [b"sha256\tsha1"], "wrong film columns")
        rows = lines[3:]
        require(all(re.fullmatch(rb"[0-9a-f]{64}\t[0-9a-f]{40}", row) for row in rows),
                "bad film row")
    values = [row.partition(b"\t")[0] for row in rows]
    require(values and all(re.fullmatch(rb"[0-9a-f]{64}", v) for v in values), "bad SHA-256")
    return [bytes.fromhex(v.decode()) for v in values]


def receipt(raw):
    fields = {}
    for line in raw.decode("ascii").splitlines():
        name, sep, value = line.partition(": ")
        require(sep and name.startswith("# ") and value, "malformed receipt")
        key = name[2:]
        require(key not in fields, f"duplicate field {key}")
        fields[key] = value
    if "Arweave-Proof" in fields:
        require("Arweave-Post" not in fields and "Arweave-Bundle" not in fields, "ambiguous post")
        fields["Arweave-Post"], fields["Arweave-Bundle"] = fields.pop("Arweave-Proof").split()
    return fields


def signed_item(encoded, post, data):
    """Verify the ANS-104 type 1 item with the wallet Tito identifies in his walkthrough."""
    header = base64.b64decode(encoded, validate=True)
    require(len(header) >= 1044 and header[:2] == b"\x01\x00", "expected type 1")
    signature, owner = header[2:514], header[514:1026]
    require(identifier(signature) == post, "item ID mismatch")
    require(identifier(owner) == WALLET, "unexpected wallet")
    pos = 1026
    parts = [b"dataitem", b"1", b"1", owner]
    for _ in range(2):
        require(pos < len(header) and header[pos] in (0, 1), "invalid optional field")
        size = 32 * header[pos]
        parts.append(header[pos + 1:pos + 1 + size])
        pos += 1 + size
    length = int.from_bytes(header[pos + 8:pos + 16], "little")
    require(pos + 16 + length == len(header), "invalid tag length")
    parts.extend([header[pos + 16:], data])

    def h(value):
        return hashlib.sha384(value).digest()

    digest = h(b"list8")
    for value in parts:
        tag = f"blob{len(value)}".encode()
        digest = h(digest + h(h(tag) + h(value)))
    key = rsa.RSAPublicNumbers(65537, int.from_bytes(owner, "big")).public_key()
    scheme = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.AUTO)
    key.verify(signature, digest, scheme, hashes.SHA256())


def dates(fields, headers):
    raw = base64.b64decode(fields["Bitcoin-Proof"], validate=True)
    proof = DetachedTimestampFile.deserialize(BytesDeserializationContext(raw))
    require(isinstance(proof.file_hash_op, OpSHA256), "expected SHA-256 proof")
    require(proof.file_digest.hex() == fields["List-File-SHA-256"], "wrong proof input")
    blocks = set()
    for digest, attestation in proof.timestamp.all_attestations():
        if not isinstance(attestation, BitcoinBlockHeaderAttestation):
            continue
        height = str(attestation.height)
        header = headers[height]
        block = CBlockHeader.deserialize(bytes.fromhex(header["header"]))
        require(block.GetHash()[::-1].hex() == header["hash"], f"header mismatch at {height}")
        attestation.verify_against_blockheader(digest, block)
        blocks.add(int(height))
    require(blocks, "no completed Bitcoin attestation")
    return blocks


def check_headers(headers):
    for height, entry in headers.items():
        for site in EXPLORERS:
            with urlopen(f"https://{site}/api/block-height/{int(height)}", timeout=20) as response:
                require(response.read(100).decode().strip() == entry["hash"], f"{site}: block {height}")
    print(f"Both explorers agree on {len(headers)} block hashes.")


def verify(name, entry, headers, data=None):
    expected = "catalogue" if name in CATALOGUES else "prelinger" if name in FILMS else "gutenberg"
    require(entry["profile"] == expected and entry["scope"].strip(), "invalid collection record")
    require(len(entry["receipts"]) == (2 if name == LOST else 1), "missing or extra receipt")
    values = None
    if data is not None:
        require(sha(data).hex() == entry["list_sha256"], "list digest mismatch")
        legacy = expected == "gutenberg"
        values = fingerprints(data, legacy)
        require(len(values) == entry["rows"] and len(set(values)) == entry["distinct"], "counts differ")
        root = list_root(values, legacy)
    blocks = set()
    for ref in entry["receipts"]:
        raw = (DATA / ref["file"]).read_bytes()
        require(sha(raw).hex() == ref["sha256"], "receipt digest mismatch")
        fields = receipt(raw)
        require(fields["List-File-SHA-256"] == entry["list_sha256"], "different list in receipt")
        post = fields["Arweave-Post"]
        require(entry["list_url"] == "https://ardrive.net/" + post, "wrong item URL")
        blocks.update(dates(fields, headers))
        if data is not None:
            require(root == fields["List-Root"], "list root mismatch")
            signed_item(fields["Signature"], post, data)
    return blocks, values


def fetch(url, limit):
    with urlopen(url, timeout=45) as response:
        data = response.read(limit + 1)
    require(len(data) <= limit, "download exceeds expected size")
    return data


def example():
    url = ("https://archive.org/download/LostLandscapesOfDetroit2010/"
           "LostLandscapesOfDetroit2010.thumbs/LostLandscapesofDetroit2010_001740.jpg")
    return sha(fetch(url, 2_000_000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headers", action="store_true", help="compare heights with two Bitcoin explorers")
    parser.add_argument("--gutenberg", type=Path, help="original Gutenberg list on disk")
    parser.add_argument("--published", action="store_true", help="fetch the four public text lists")
    lookup = parser.add_mutually_exclusive_group()
    lookup.add_argument("--example", action="store_true", help="look up Tito's Detroit example")
    lookup.add_argument("--find", type=Path, help="look up a local file in checked lists")
    args = parser.parse_args()
    index = json.loads((DATA / "index.json").read_text())
    headers = index["bitcoin"]
    require(set(index["lists"]) == FILMS | CATALOGUES | {"gutenberg"}, "incomplete December record")
    if args.headers:
        check_headers(headers)
    require(not (args.gutenberg and args.published), "choose one source for Gutenberg")
    target = example() if args.example else None
    if args.find:
        with args.find.open("rb") as stream:
            target = hashlib.file_digest(stream, "sha256").digest()
    if target:
        print("File SHA-256:", target.hex())
    matches = []
    used = set()
    for name, entry in index["lists"].items():
        data = None
        if name in FILMS:
            data = (DATA / "lists" / f"{name}.tsv").read_bytes()
        elif name == "gutenberg" and args.gutenberg:
            data = args.gutenberg.read_bytes()
        if args.published and name not in CATALOGUES:
            url = entry["list_url"]
            require(re.fullmatch(r"https://ardrive\.net/[A-Za-z0-9_-]{43}", url), "unknown gateway")
            remote = fetch(url, 20_000_000)
            require(data is None or data == remote, f"mirror differs for {name}")
            data = remote
        blocks, values = verify(name, entry, headers, data)
        used.update(map(str, blocks))
        first = min(blocks)
        header = CBlockHeader.deserialize(bytes.fromhex(headers[str(first)]["header"]))
        date = datetime.fromtimestamp(header.nTime, timezone.utc).date()
        detail = "receipt digest and timestamp only"
        if values:
            detail = f"{len(values):,} rows, list digest, root, signature and timestamp"
            if target in values:
                matches.append(name)
        print(f"{name}: {detail} | Bitcoin {first} ({date} UTC)")
    require(used == set(headers), "unused header")
    print("Dates checked against recorded headers. Arweave inclusion and archive coverage unchecked.")
    if args.example:
        require(LOST in matches, "Detroit example differs from the Lost Landscapes entry")
    if target:
        if not matches:
            print("No match in the lists checked. This says nothing about authenticity.")
            return 1
        print("Match:", ", ".join(matches))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except InvalidSignature:
        sys.exit("Arweave signature mismatch")
    except (OSError, KeyError, ValueError, VerificationError, DeserializationError) as error:
        sys.exit(f"Check failed: {error}")
