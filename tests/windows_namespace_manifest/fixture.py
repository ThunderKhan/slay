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


def run_reader(exe, handle, args=()):
    # Child gets one explicitly inherited borrowed handle, never a pathname.
    os.set_handle_inheritable(handle, True)
    try:
        info = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
        process = subprocess.run([str(exe), str(handle), *args], startupinfo=info, close_fds=True,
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
    return lines[:-1]


def snapshot(exe, n, path, expected=None):
    # Separate processes close their own read-only handles before fixture setup
    # changes. No concurrent actor, path substitution attack, or destructive
    # workflow is used. Only ordinary, self-created members of base are moved.
    h = n.handle(path, access=0x81, share=1)
    try:
        if expected is not None:
            assert run_reader(exe, h, ["--bind", *expected]) == ["refused"]
        old = run_reader(exe, h)
        assert old[0].startswith("parent:") and old[-1].startswith("complete:")
        before = old[:-1]
        assert run_reader(exe, h, ["--bind", *before]) == [f"bound:{len(before)-1}"]
        return before
    finally:
        assert n.close(h)


def attachment_cases(exe, n, base):
    root = base / "changes"
    root.mkdir()
    current = root / "original.bin"
    preserved = root / "renamed.bin"
    saved = base / "saved-original.bin"
    marker = root / "marker.bin"
    current.write_bytes(b"ordinary fixture old")
    marker.write_bytes(b"unchanged sibling")
    marker_id = n.identity(marker)
    old_id = n.identity(current)
    initial = snapshot(exe, n, root)
    # Controlled serial rename in a wholly private test tree. Old name absent,
    # same old identity under new name: stale expected namespace must refuse.
    current.rename(preserved)
    assert n.identity(preserved) == old_id and not current.exists()
    after_rename = snapshot(exe, n, root, initial)
    assert initial[0] == after_rename[0]
    print("PASS: changed name rejected; fresh attachment accepted")
    # Preserve the old object; create a separate ordinary fixture with the
    # same name and contents. New identity, otherwise matching names/payload.
    preserved.rename(saved)
    with preserved.open("xb") as f:
        f.write(b"ordinary fixture old")
    assert n.identity(saved) == old_id and n.identity(preserved) != old_id
    after_identity = snapshot(exe, n, root, after_rename)
    assert after_identity[0] == after_rename[0]
    print("PASS: changed identity rejected; fresh attachment accepted")
    assert n.identity(marker) == marker_id and marker.read_bytes() == b"unchanged sibling"
    assert preserved.read_bytes() == saved.read_bytes() == b"ordinary fixture old"

    target = base / "link-target"
    target.mkdir()
    target_marker = target / "outside-link.bin"
    target_marker.write_bytes(b"preserve linked target")
    target_id = n.identity(target_marker)
    host = base / "links"
    host.mkdir()
    companion = host / "ordinary.bin"
    companion.write_bytes(b"ordinary")
    junction = host / "junction"
    env = dict(os.environ, SLAY_LINK=str(junction), SLAY_TARGET=str(target))
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                    "$ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path "
                    "$env:SLAY_LINK -Target $env:SLAY_TARGET | Out-Null"],
                   env=env, check=True, timeout=20)
    assert junction.lstat().st_file_attributes & 0x400
    # The no-follow parent handle itself is a reparse object in the second
    # case. The native probe must return a single refusal, never partial rows.
    for path in (host, junction):
        h = n.handle(path, access=0x81, share=1)
        try:
            assert run_reader(exe, h) == ["refused"]
            assert run_reader(exe, h, ["--bind", *initial]) == ["refused"]
        finally:
            assert n.close(h)
    assert target_marker.read_bytes() == b"preserve linked target" and n.identity(target_marker) == target_id
    assert companion.read_bytes() == b"ordinary" and junction.lstat().st_file_attributes & 0x400
    print("PASS: reparse entry and borrowed reparse root refused; link, target and marker intact")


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
        baseline = check_reader(exe, h, identity, inventory, pages)
        assert run_reader(exe, h, ["--bind", *baseline]) == [f"bound:{len(listed)}"]
        # Repeating one valid line instead of the last one cannot produce completion.
        duplicate = baseline[:-1]+[baseline[1]]
        assert run_reader(exe, h, ["--bind", *duplicate]) == ["refused"]
        print(f"PASS: all {len(listed)} enumerated names bound twice to identical native objects with retained handles")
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
    attachment_cases(exe, n, base)
    assert sentinel.read_bytes() == b"not enumerated or changed"
    assert (root / "subdir" / "never-enumerated").read_bytes() == b"child"
    print("PASS: exact identity, alias, Unicode, type, and marker controls; no fixture cleanup")


if __name__ == "__main__":
    run()
