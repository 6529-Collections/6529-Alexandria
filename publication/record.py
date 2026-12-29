"""Build unsigned Alexandria registry calls and check the evidence between calls."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

from bitcoin.core import CBlock, b2lx
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation
from opentimestamps.core.op import OpSHA256
from opentimestamps.core.serialize import BytesDeserializationContext
from opentimestamps.core.timestamp import DetachedTimestampFile

MEMES = "0x33fd426905f149f8376e227d0c9d3340aad17af1"
ZERO = "00" * 32
RECORDED = "0x1e3d920cc3e9c01d8ecc147654a478715388948cba405fb04207fc9814eaf86a"
SELECTORS = {"publish": "91843e7e", "seal": "7202353f", "link": "8594da5f"}
SCHEMA = "alexandria/1"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).digest()


def word(n):
    require(type(n) is int and 0 <= n < 2**256, "expected uint256")
    return n.to_bytes(32, "big")


def call(name, fixed, *values):
    head = b"".join(fixed)
    offset = len(head) + 32 * len(values)
    tail = b""
    for data in values:
        head += word(offset + len(tail))
        tail += word(len(data)) + data + bytes(-len(data) % 32)
    return bytes.fromhex(SELECTORS[name]) + head + tail


def tree(rows):
    level = [sha(b"\x00" + encode(row)) for row in rows]
    require(level, "empty inventory")
    while len(level) > 1:
        pairs = zip(level[::2], level[1::2])
        level = [sha(b"\x01" + a + b) for a, b in pairs] + (level[-1:] if len(level) % 2 else [])
    return level[0].hex()


def prepare(config, directory):
    fields = {"title", "artist", "custodian", "snapshot", "scope", "exclusions",
              "package", "instructions", "credit", "correction"}
    require(set(config) == fields | {"registry", "card", "previous", "files", "bytes"},
            "unexpected release fields")
    for k in fields:
        require(isinstance(config[k], str) and config[k].strip(), k)
    for k in ("card", "files", "bytes"):
        require(type(config[k]) is int and 0 <= config[k] < 2**53, k)
    require(re.fullmatch("0x[0-9a-f]{40}", config["registry"]) and
            int(config["registry"], 16), "registry")
    require(re.fullmatch("[0-9a-f]{64}", config["previous"]), "previous")
    require(config["card"] >= 593 and (config["card"] == 593) == (config["previous"] == ZERO),
            "invalid predecessor")
    rows = []
    for p in sorted(directory.rglob("*"), key=lambda x: x.relative_to(directory).as_posix()):
        require(not p.is_symlink(), "symlink in package")
        if p.is_dir():
            continue
        name = p.relative_to(directory).as_posix()
        require(p.is_file() and re.fullmatch(r"[A-Za-z0-9._/-]+", name), "unexpected package path")
        with p.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        rows.append([name, p.stat().st_size, digest])
    inventory = encode(rows)
    manifest = encode(dict(config, schema=SCHEMA, chain=1, collection=MEMES,
                           inventorySHA256=sha(inventory).hex(), treeSHA256=tree(rows),
                           members=len(rows)))
    require(len(manifest) <= 4096, "oversized manifest")
    return manifest, inventory


def bitcoin(data, proof, checkpoint, raw):
    body = CBlock.deserialize(raw)
    header = body.get_header()
    require(body.calc_merkle_root() == header.hashMerkleRoot, "wrong Bitcoin transaction tree")
    transactions = {tx.GetTxid() for tx in body.vtx}
    block = b2lx(header.GetHash())
    require(block == checkpoint["hash"], "Bitcoin checkpoint mismatch")
    ots = DetachedTimestampFile.deserialize(BytesDeserializationContext(proof))
    require(isinstance(ots.file_hash_op, OpSHA256) and ots.file_digest == sha(data),
            "wrong timestamp subject")
    stack = [(ots.timestamp, None)]
    while stack:
        node, txid = stack.pop()
        for att in node.attestations:
            if (txid and isinstance(att, BitcoinBlockHeaderAttestation)
                    and att.height == checkpoint["height"] and node.msg == header.hashMerkleRoot):
                att.verify_against_blockheader(node.msg, header)
                return dict(height=att.height, block=block, txid=txid, proofSHA256=sha(proof).hex())
        for op, child in node.ops.items():
            if txid is None and isinstance(op, OpSHA256) and OpSHA256() in child.ops:
                parent = child.ops[OpSHA256()]
                if parent.msg in transactions:
                    stack.append((parent, b2lx(parent.msg)))
            stack.append((child, txid))
    raise ValueError("no completed Bitcoin transaction path to trusted header")


def rpc_reader(url):
    def read(method, *params):
        payload = encode(dict(jsonrpc="2.0", id=1, method=method, params=params))
        with urlopen(Request(url, payload, {"Content-Type": "application/json"}), timeout=30) as r:
            return json.load(r)["result"]
    return read


def finalized(read, registry, tx, calldata):
    require(re.fullmatch("0x[0-9a-f]{64}", tx), "transaction hash")
    require(read("eth_chainId") == "0x1", "wrong Ethereum network")
    r = read("eth_getTransactionReceipt", tx)
    require(r and r["status"] == "0x1" and r["transactionHash"] == tx, "unsuccessful transaction")
    final = read("eth_getBlockByNumber", "finalized", False)
    height = int(r["blockNumber"], 16)
    require(height <= int(final["number"], 16), "Ethereum transaction still pending finality")
    block = read("eth_getBlockByNumber", r["blockNumber"], False)
    require(block["hash"] == r["blockHash"] and block["number"] == r["blockNumber"]
            and tx in block["transactions"], "Ethereum block mismatch")
    topics = [RECORDED, "0x" + sha(calldata).hex()]
    logs = [log for log in r["logs"] if log["address"].lower() == registry
            and log["topics"] == topics and not log.get("removed", False)
            and log["transactionHash"] == tx and log["blockHash"] == block["hash"]]
    require(len(logs) == 1, "missing or ambiguous registry event")
    return dict(chain=1, registry=registry, tx=tx, height=height, block=block["hash"],
                log=int(logs[0]["logIndex"], 16), callSHA256=sha(calldata).hex())


def checked_metadata(data, fragment):
    def unique(items):
        require(len(items) == len(dict(items)), "duplicate metadata key")
        return dict(items)

    metadata = json.loads(data, object_pairs_hook=unique)
    require(encode({"alexandria": metadata.get("alexandria")}) == fragment,
            "minted metadata differs from the release")


def stages(config, directory, anchors, confirmed, next_card=None, minted=None):
    manifest, inventory = prepare(config, directory)
    yield "inventory.json", inventory
    yield "manifest.json", manifest
    root = sha(manifest)
    first = anchors("manifest", manifest)
    publish = call("publish", [word(config["card"]), bytes.fromhex(config["previous"])],
                   manifest, encode(first))
    yield "publish.bin", publish
    eth = confirmed("publish", publish)
    statement = dict(schema=SCHEMA, subject="ethereum-publication", root=root.hex(), ethereum=eth)
    yield "return.json", encode(statement)
    second = anchors("return", encode(statement))
    require(second["height"] > first["height"], "expected a later Bitcoin block")
    evidence = encode(dict(statement, bitcoin=second))
    seal = call("seal", [root], evidence)
    yield "seal.bin", seal
    completed = confirmed("seal", seal)
    pointer = dict(schema=SCHEMA, collection=MEMES, fundedBy=config["card"], root=root.hex(),
                   published=eth, sealed=completed, bitcoin=[first, second])
    fragment = encode({"alexandria": pointer})
    require(len(fragment) <= 2048, "oversized card pointer")
    yield "card.json", fragment
    if next_card is not None:
        require(config["card"] < next_card < 2**53, "wrong next card")
        checked_metadata(minted(), fragment)
        link = call("link", [word(next_card), root], fragment)
        yield "link.bin", link
        yield "linked.json", encode(confirmed("link", link))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rpc", help="trusted Ethereum endpoint for read-only finalized checks")
    parser.add_argument("--next-card", type=int, help="actual successor ID after mint")
    args = parser.parse_args()
    base = args.folder
    config = json.loads((base / "release.json").read_bytes())

    def need(name):
        p = base / name
        if not p.is_file():
            raise SystemExit(f"Waiting for {name}")
        return p.read_bytes()

    def anchors(name, data):
        return bitcoin(data, need(name + ".json.ots"),
                       json.loads(need(name + ".bitcoin.json")), need(name + ".block"))

    def confirmed(name, data):
        tx = need(name + ".tx").decode().strip()
        if not args.rpc:
            raise SystemExit("Supply --rpc to verify Ethereum finality")
        return finalized(rpc_reader(args.rpc), config["registry"], tx, data)

    for name, data in stages(config, base / "payload", anchors, confirmed, args.next_card,
                             lambda: need("minted.json")):
        path = base / name
        if path.exists():
            require(path.read_bytes() == data, f"changed output {name}")
        else:
            with path.open("xb") as out:
                out.write(data)
        print(name, len(data), sha(data).hex())


if __name__ == "__main__":
    main()
