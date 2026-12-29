"""Small offline checks for the archived receipts and the journal reconstruction."""

import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bitcoin.core import CBlock
from opentimestamps.core.timestamp import Timestamp

from rebuild import attach, rebuild, reduce_levelled
from verify import HERE, SAMPLES, check_header, check_photo, check_proof


def sha(value):
    return hashlib.sha256(value).digest()


class Recovery(unittest.TestCase):
    def setUp(self):
        self.header = check_header(bytes.fromhex((HERE / "465751.hex").read_text()))

    def test_all_2017_paths(self):
        for name, (proof, _, digest, _) in SAMPLES.items():
            with self.subTest(collection=name):
                self.assertEqual(check_proof(proof.read_bytes(), self.header, digest), 1494420461)

    def test_reject_mixed_collections(self):
        proof = SAMPLES["coronet"][0].read_bytes()
        with self.assertRaisesRegex(ValueError, "wrong calendar entry"):
            check_proof(proof, self.header, SAMPLES["commercials"][2])

    def test_wrong_block(self):
        data = bytearray(self.header.serialize())
        data[-1] ^= 1
        with self.assertRaisesRegex(ValueError, "unexpected Bitcoin block"):
            check_header(bytes(data))

    def test_different_photo(self):
        _, _, old, current = SAMPLES["lost-landscapes"]
        with self.assertRaisesRegex(ValueError, "different bytes"):
            check_photo(b"other", old, current)

    def test_damaged_path(self):
        proof, _, digest, _ = SAMPLES["commercials"]
        data = bytearray(proof.read_bytes())
        data[60] ^= 1
        with self.assertRaisesRegex(ValueError, "calendar root mismatch"):
            check_proof(bytes(data), self.header, digest)

    def test_incomplete_journal(self):
        with TemporaryDirectory() as folder:
            file = Path(folder) / "journal"
            file.write_bytes(b"short")
            with self.assertRaisesRegex(ValueError, "length"):
                rebuild(file, 1)

    def test_odd_width_and_chunk_boundary(self):
        for count in (5, 7, 8, 9, 11, 12, 13, 31, 32, 33):
            leaves = [sha(bytes([i]))[:20] for i in range(count)]
            root, _ = reduce_levelled(leaves.copy())
            chunks = [leaves[i:i + 4] for i in range(0, count, 4)]
            roots = [reduce_levelled(chunk.copy(), levels=2)[0] for chunk in chunks]
            for index, leaf in enumerate(leaves):
                _, low = reduce_levelled(chunks[index // 4].copy(), index % 4, 2)
                combined, high = reduce_levelled(roots.copy(), index // 4)
                self.assertEqual(combined, root)
                self.assertEqual(attach(Timestamp(leaf), low + high).msg, root)

    def test_bitcoin_odd_width(self):
        ids = [sha(bytes([i])) for i in range(7)]
        expected = CBlock.build_merkle_tree_from_txids(ids)[-1]
        for index, txid in enumerate(ids):
            root, path = reduce_levelled(ids.copy(), index, bitcoin=True)
            self.assertEqual(root, expected)
            self.assertEqual(attach(Timestamp(txid), path, bitcoin=True).msg, expected)


if __name__ == "__main__":
    unittest.main()
