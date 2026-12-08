import pathlib
import tempfile
import unittest

import expand_publications as ep

class TestExpansion(unittest.TestCase):
    def test_scl(self):
        e = b"TEST    C" + b"\x00\x80\x01\x00\x01"
        payload = bytes(range(256))
        raw = b"SINCLAIR\x01" + e + payload
        image = raw + sum(raw).to_bytes(4,"little")
        self.assertEqual(ep.scl(image)[0][0:2], ("TEST.C",payload))
        with self.assertRaises(ValueError):
            ep.scl(image[:-1]+b"\xff")
    def test_trd(self):
        raw = bytearray(8192)
        raw[0x8e7] = 0x10
        raw[:16] = b"TEST    C" + b"\x00\x80\x01\x00\x01\x00\x01"
        raw[4096:4352] = bytes(range(256))
        self.assertEqual(ep.trd(raw)[0][0:2], ("TEST.C",bytes(range(256))))
        raw[16:32] = raw[:16]
        with self.assertRaises(ValueError):
            ep.trd(raw)
    def test_names(self):
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td)
            used = set()
            a = ep.unique(p,"../Test.txt",used)
            b = ep.unique(p,"../test.txt",used)
            self.assertTrue(a.is_relative_to(p))
            self.assertTrue(b.is_relative_to(p))
            self.assertNotEqual(str(a).casefold(),str(b).casefold())
if __name__ == "__main__":
    unittest.main()
