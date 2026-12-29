import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.exceptions import InvalidSignature
from opentimestamps.core.notary import VerificationError

from build_list import build
from verify import DATA, LOST, dates, fingerprints, list_root, receipt, sha, signed_item, verify


class Record(unittest.TestCase):
    def setUp(self):
        index = json.loads((DATA / "index.json").read_text())
        self.entry = index["lists"][LOST]
        self.headers = index["bitcoin"]
        self.raw = (DATA / self.entry["receipts"][0]["file"]).read_bytes()
        self.fields = receipt(self.raw)
        self.data = (DATA / "lists/lost-landscapes.tsv").read_bytes()

    def test_both_receipts(self):
        blocks, values = verify(LOST, self.entry, self.headers, self.data)
        self.assertEqual(blocks, {981022, 981025})
        self.assertEqual(len(values), 1104)
        self.assertIn(bytes.fromhex("009dfb5982228aafe9548545f0ecf43951caf47afc7f98267dcbc36a8d05495c"), values)

    def test_line_endings(self):
        with self.assertRaisesRegex(ValueError, "list digest"):
            verify(LOST, self.entry, self.headers, self.data.replace(b"\n", b"\r\n"))

    def test_signature_binds_bytes(self):
        with self.assertRaises(InvalidSignature):
            signed_item(self.fields["Signature"], self.fields["Arweave-Post"], self.data + b"x")

    def test_mixed_proof(self):
        self.fields["List-File-SHA-256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "wrong proof input"):
            dates(self.fields, self.headers)

    def test_unrelated_header(self):
        self.headers["981022"] = self.headers["980110"]
        with self.assertRaises(VerificationError):
            dates(self.fields, self.headers)

    def test_different_item(self):
        with self.assertRaisesRegex(ValueError, "item ID"):
            signed_item(self.fields["Signature"], "x" * 43, self.data)

    def test_receipt_must_be_unique(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            receipt(self.raw + b"\n# Signature: other\n" if not self.raw.endswith(b"\n")
                    else self.raw + b"# Signature: other\n")

    def test_bad_rows(self):
        for row in (b"", b"abc\tdef", b"f" * 64 + b"\t" + b"a" * 41):
            with self.assertRaises(ValueError):
                fingerprints(b"# a\n# b\nsha256\tsha1\n" + row)

    def test_three_leaves(self):
        a, b, c = sorted(map(sha, [b"a", b"b", b"c"]))
        left = sha(b"\x01" + sha(b"\x00" + a) + sha(b"\x00" + b))
        self.assertEqual(list_root([c, b, b, a]), sha(b"\x01" + left + sha(b"\x00" + c)).hex())
        self.assertEqual(list_root([c, b, a], True), sha(sha(a + b) + c).hex())

    def test_census_inputs(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "run"
            problems = Path(str(path) + ".problems")
            row = "a" * 64 + "\t4\tunknown\t" + "b" * 40 + "\n"
            path.write_text(row)
            problems.write_text("read failed")
            with self.assertRaisesRegex(ValueError, "review problems"):
                build("Demo", [path])
            problems.write_text("")
            draft, _ = build("Demo", [path, path])
            self.assertEqual(fingerprints(draft), [bytes.fromhex("a" * 64)])
            for extra in (row.replace("4", "5"), row.rstrip(), "bad\n"):
                path.write_text(row + extra)
                with self.assertRaises(ValueError):
                    build("Demo", [path])


if __name__ == "__main__":
    unittest.main()
