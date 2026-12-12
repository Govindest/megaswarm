import io
import os
import stat
import struct
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from uploads.unpack import BadArchive, unpack


def tree(d):
    return {p.relative_to(d).as_posix(): (p.read_bytes() if p.is_file() and not p.is_symlink() else None)
            for p in Path(d).rglob("*")}


class Hidden(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = Path(self.tmp.name).resolve()
        self.dest = self.t / "dest"

    def tearDown(self):
        self.tmp.cleanup()

    def zip(self, *items, name="a.bin", comp=zipfile.ZIP_DEFLATED):
        p = self.t / name
        with zipfile.ZipFile(p, "w", comp) as z:
            for n, data, *mode in items:
                i = zipfile.ZipInfo(n)
                i.compress_type = comp
                i.external_attr = (mode[0] if mode else 0o100644) << 16
                z.writestr(i, data)
        return p

    def tar(self, *items, gz=True):
        p = self.t / "b.bin"
        with tarfile.open(p, "w:gz" if gz else "w") as t:
            for n, data, *kw in items:
                i = tarfile.TarInfo(n)
                i.size = len(data)
                for k, v in (kw[0] if kw else {}).items():
                    setattr(i, k, v)
                t.addfile(i, io.BytesIO(data))
        return p

    def bad(self, p, **kw):
        before = tree(self.t)
        self.assertRaises(BadArchive, unpack, p, self.dest, **kw)
        self.assertEqual(before, tree(self.t))

    def test_good(self):
        items = (("a/b.txt", b"1"), ("./c", b"22"))
        for n, make in enumerate((self.zip, self.tar, lambda *i: self.tar(*i, gz=False))):
            d = self.t / f"d{n}"
            self.assertEqual(unpack(make(*items), d), ["a/b.txt", "c"])
            self.assertEqual((d / "c").read_bytes(), b"22")

    def test_existing_dest_kept(self):
        self.dest.mkdir()
        (self.dest / "keep").write_text("k")
        unpack(self.zip(("new", b"1")), self.dest)
        self.assertEqual(tree(self.dest), {"keep": b"k", "new": b"1"})

    def test_traversal(self):
        for n in ("../x", "a/../../x", "/tmp/megaswarm-x", "a/../../dest2/x"):
            self.bad(self.zip(("ok", b"1"), (n, b"1")))
            self.bad(self.tar(("ok", b"1"), (n, b"1")))

    def test_links_and_specials(self):
        for kind in (tarfile.SYMTYPE, tarfile.LNKTYPE):
            self.bad(self.tar(("ok", b"1"), ("l", b"", {"type": kind, "linkname": "ok"})))
        self.bad(self.tar(("f", b"", {"type": tarfile.FIFOTYPE})))
        self.bad(self.zip(("l", b"/etc/passwd", stat.S_IFLNK | 0o777)))

    def test_link_already_in_dest(self):
        self.dest.mkdir()
        out = self.t / "outside"
        out.mkdir()
        os.symlink(out, self.dest / "a")
        self.bad(self.zip(("a/x", b"1")))
        self.assertEqual(list(out.iterdir()), [])

    def test_overwrite_and_duplicates(self):
        self.dest.mkdir()
        (self.dest / "x").write_text("old")
        self.bad(self.zip(("new/y", b"1"), ("x", b"1")))
        self.bad(self.tar(("d", b"1"), ("d", b"2")))
        self.bad(self.tar(("e", b"1"), ("./e", b"2")))
        self.bad(self.tar(("f", b"1"), ("f/g", b"2")))

    def test_limits(self):
        self.bad(self.zip(*[(str(i), b"") for i in range(6)]), max_files=5)
        self.bad(self.zip(("a", b"0" * 2000), ("b", b"0" * 2000)), max_bytes=3000)
        self.bad(self.tar(("a", b"0" * 4000)), max_bytes=3000)
        self.assertEqual(unpack(self.zip(("a", b"0" * 3000)), self.dest, max_bytes=3000), ["a"])

    def test_lying_size(self):
        p = self.zip(("a", b"0" * 200000))
        raw = bytearray(p.read_bytes())
        for sig, off in ((b"PK\x03\x04", 22), (b"PK\x01\x02", 24)):
            raw[raw.index(sig) + off:raw.index(sig) + off + 4] = struct.pack("<I", 10)
        p.write_bytes(raw)
        self.bad(p, max_bytes=1000)

    def test_damaged(self):
        for data in (b"", b"hello", b"PK\x03\x04junk", self.tar(("a", os.urandom(9000))).read_bytes()[:4000]):
            p = self.t / "z"
            p.write_bytes(data)
            self.bad(p)

    def test_mode_bits(self):
        unpack(self.tar(("s", b"1", {"mode": 0o6755})), self.dest)
        unpack(self.zip(("z", b"1", 0o106755)), self.dest)
        for n in "sz":
            self.assertEqual((self.dest / n).stat().st_mode & 0o7000, 0)
