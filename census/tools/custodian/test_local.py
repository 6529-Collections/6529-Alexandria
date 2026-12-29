import hashlib
from pathlib import Path
import tempfile
import unittest

from hash_local import collect, fingerprint


class Local(unittest.TestCase):
    def setUp(self):
        files = tempfile.TemporaryDirectory()
        self.addCleanup(files.cleanup)
        self.base = Path(files.name)
        self.root = self.base / "sample"
        self.root.mkdir()
        self.dest = self.base / "out.tsv"

    def test_local(self):
        (self.root / "private-name").write_bytes(b"abc")
        (self.root / "empty").touch()
        (self.root / "nested").mkdir()
        (self.root / "nested" / "copy").write_bytes(b"abc")
        stats = collect(self.root, self.dest, 1)
        other = self.base / "next.tsv"
        collect(self.root, other, 4)
        self.assertEqual(self.dest.read_bytes(), other.read_bytes())
        expected = (hashlib.sha256(b"abc").hexdigest() + "\t3\t2\n"
                    + hashlib.sha256(b"").hexdigest() + "\t0\t1\n").encode()
        self.assertEqual(self.dest.read_bytes(), expected)
        self.assertEqual(stats["inventory_sha256"], hashlib.sha256(expected).hexdigest())
        self.assertEqual([stats[x] for x in ["files", "bytes", "distinct"]], [3, 6, 2])
        self.assertRaises(ValueError, collect, self.root, self.dest, 1)

    def test_invalid(self):
        self.assertRaises(ValueError, collect, self.root, self.dest, 1)
        self.assertFalse(self.dest.exists())
        self.assertRaises(ValueError, collect, self.root, self.dest, 0)
        self.assertRaises(ValueError, collect, self.root, self.root / "out", 1)
        p = self.root / "x"
        p.touch()
        before = p.stat()
        p.write_bytes(b"changed")
        self.assertRaises(ValueError, fingerprint, p, before)

    def test_link(self):
        try:
            (self.root / "link").symlink_to(self.base / "missing")
        except OSError:
            self.skipTest("No permission to create symlinks")
        self.assertRaises(ValueError, collect, self.root, self.dest, 1)
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
