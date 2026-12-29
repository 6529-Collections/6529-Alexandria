"""Verify three 2017 receipts offline, with optional fresh file and full block checks."""

import argparse
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from bitcoin.core import CBlock, CBlockHeader, CTransaction, b2lx
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation
from opentimestamps.core.op import OpSHA1
from opentimestamps.core.serialize import BytesDeserializationContext
from opentimestamps.core.timestamp import DetachedTimestampFile

HERE = Path(__file__).resolve().parent
HEIGHT = 465751
BLOCK = "000000000000000001cf05ac56d8fa6d72b0c97ad2b78e109655011b9c6700fa"
TXID = "8465d34ede9e3387cfd7aacae880cfc86a5bdc603d8822e3b0e7c1369f8acfa8"
ROOT = bytes.fromhex("06e8bdb05203208edaa96ca5112d1aedd0624465f9b5f7b35ec23d49220abd36")
SHA1 = bytes.fromhex("e48464547a11197e18f864c4364dee29224c07e4")
SHA256 = "009dfb5982228aafe9548545f0ecf43951caf47afc7f98267dcbc36a8d05495c"
PHOTO = ("https://archive.org/download/LostLandscapesOfDetroit2010/"
         "LostLandscapesOfDetroit2010.thumbs/LostLandscapesofDetroit2010_001740.jpg")
PROOF = HERE / "detroit.jpg.ots"
SAMPLES = {
    "lost-landscapes": (PROOF, PHOTO, SHA1, SHA256),
    "coronet": (
        HERE / "dating.jpg.ots",
        "https://archive.org/download/DatingDo1949/DatingDo1949.thumbs/DatingDo1949_000001.jpg",
        bytes.fromhex("f7dc9fe1e6ddf1f55c930031cb9ab86a0256ab36"),
        "ca0f42877a90dc557fa5743c0817ad2a2fe56e3cc0f4439e67e77bccf38ec97f",
    ),
    "commercials": (
        HERE / "lucky-strike.jpg.ots",
        "https://archive.org/download/LuckyStr1948/LuckyStr1948.thumbs/LuckyStr1948_000001.jpg",
        bytes.fromhex("f203a9cb9ebbc45fbd90d48647bd711783e73fcf"),
        "e2490a2bef4842fb239d39fc52090fb59ac7e90277bd893723675849367ec7ac",
    ),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_photo(data, old, current):
    require(hashlib.sha256(data).hexdigest() == current, "different bytes from Tito's list")
    require(hashlib.sha1(data, usedforsecurity=False).digest() == old, "2017 digest mismatch")


def check_header(raw):
    header = CBlockHeader.deserialize(raw)
    require(b2lx(header.GetHash()) == BLOCK, "unexpected Bitcoin block")
    return header


def check_transaction(raw):
    tx = CTransaction.deserialize(raw)
    require(b2lx(tx.GetTxid()) == TXID, "different transaction")
    require(any(bytes(out.scriptPubKey) == b"\x6a\x20" + ROOT for out in tx.vout),
            "transaction does not commit to this calendar")


def check_proof(raw, header, digest=SHA1):
    proof = DetachedTimestampFile.deserialize(BytesDeserializationContext(raw))
    require(isinstance(proof.file_hash_op, OpSHA1) and proof.file_digest == digest,
            "wrong calendar entry")
    node = proof.timestamp
    # The original reader records two operations per tree level, then wraps the root in the transaction.
    for step in range(100):
        require(len(node.ops) == 1 and not node.attestations, "unexpected proof branch")
        if step == 60:
            require(node.msg == ROOT, "calendar root mismatch")
        if step == 62:
            check_transaction(node.msg)
        node = next(iter(node.ops.values()))
    require(not node.ops and node.attestations == {BitcoinBlockHeaderAttestation(HEIGHT)},
            "unexpected terminal attestation")
    return next(iter(node.attestations)).verify_against_blockheader(node.msg, header)


def check_block(raw):
    block = CBlock.deserialize(raw)
    check_header(block.get_header().serialize())
    require(block.calc_merkle_root() == block.hashMerkleRoot, "transaction tree mismatch")
    matches = [t for t in block.vtx if b2lx(t.GetTxid()) == TXID]
    require(len(matches) == 1, "transaction missing or repeated")
    check_transaction(matches[0].serialize())
    return block


def fetch(url, limit):
    with urlopen(url, timeout=45) as response:
        data = response.read(limit + 1)
    require(len(data) <= limit, "unexpected download size")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="retrieve the image, heights and raw block")
    parser.add_argument("--file", type=Path, help="check a local copy of the Detroit thumbnail")
    args = parser.parse_args()
    header = check_header(bytes.fromhex((HERE / "465751.hex").read_text()))
    for name, (proof, url, old, current) in SAMPLES.items():
        timestamp = check_proof(proof.read_bytes(), header, old)
        record = HERE.parents[1] / "evidence/lists" / (name + ".tsv")
        require(f"{current}\t{old.hex()}" in record.read_text().splitlines(), "missing 2026 pair")
        if args.online:
            check_photo(fetch(url, 2_000_000), old, current)
        print(name, "2017 digest and 2026 entry agree. Bitcoin block", HEIGHT,
              datetime.fromtimestamp(timestamp, timezone.utc).isoformat())
    if args.file:
        check_photo(args.file.read_bytes(), SHA1, SHA256)
        print("Local file matches both digests.")
    if args.online:
        for site in ("blockstream.info", "mempool.space"):
            require(fetch(f"https://{site}/api/block-height/{HEIGHT}", 100).decode().strip() == BLOCK,
                    f"{site} returned a different block")
        check_block(fetch(f"https://blockstream.info/api/block/{BLOCK}/raw", 4_000_000))
        print("All images match both digests. Both explorers agree. Raw block and transaction checked.")
    elif not args.file:
        print("Offline proof only. No image bytes read.")


if __name__ == "__main__":
    main()
