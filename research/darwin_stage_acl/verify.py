"""No user paths or mutation command. Native writes are confined to a new fixture."""
import ctypes as C
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
import tempfile
import unittest

from probe import CAPACITY, MAGIC, MAX_ACE, NOACL, RETURNED, SECURITY, decode, read_fd


def packet(count, entries=0, flags=0):
    length = 44 + 24 * entries
    return bytearray(struct.pack("=6IiI", 32 + length, RETURNED | SECURITY, 0, 0, 0, 0, 8, length)
                     + struct.pack("=I32xII", MAGIC, count, flags) + bytes(24 * entries))


class Decoder(unittest.TestCase):
    def test_noacl_empty_and_entries_are_distinct(self):
        for value, count, expected in ((NOACL, 0, "explicit-no-acl"), (0, 0, "explicit-empty-acl"),
                                     (1, 1, "entries-present"), (MAX_ACE, MAX_ACE, "entries-present")):
            self.assertEqual(decode(packet(value, count)), expected)

    def test_missing_attr_is_not_noacl(self):
        self.assertEqual(decode(struct.pack("=6I", 24, RETURNED, 0, 0, 0, 0)), "unavailable")

    def test_errors_and_unexpected_layout_are_unknown(self):
        cases = [b"", bytes(32), packet(2, 1), packet(NOACL, 1), packet(0, flags=1),
                 packet(MAX_ACE + 1), packet(1, 1)[:-1]]
        for at, replacement in [(0, CAPACITY + 1), (4, RETURNED), (8, 1), (24, 0xffffffff),
                                (24, 12), (28, 0), (32, 0), (68, 1)]:
            bad = packet(0)
            struct.pack_into("=I", bad, at, replacement)
            cases.append(bad)
        for buf in cases:
            self.assertEqual(decode(buf), "unavailable")

    def test_extra_capacity_is_not_returned_data(self):
        self.assertEqual(decode(packet(0) + bytes(32)), "explicit-empty-acl")


def has_first_ace(fd):
    libc = C.CDLL(None, use_errno=True)
    getter = libc.acl_get_fd_np
    getter.argtypes, getter.restype = [C.c_int, C.c_int], C.c_void_p
    first = libc.acl_get_entry
    first.argtypes, first.restype = [C.c_void_p, C.c_int, C.POINTER(C.c_void_p)], C.c_int
    free = libc.acl_free
    free.argtypes, free.restype = [C.c_void_p], C.c_int
    acl = getter(fd, 0x100)
    if not acl:
        raise AssertionError("explicit fixture ACL not available from libc")
    try:
        entry = C.c_void_p()
        return first(acl, 0, C.byref(entry)) == 0 and bool(entry)
    finally:
        if free(acl) != 0:
            raise AssertionError("acl_free failed")


class Native(unittest.TestCase):
    def test_private_fixture(self):
        self.assertEqual(sys.platform, "darwin", "run native checks on macOS; never report a skip as a pass")
        with tempfile.TemporaryDirectory(prefix="slay-darwin-acl-", dir=os.getenv("RUNNER_TEMP")) as tmp:
            base = Path(tmp)
            stage = base / "stage"
            stage.mkdir(mode=0o700)
            sentinel = base / "sentinel"
            sentinel.write_bytes(b"preserve\n")
            fd = os.open(stage, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                self.assertEqual(read_fd(-1), "unavailable")
                subprocess.run(["/bin/chmod", "-N", stage], check=True, timeout=5)
                baseline = read_fd(fd)
                self.assertIn(baseline, {"unavailable", "explicit-empty-acl", "explicit-no-acl"})
                print("ordinary directory (not authorization):", baseline, flush=True)
                subprocess.run(["/bin/chmod", "+a", "everyone allow list,search", stage], check=True, timeout=5)
                self.assertEqual(stat.S_IMODE(os.fstat(fd).st_mode), 0o700)
                self.assertTrue(has_first_ace(fd), "independent libc oracle should see fixture ACE")
                self.assertEqual(read_fd(fd), "entries-present")
                subprocess.run(["/bin/chmod", "-N", stage], check=True, timeout=5)
                self.assertEqual(read_fd(fd), baseline)
                self.assertEqual(sentinel.read_bytes(), b"preserve\n")
            finally:
                os.close(fd)


if __name__ == "__main__":
    unittest.main()
