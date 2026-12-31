import struct
import unittest

from inventory import entries, HEADER, Incomplete


def record(name, *, step=0, ident=1):
    raw = name.encode("utf-16-le")
    buf = bytearray(max(HEADER + len(raw), step))
    struct.pack_into("<I", buf, 0, step)
    struct.pack_into("<4I", buf, 56, 32, len(raw), 0, 0)
    buf[72:88] = ident.to_bytes(16, "little")
    buf[88:88 + len(raw)] = raw
    return buf


class RecordTests(unittest.TestCase):
    def test_exact_names_and_opaque_id(self):
        data = record("e\u0301", step=96, ident=1 << 119) + record("\U0001f5c2")
        rows = list(entries(data))
        self.assertEqual([r[0] for r in rows], [s.encode("utf-16-le") for s in ("e\u0301", "\U0001f5c2")])
        self.assertEqual(rows[0][1], (1 << 119).to_bytes(16, "little"))

    def test_only_exact_dots_skipped(self):
        self.assertEqual(list(entries(record(".", step=96) + record("..", step=96) + record(".env")))[0][0],
                         ".env".encode("utf-16-le"))

    def test_malformed_record_is_not_complete(self):
        for offset, value in [(0, 3), (0, 8192), (60, 3), (60, 8192), (68, 17), (56, 0x400)]:
            with self.subTest(offset=offset, value=value):
                buf = record("a")
                struct.pack_into("<I", buf, offset, value)
                with self.assertRaises(Incomplete):
                    list(entries(buf))
        for bad in [b"", bytes(89), record("bad\0name"), record("a:b"), record("x", ident=0)]:
            with self.assertRaises(Incomplete):
                list(entries(bad))


if __name__ == "__main__":
    unittest.main()
