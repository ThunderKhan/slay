"""Compare a directory-handle census with independently opened fixture entries."""
import csv
import json
import struct
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integration"))
from windows_removal_acceptance import Native, hosted_root
from inventory import Incomplete, read_directory


def private_root(temp):
    who = Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe"
    row = subprocess.check_output([str(who), "/user", "/fo", "csv", "/nh"], text=True)
    sid = next(csv.reader(row.splitlines()))[-1].strip()
    if not re.fullmatch(r"S-1-(?:\d+-)+\d+", sid):
        raise RuntimeError("no current user SID")
    adv = c.WinDLL("advapi32", use_last_error=True)
    k = c.WinDLL("kernel32", use_last_error=True)

    class SA(c.Structure):
        _fields_ = [("length", w.DWORD), ("descriptor", c.c_void_p), ("inherit", w.BOOL)]

    convert = adv.ConvertStringSecurityDescriptorToSecurityDescriptorW
    convert.argtypes = [w.LPCWSTR, w.DWORD, c.POINTER(c.c_void_p), c.c_void_p]
    convert.restype = w.BOOL
    mkdir = k.CreateDirectoryW
    mkdir.argtypes = [w.LPCWSTR, c.POINTER(SA)]
    mkdir.restype = w.BOOL
    free = k.LocalFree
    free.argtypes = [c.c_void_p]
    free.restype = c.c_void_p
    sd = c.c_void_p()
    if not convert(f"O:{sid}D:P(A;OICI;FA;;;{sid})", 1, c.byref(sd), None):
        raise c.WinError(c.get_last_error())
    try:
        p = temp / ("slay-manifest-" + secrets.token_hex(16))
        if not mkdir(str(p), c.byref(SA(c.sizeof(SA), sd.value, False))):
            raise c.WinError(c.get_last_error())  # never adopt a pre-existing root
        return p
    finally:
        if free(sd):
            raise RuntimeError("security descriptor release failed")


def run_reader(exe, handle):
    # Child gets one explicitly inherited borrowed handle, never a pathname.
    os.set_handle_inheritable(handle, True)
    try:
        info = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
        process = subprocess.run([str(exe), str(handle)], startupinfo=info, close_fds=True,
                                 check=True, capture_output=True, text=True, timeout=20)
        return process.stdout.splitlines()
    finally:
        os.set_handle_inheritable(handle, False)


def check_reader(exe, handle, parent, observed, page_count):
    lines = run_reader(exe, handle)
    vol, low, high = struct.unpack("<QQQ", parent)
    assert lines[0] == f"parent:{vol}:{low}:{high}"
    assert lines[-1] == f"complete:{page_count}"
    actual = {}
    for line in lines[1:-1]:
        name_json, id_json, attrs = line.split("|")
        key = b"".join(struct.pack("<H", unit) for unit in json.loads(name_json))
        assert key not in actual
        actual[key] = (parent[:8] + bytes(json.loads(id_json)), int(attrs))
    assert actual == observed, "Blood and independent Win32 observations differ"


def run():
    if len(sys.argv) != 1 or sys.flags.optimize or os.name != "nt" or c.sizeof(c.c_void_p) != 8:
        raise RuntimeError("unoptimized native Windows x64 fixture only, no arguments")
    n = Native()
    temp = hosted_root(n)
    exe = (temp / "slay-exact-names.exe").resolve(strict=True)
    base = private_root(temp)
    sentinel = base / "outside"
    sentinel.write_bytes(b"not enumerated or changed")
    root = base / "inventory"
    root.mkdir()
    names = ["leaf.bin", "two words", "caf\u00e9", "cafe\u0301", "\U0001f5c2-notes",
             "long-" + "v" * 65, *[f"page-{i:02d}" for i in range(34)]]
    for index, name in enumerate(names):
        with (root / name).open("xb") as f:
            f.write(bytes([index]))
    alias_name = "different-name.bin"
    os.link(root / names[0], root / alias_name)
    (root / "subdir").mkdir()
    (root / "subdir" / "never-enumerated").write_bytes(b"child")
    listed = names + [alias_name, "subdir"]
    expected = {s.encode("utf-16-le"): (n.identity(root / s), (root / s).lstat().st_file_attributes)
                for s in listed}

    # No write/delete sharing on this handle is not a general subtree lock.
    h = n.handle(root, access=0x81, share=1)  # LIST_DIRECTORY | READ_ATTRIBUTES
    try:
        for repetition in range(2):
            identity, inventory, pages = read_directory(n, h)
            assert identity == n.identity(root)
            assert pages >= 2, "fixture must actually exercise continuation"
            assert inventory == expected, (set(expected) - set(inventory), set(inventory) - set(expected))
        check_reader(exe, h, identity, inventory, pages)
        print(f"PASS: native Blood independently matched all {len(listed)} exact names, IDs, attributes and {pages} pages")
        print(f"PASS: two full restart/continue enumerations, {len(listed)} exact names, {pages} pages")
    finally:
        assert n.close(h)

    # Same handle API on a non-directory must not produce an empty 'success'.
    f = n.handle(root / names[0])
    try:
        assert run_reader(exe, f) == ["refused"]
        try:
            read_directory(n, f)
        except Incomplete:
            pass
        else:
            raise AssertionError("file handle accepted as a complete directory")
    finally:
        assert n.close(f)
    assert expected[names[0].encode("utf-16-le")][0] == expected[alias_name.encode("utf-16-le")][0]
    assert len(set(v[0] for v in expected.values())) == len(expected) - 1
    assert all((root / name).read_bytes() == bytes([i]) for i, name in enumerate(names))
    assert (root / alias_name).read_bytes() == b"\0" and (root / alias_name).stat().st_nlink == 2
    assert sentinel.read_bytes() == b"not enumerated or changed"
    assert (root / "subdir" / "never-enumerated").read_bytes() == b"child"
    print("PASS: exact identity, alias, Unicode, type, and marker controls; no fixture cleanup")


if __name__ == "__main__":
    run()
