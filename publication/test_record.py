"""Synthetic blocks and receipts for a local rehearsal. Nothing here attests to a live chain."""

import json
import sys
import unittest
from pathlib import Path

from bitcoin.core import CBlock, CTransaction, CTxIn, CTxOut, b2lx
from bitcoin.core.script import CScript, OP_RETURN
from opentimestamps.bitcoin import make_timestamp_from_block
from opentimestamps.core.op import OpSHA256
from opentimestamps.core.serialize import BytesSerializationContext
from opentimestamps.core.timestamp import DetachedTimestampFile

import record as r

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "example.json").read_bytes())
PAYLOAD = HERE.parent / "evidence/lists"


def witness(data, height):
    digest = r.sha(data)
    tx = CTransaction([CTxIn()], [CTxOut(0, CScript([OP_RETURN, digest]))])
    block = CBlock(nTime=height, vtx=[CTransaction(), tx])
    node = make_timestamp_from_block(digest, block, height)
    stream = BytesSerializationContext()
    DetachedTimestampFile(OpSHA256(), node).serialize(stream)
    return stream.getbytes(), dict(hash=b2lx(block.GetHash()), height=height), block.serialize()


def anchor(name, data):
    return r.bitcoin(data, *witness(data, 100 if name == "manifest" else 102))


def fixture(name, data):
    tx = "0x" + r.sha(name.encode() + data).hex()
    block = "0x" + r.sha(tx.encode()).hex()
    number = hex({"publish": 200, "seal": 210, "link": 220}[name])
    log = dict(address=CONFIG["registry"], topics=[r.RECORDED, "0x" + r.sha(data).hex()],
               transactionHash=tx, blockHash=block, logIndex="0x3")
    receipt = dict(status="0x1", transactionHash=tx, blockNumber=number, blockHash=block, logs=[log])
    chain = {"eth_chainId": "0x1", "eth_getTransactionReceipt": receipt,
             "finalized": dict(number="0xff"), number: dict(hash=block, number=number, transactions=[tx])}

    def read(method, *args):
        return chain[args[0] if method == "eth_getBlockByNumber" else method]

    return read, tx, chain


def confirm(name, data):
    read, tx, _ = fixture(name, data)
    return r.finalized(read, CONFIG["registry"], tx, data)


def rehearsal(**changes):
    args = (CONFIG | changes, PAYLOAD, anchor, confirm)
    card = dict(r.stages(*args))["card.json"]
    return dict(r.stages(*args, 800, lambda: card))


class Checks(unittest.TestCase):
    def test_roundtrip(self):
        files = rehearsal()
        self.assertEqual(files, rehearsal())
        rows = json.loads(files["inventory.json"])
        self.assertEqual(sum(row[1] for row in rows), CONFIG["bytes"])
        root = r.sha(files["manifest.json"]).hex()
        pointer = json.loads(files["card.json"])["alexandria"]
        self.assertEqual(pointer["root"], root)
        self.assertEqual(pointer["fundedBy"], 593)
        self.assertEqual(pointer["published"], json.loads(files["return.json"])["ethereum"])
        self.assertEqual([v["height"] for v in pointer["bitcoin"]], [100, 102])
        self.assertNotEqual(files["card.json"], rehearsal(title="Correction")["card.json"])

    def test_minted_metadata(self):
        fragment = rehearsal()["card.json"]
        r.checked_metadata(r.encode(dict(json.loads(fragment), name="Example")), fragment)
        for wrong in [b'{}', b'{"alexandria":1,"alexandria":2}', b'{"alexandria":{}}']:
            self.assertRaises(ValueError, r.checked_metadata, wrong, fragment)

    def test_tree(self):
        a, b, c = [r.sha(b"\x00" + r.encode(x)) for x in [1, 2, 3]]
        self.assertEqual(r.tree([1, 2, 3]), r.sha(b"\x01" + r.sha(b"\x01" + a + b) + c).hex())
        self.assertRaises(ValueError, r.tree, [])

    def test_wrong_bitcoin_inputs(self):
        proof, pin, block = witness(b"manifest", 100)
        self.assertRaises(ValueError, r.bitcoin, b"other", proof, pin, block)
        for change in [dict(height=200), dict(hash=r.ZERO)]:
            self.assertRaises(ValueError, r.bitcoin, b"manifest", proof, pin | change, block)

    def test_finality(self):
        for key in ("pending", "failed", "removed", "fork", "network", "contract", "digest"):
            read, tx, chain = fixture("publish", b"test")
            receipt = chain["eth_getTransactionReceipt"]
            log = receipt["logs"][0]
            if key == "pending":
                chain["finalized"]["number"] = "0x1"
            elif key == "failed":
                receipt["status"] = "0x0"
            elif key == "removed":
                log["removed"] = True
            elif key == "fork":
                chain[receipt["blockNumber"]]["hash"] = r.ZERO
            elif key == "network":
                chain["eth_chainId"] = "0x2"
            elif key == "contract":
                log["address"] = r.MEMES
            else:
                log["topics"][1] = r.ZERO
            with self.subTest(key=key):
                self.assertRaises(ValueError, r.finalized, read, CONFIG["registry"], tx, b"test")

    def test_predecessor_and_bounds(self):
        for change in [dict(previous="ab" * 32), dict(card=600), dict(title="a" * 4097),
                       dict(card=592), dict(files=-1), dict(card=800, previous="ab" * 32)]:
            self.assertRaises(ValueError, rehearsal, **change)


if __name__ == "__main__":
    if sys.argv[1:] == ["--vectors"]:
        folder = HERE / "vectors"
        folder.mkdir(exist_ok=True)
        for name, value in rehearsal().items():
            (folder / name).write_bytes(value)
            print(name, len(value), r.sha(value).hex())
    else:
        unittest.main()
