"""Reconstruct three receipts from the original journal and the raw Bitcoin block."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path

from opentimestamps.core.notary import BitcoinBlockHeaderAttestation
from opentimestamps.core.op import OpAppend, OpPrepend, OpSHA1, OpSHA256
from opentimestamps.core.serialize import BytesSerializationContext
from opentimestamps.core.timestamp import DetachedTimestampFile, Timestamp

from verify import HEIGHT, ROOT, SAMPLES, TXID, check_block, check_proof, require
from bitcoin.core import b2lx

JOURNAL_BYTES = 11_091_228_280
JOURNAL_SHA1 = "9c297c7a99bda9e4360e676a2304f1f5670cf229"
POWER = 18
ROWS = 1 << POWER


def reduce_levelled(nodes, index=None, levels=None, bitcoin=False):
    """Keep one authentication path. Duplicate the last node at every odd level."""
    path = []
    require(nodes, "empty tree")
    while len(nodes) > 1 or (levels is not None and levels > 0):
        if len(nodes) % 2:
            nodes.append(nodes[-1])
        if index is not None:
            path.append((index % 2, nodes[index ^ 1]))
            index //= 2
        nodes = [hashlib.sha256(nodes[i] + nodes[i + 1]).digest() for i in range(0, len(nodes), 2)]
        if bitcoin:
            nodes = [hashlib.sha256(n).digest() for n in nodes]
        if levels is not None:
            levels -= 1
    return nodes[0], path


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
        chunk = stream.read(20 * ROWS)
    require(len(chunk) % 20 == 0, "partial journal entry")
    nodes = [chunk[i:i + 20] for i in range(0, len(chunk), 20)]
    matches = WANTED.intersection(nodes)
    paths = {}
    for name, absolute in POSITIONS.items():
        index = absolute - offset // 20
        if 0 <= index < len(nodes):
            require(nodes[index] == SAMPLES[name][2], f"{name}: incorrect journal entry")
            _, paths[name] = reduce_levelled(nodes.copy(), index, POWER)
    root, _ = reduce_levelled(nodes, None, POWER)
    return root, paths, matches


def rebuild(journal, workers):
    require(journal.stat().st_size == JOURNAL_BYTES, "unexpected journal length")
    with journal.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha1").hexdigest()
    require(actual == JOURNAL_SHA1, "wrong archived journal")
    jobs = [(journal, n) for n in range(0, JOURNAL_BYTES, 20 * ROWS)]
    roots = []
    found = {}
    overlap = set()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for root, paths, matches in pool.map(subtree, jobs):
            overlap.update(matches)
            roots.append(root)
            found.update(paths)
    require(found.keys() == SAMPLES.keys(), "missing journal entry")
    for name, index in POSITIONS.items():
        root, upper = reduce_levelled(roots.copy(), index // ROWS)
        require(root == ROOT, f"journal produced a different root: {root.hex()}")
        found[name].extend(upper)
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


def encode(path, block, digest):
    start = Timestamp(digest)
    node = attach(start, path)
    require(node.msg == ROOT, "journal path differs")
    ids = [t.GetTxid() for t in block.vtx]
    position = next(i for i, txid in enumerate(ids) if b2lx(txid) == TXID)
    before, after = block.vtx[position].serialize().split(ROOT)
    node = node.ops.add(OpPrepend(before)).ops.add(OpAppend(after))
    node = node.ops.add(OpSHA256()).ops.add(OpSHA256())
    require(node.msg == ids[position], "transaction mismatch")
    root, bitcoin_path = reduce_levelled(ids, position, bitcoin=True)
    node = attach(node, bitcoin_path, bitcoin=True)
    require(node.msg == root == block.hashMerkleRoot, "Bitcoin path differs")
    node.attestations.add(BitcoinBlockHeaderAttestation(HEIGHT))
    out = BytesSerializationContext()
    DetachedTimestampFile(OpSHA1(), start).serialize(out)
    return out.getbytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("block", type=Path)
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 17))
    args = parser.parse_args()
    block = check_block(args.block.read_bytes())
    for name, path in rebuild(args.journal, args.workers).items():
        proof, _, digest, _ = SAMPLES[name]
        rebuilt = encode(path, block, digest)
        check_proof(rebuilt, block.get_header(), digest)
        require(rebuilt == proof.read_bytes(), f"{name}: receipt differs from the calendar export")
        print(name, "matches the calendar export byte for byte:", len(rebuilt), "bytes")
    print("Rebuilt calendar root:", ROOT.hex())


if __name__ == "__main__":
    main()
