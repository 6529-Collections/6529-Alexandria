"""Reconstruct receipts from the initial journal entries and the raw Bitcoin block."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path

from bitcoin.core import b2lx
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation
from opentimestamps.core.op import OpAppend, OpPrepend, OpSHA1, OpSHA256
from opentimestamps.core.serialize import BytesSerializationContext
from opentimestamps.core.timestamp import DetachedTimestampFile, Timestamp

from verify import HEIGHT, ROOT, SAMPLES, TXID, check_block, check_proof, require

JOURNAL_BYTES = 11_091_228_280
JOURNAL_SHA256 = "51308446198a1438d6e4e2ce72d6abca60090825a17931498796d07d5c5ed613"
# The archived journal continued after the first Bitcoin commitment.
INITIAL_ENTRIES = 554_319_993
LAST_ENTRY = bytes.fromhex("053e82cc923004a02a1f28ac1645c5baf98b8da0")
POWER = 18
ROWS = 1 << POWER


def reduce_many(nodes, indices, levels=None, bitcoin=False):
    """Keep the requested paths. Duplicate the last node at every odd level."""
    paths = {index: [] for index in indices}
    depth = 0
    require(nodes, "empty tree")
    while len(nodes) > 1 or (levels is not None and levels > 0):
        if len(nodes) % 2:
            nodes.append(nodes[-1])
        for original, path in paths.items():
            index = original >> depth
            path.append((index % 2, nodes[index ^ 1]))
        depth += 1
        nodes = [hashlib.sha256(nodes[i] + nodes[i + 1]).digest() for i in range(0, len(nodes), 2)]
        if bitcoin:
            nodes = [hashlib.sha256(n).digest() for n in nodes]
        if levels is not None:
            levels -= 1
    return nodes[0], paths


def reduce_levelled(nodes, index=None, levels=None, bitcoin=False):
    indices = [] if index is None else [index]
    root, paths = reduce_many(nodes, indices, levels, bitcoin)
    return root, paths.get(index, [])


def film_digests():
    lists = Path(__file__).resolve().parents[2] / "evidence/lists"
    return {
        p.stem: {bytes.fromhex(row.split("\t")[1]) for row in p.read_text().splitlines()[3:]}
        for p in sorted(lists.glob("*.tsv"))
    }


FILMS = film_digests()
WANTED = set.union(*FILMS.values())
POSITIONS = {"lost-landscapes": 56_630_749, "commercials": 23_382, "coronet": 10_740}


def subtree(job):
    journal, offset = job
    with journal.open("rb") as stream:
        stream.seek(offset)
        chunk = stream.read(min(20 * ROWS, INITIAL_ENTRIES * 20 - offset))
    require(len(chunk) % 20 == 0, "partial journal entry")
    nodes = [chunk[i:i + 20] for i in range(0, len(chunk), 20)]
    if offset + len(chunk) == 20 * INITIAL_ENTRIES:
        require(nodes[-1] == LAST_ENTRY, "initial calendar boundary differs")
    selected = {i: value for i, value in enumerate(nodes) if value in WANTED}
    root, paths = reduce_many(nodes, selected, POWER)
    return root, [(value, offset // 20 + i, paths[i]) for i, value in selected.items()]


def rebuild(journal, workers):
    require(journal.stat().st_size == JOURNAL_BYTES, "unexpected journal length")
    with journal.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    require(actual == JOURNAL_SHA256, "wrong archived journal")
    jobs = [(journal, n) for n in range(0, INITIAL_ENTRIES * 20, 20 * ROWS)]
    roots = []
    found = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for root, paths in pool.map(subtree, jobs):
            roots.append(root)
            for digest, position, lower in paths:
                found.setdefault(digest, (position, lower))
    root, upper = reduce_many(roots, {index // ROWS for index, _ in found.values()})
    require(root == ROOT, f"journal produced a different root: {root.hex()}")
    for index, path in found.values():
        path.extend(upper[index // ROWS])
    overlap = set(found)
    for name, values in FILMS.items():
        print(name, "matching SHA-1 entries:", len(overlap & values), "of", len(values))
    print("Distinct SHA-1 matches:", len(overlap), "of", len(WANTED))
    return found


def attach(node, path, bitcoin=False):
    for side, sibling in path:
        node = node.ops.add(OpPrepend(sibling) if side else OpAppend(sibling))
        node = node.ops.add(OpSHA256())
        if bitcoin:
            node = node.ops.add(OpSHA256())
    return node


def transaction_path(block):
    ids = [t.GetTxid() for t in block.vtx]
    position = next(i for i, txid in enumerate(ids) if b2lx(txid) == TXID)
    before, after = block.vtx[position].serialize().split(ROOT)
    root, bitcoin_path = reduce_levelled(ids, position, bitcoin=True)
    require(root == block.hashMerkleRoot, "Bitcoin path differs")
    return before, after, bitcoin_path


def encode(path, transaction, digest):
    start = Timestamp(digest)
    node = attach(start, path)
    require(node.msg == ROOT, "journal path differs")
    before, after, bitcoin_path = transaction
    node = node.ops.add(OpPrepend(before)).ops.add(OpAppend(after))
    node = node.ops.add(OpSHA256()).ops.add(OpSHA256())
    require(b2lx(node.msg) == TXID, "transaction mismatch")
    node = attach(node, bitcoin_path, bitcoin=True)
    node.attestations.add(BitcoinBlockHeaderAttestation(HEIGHT))
    out = BytesSerializationContext()
    DetachedTimestampFile(OpSHA1(), start).serialize(out)
    return out.getbytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("block", type=Path)
    parser.add_argument("--export", type=Path, help="write a new tar.gz of verified proofs")
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 17))
    args = parser.parse_args()
    block = check_block(args.block.read_bytes())
    transaction = transaction_path(block)
    paths = rebuild(args.journal, args.workers)
    header = block.get_header()
    receipts = {}
    for digest, (_, path) in paths.items():
        raw = encode(path, transaction, digest)
        check_proof(raw, header, digest)
        receipts[digest] = raw
    for name, expected in POSITIONS.items():
        proof, _, digest, _ = SAMPLES[name]
        require(paths[digest][0] == expected, f"{name}: incorrect journal position")
        rebuilt = receipts[digest]
        require(rebuilt == proof.read_bytes(), f"{name}: receipt differs from the calendar export")
        print(name, "matches the calendar export byte for byte:", len(rebuilt), "bytes")
    print("Rebuilt calendar root:", ROOT.hex())
    if args.export:
        from bundle import write_bundle
        write_bundle(args.export, receipts)


if __name__ == "__main__":
    main()
