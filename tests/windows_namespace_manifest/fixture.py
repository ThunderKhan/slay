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


def user_sid():
    who = Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe"
    row = subprocess.check_output([str(who), "/user", "/fo", "csv", "/nh"], text=True)
    sid = next(csv.reader(row.splitlines()))[-1].strip()
    if not re.fullmatch(r"S-1-(?:\d+-)+\d+", sid):
        raise RuntimeError("no current user SID")
    return sid


def private_directory(path):
    sid = user_sid()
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
        if not mkdir(str(path), c.byref(SA(c.sizeof(SA), sd.value, False))):
            raise c.WinError(c.get_last_error())  # never adopt a pre-existing root
        return path
    finally:
        if free(sd):
            raise RuntimeError("security descriptor release failed")


def private_root(temp):
    return private_directory(temp / ("slay-manifest-" + secrets.token_hex(16)))


def run_reader(exe, handle, args=(), reason=None):
    # Child gets one explicitly inherited borrowed handle, never a pathname.
    os.set_handle_inheritable(handle, True)
    try:
        info = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
        process = subprocess.run([str(exe), str(handle), *args], startupinfo=info, close_fds=True,
                                 check=True, capture_output=True, text=True, timeout=20)
        if args and args[0] in ("--tree", "--private-tree", "--private-chain") and process.stderr:
            print(process.stderr.strip())
        if reason is not None:
            assert f"tree observation refused: {reason}" in process.stderr, process.stderr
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


def tree_read(exe, n, root, access=0x20081):
    h = n.handle(root, access=access, share=1)
    try:
        return run_reader(exe, h, ["--tree"])
    finally:
        assert n.close(h)


def native_links(n, path):
    h = n.handle(path)
    try:
        value = c.create_string_buffer(24)
        assert n.info(h, 1, c.byref(value), 24)
        return struct.unpack_from("<I", value.raw, 16)[0]
    finally:
        assert n.close(h)


def native_change(n, path):
    h = n.handle(path)
    try:
        value = c.create_string_buffer(40)
        assert n.info(h, 0, c.byref(value), 40)
        changed = struct.unpack_from("<q", value.raw, 24)[0]
        assert changed > 0
        return changed
    finally:
        assert n.close(h)


def independently_compare_tree(lines, n, root, dir_paths, file_paths):
    root_id = n.identity(root)
    vol, lo, hi = struct.unpack("<QQQ", root_id)
    assert lines[0] == f"parent:{vol}:{lo}:{hi}", lines
    all_entries = dir_paths + file_paths
    expected = {}
    for p in all_entries:
        parent = n.identity(p.parent)
        assert parent[:8] == root_id[:8]
        expected[(parent, p.name.encode("utf-16-le"))] = (
            n.identity(p), p.lstat().st_file_attributes, native_links(n, p), native_change(n, p))
    actual = {}
    for line in lines[1:-2]:
        parent, name_json, id_json, attrs, links, changed = line.split("|")
        prefix, plow, phigh = parent.split(":")
        assert prefix == "entry"
        parent_id = struct.pack("<QQQ", vol, int(plow), int(phigh))
        key = (parent_id, b"".join(struct.pack("<H", unit) for unit in json.loads(name_json)))
        assert key not in actual
        actual[key] = (root_id[:8] + bytes(json.loads(id_json)), int(attrs), int(links), int(changed))
    assert actual == expected, "recursive native census disagreed with independent known fixture identities"
    prefix, differences = lines[-2].split(":")
    assert prefix == "cache-differences" and 0 <= int(differences) <= len(all_entries)
    print(f"Observed {differences} cached-enumeration versus live-handle ChangeTime differences")
    unique = len({n.identity(p) for p in file_paths})
    assert lines[-1] == f"tree:{len(dir_paths)+1}:{len(file_paths)}:{unique}"
    return unique


def tree_cases(exe, n, base):
    # Every explicitly trusted directory is created atomically with the same
    # narrow owner-only protected descriptor. No chmod or ACL adjustment of any
    # existing path. All outside markers remain in the freshly allocated base.
    root = private_directory(base / "recursive")
    left = private_directory(root / "left")
    right = private_directory(root / "right")
    deeper = private_directory(right / "nested")
    empty = private_directory(left / "empty")
    branch = private_directory(deeper / "branch")
    dirs = [left, right, deeper, empty, branch]

    primary = left / "caf\u00e9.txt"
    alias1 = deeper / "second name.txt"
    alias2 = branch / "\U0001f5c2 third.txt"
    identical = right / "same contents.txt"
    separate = root / "root marker.bin"
    primary.write_bytes(b"all inside aliases")
    os.link(primary, alias1)
    os.link(primary, alias2)
    identical.write_bytes(primary.read_bytes())
    separate.write_bytes(b"independent fixture sentinel")
    outside = base / "tree outside sentinel"
    outside.write_bytes(b"outside tree preserved")
    file_paths = [primary, alias1, alias2, identical, separate]
    originals = {p: (n.identity(p), p.read_bytes()) for p in file_paths + [outside]}
    assert native_links(n, primary) == 3 and n.identity(primary) != n.identity(identical)
    unique = independently_compare_tree(tree_read(exe, n, root), n, root, dirs, file_paths)
    assert unique == 3
    # Identical report on a fresh borrowed handle, independent of enumeration order.
    assert independently_compare_tree(tree_read(exe, n, root), n, root, dirs, file_paths) == unique
    print(f"PASS: whole-tree retained ancestry, {len(dirs)+1} directories, {len(file_paths)} names, {unique} identities")
    assert tree_read(exe, n, root, access=0x81) == ["refused"]
    print("PASS: unavailable owner/DACL read access refused")

    external_alias = base / "outside-tree alias.txt"
    os.link(primary, external_alias)
    assert native_links(n, primary) == 4
    assert tree_read(exe, n, root) == ["refused"]
    assert n.identity(external_alias) == originals[primary][0]
    assert external_alias.read_bytes() == originals[primary][1]
    print("PASS: extra alias outside retained tree refused, no alias searched or removed")
    assert all((n.identity(p), p.read_bytes()) == old for p, old in originals.items())

    inherited = private_directory(base / "untrusted ancestry")
    ordinary = inherited / "ordinary inherited subdir"
    ordinary.mkdir()
    untouched = ordinary / "untouched.bin"
    untouched.write_bytes(b"ordinary inherited chain")
    untouched_id = n.identity(untouched)
    assert tree_read(exe, n, inherited) == ["refused"]
    assert n.identity(untouched) == untouched_id and untouched.read_bytes() == b"ordinary inherited chain"
    print("PASS: outside strict protected directory descriptor policy refused")

    link_root = private_directory(base / "recursive links")
    inner = private_directory(link_root / "inner")
    target = private_directory(base / "recursive link target")
    target_marker = target / "target.marker"
    target_marker.write_bytes(b"never follow")
    target_marker_id = n.identity(target_marker)
    link = inner / "junction"
    env = dict(os.environ, SLAY_LINK=str(link), SLAY_TARGET=str(target))
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                    "$ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path "
                    "$env:SLAY_LINK -Target $env:SLAY_TARGET | Out-Null"],
                   env=env, check=True, timeout=20)
    assert tree_read(exe, n, link_root) == ["refused"]
    assert link.lstat().st_file_attributes & 0x400
    assert n.identity(target_marker) == target_marker_id and target_marker.read_bytes() == b"never follow"
    print("PASS: nested reparse entry refused and linked target intact")

    capped = private_directory(base / "entry limit")
    bounded_markers = [capped / f"member-{i:03d}.bin" for i in range(129)]
    for p in bounded_markers:
        p.write_bytes(b"bounded fixture")
    assert tree_read(exe, n, capped) == ["refused"]  # hard 128-descendant cap
    assert all(p.read_bytes() == b"bounded fixture" for p in bounded_markers)
    print("PASS: traversal cap exceeded; no partial tree emitted; every entry remains")


def create_private_file(path, payload, group_read=False):
    # Explicit descriptor at CREATE_NEW, only on a newly generated fixture.
    # The optional negative case grants read-only access to BU, never mutation.
    sid = user_sid()
    descriptor = f"O:{sid}D:P(A;;FA;;;{sid})"
    if group_read:
        descriptor += "(A;;FR;;;BU)"
    adv = c.WinDLL("advapi32", use_last_error=True)
    k = c.WinDLL("kernel32", use_last_error=True)
    class SA(c.Structure):
        _fields_ = [("length", w.DWORD), ("descriptor", c.c_void_p), ("inherit", w.BOOL)]
    convert = adv.ConvertStringSecurityDescriptorToSecurityDescriptorW
    convert.argtypes = [w.LPCWSTR, w.DWORD, c.POINTER(c.c_void_p), c.c_void_p]
    convert.restype = w.BOOL
    create = k.CreateFileW
    create.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, c.POINTER(SA), w.DWORD, w.DWORD, w.HANDLE]
    create.restype = w.HANDLE
    close = k.CloseHandle
    close.argtypes = [w.HANDLE]
    close.restype = w.BOOL
    free = k.LocalFree
    free.argtypes = [c.c_void_p]
    free.restype = c.c_void_p
    sd = c.c_void_p()
    if not convert(descriptor, 1, c.byref(sd), None):
        raise c.WinError(c.get_last_error())
    try:
        h = create(str(path), 0x40000000, 0, c.byref(SA(c.sizeof(SA), sd.value, False)), 1, 128, None)
        if h in (None, c.c_void_p(-1).value):
            raise c.WinError(c.get_last_error())
        assert close(h)
    finally:
        assert not free(sd)
    with path.open("r+b") as f:
        assert f.write(payload) == len(payload)
    return path


def policy_tree(exe, n, path, reason=None):
    h = n.handle(path, access=0x20081, share=1)
    try:
        return run_reader(exe, h, ["--private-tree"], reason)
    finally:
        assert n.close(h)


def chain_baseline(exe, n, anchor, chain):
    # Fixture oracle supplies only previously enumerated record values.
    v, lo, hi = struct.unpack("<QQQ", n.identity(anchor))
    fields = [f"parent:{v}:{lo}:{hi}"]
    current = anchor
    for member in chain:
        h = n.handle(current, access=0x20081, share=1)
        try:
            rows = run_reader(exe, h)
            assert rows[0].startswith("parent:") and rows[-1].startswith("complete:")
            candidates = [r for r in rows[1:-1]
                          if b"".join(struct.pack("<H", unit) for unit in
                                      json.loads(r.split("|")[0])) == member.name.encode("utf-16-le")]
            assert len(candidates) == 1
            fields.extend(candidates)
        finally:
            assert n.close(h)
        current = member
    return fields


def private_chain(exe, n, anchor, baseline, reason=None):
    h = n.handle(anchor, access=0x20081, share=1)
    try:
        return run_reader(exe, h, ["--private-chain", *baseline], reason)
    finally:
        assert n.close(h)


def policy_cases(exe, n, base):
    anchor = private_directory(base / "policy anchor")
    outer = private_directory(anchor / "outer")
    selected = private_directory(outer / "selected")
    nested = private_directory(selected / "nested")
    x = create_private_file(selected / "primary.bin", b"policy primary")
    y = create_private_file(nested / "another.bin", b"policy nested")
    sentinel = create_private_file(outer / "ancestor marker", b"retained owner marker")
    baseline = chain_baseline(exe, n, anchor, [outer, selected])
    inside = private_chain(exe, n, anchor, baseline)
    assert inside[0] == "chain:2", inside
    independently_compare_tree(inside[1:], n, selected, [nested], [x, y])
    print("PASS: protected root/ancestor chain and strict file descriptors observed together")
    selected_id = n.identity(selected)
    outer_id = n.identity(outer)
    child_id = n.identity(x)
    sentinel_id = n.identity(sentinel)

    # All previous handles are closed. Serial move of self-created fixtures
    # preserves the originally selected directory and its child identities
    # while its ancestor changes. A leaf-only comparison is insufficient.
    saved = anchor / "saved outer"
    outer.rename(saved)
    private_directory(outer)
    (saved / "selected").rename(selected)
    assert n.identity(selected) == selected_id and n.identity(x) == child_id
    assert n.identity(outer) != outer_id and n.identity(saved) == outer_id
    assert private_chain(exe, n, anchor, baseline, "ancestor attachment mismatch") == ["refused"]
    fresh = chain_baseline(exe, n, anchor, [outer, selected])
    inside2 = private_chain(exe, n, anchor, fresh)
    assert inside2[0] == "chain:2"
    independently_compare_tree(inside2[1:], n, selected, [nested], [x, y])
    assert n.identity(saved / sentinel.name) == sentinel_id
    assert (saved / sentinel.name).read_bytes() == b"retained owner marker"
    assert x.read_bytes() == b"policy primary" and y.read_bytes() == b"policy nested"
    print("PASS: ancestor identity change refused even though selected/file IDs remained unchanged")

    insecure = anchor / "ordinary ancestor"
    insecure.mkdir()
    private_selected = private_directory(insecure / "private selected")
    keeper = create_private_file(private_selected / "keep", b"ordinary ancestor fixture")
    kid = n.identity(keeper)
    ordinary_chain = chain_baseline(exe, n, anchor, [insecure, private_selected])
    assert private_chain(exe, n, anchor, ordinary_chain, "ancestor descriptor") == ["refused"]
    assert n.identity(keeper) == kid and keeper.read_bytes() == b"ordinary ancestor fixture"
    print("PASS: ordinary inherited ancestor refused despite private selected tree")

    # Separate anchor so that the unrelated junction doesn't influence the
    # ordinary ancestor/ACL fixtures above.
    janchor = private_directory(base / "junction chain anchor")
    jo = private_directory(janchor / "outer")
    js = private_directory(jo / "selected")
    jold = create_private_file(js / "old", b"original chosen tree")
    joldid = n.identity(jold)
    jbaseline = chain_baseline(exe, n, janchor, [jo, js])
    preserved = jo / "preserved selected"
    js.rename(preserved)
    target = private_directory(base / "other target")
    tm = create_private_file(target / "outside", b"outside target")
    tmid = n.identity(tm)
    env = dict(os.environ, SLAY_LINK=str(js), SLAY_TARGET=str(target))
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                    "$ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path "
                    "$env:SLAY_LINK -Target $env:SLAY_TARGET | Out-Null"],
                   env=env, check=True, timeout=20)
    assert private_chain(exe, n, janchor, jbaseline, "ancestor census") == ["refused"]
    assert js.lstat().st_file_attributes & 0x400
    assert n.identity(preserved / "old") == joldid and (preserved / "old").read_bytes() == b"original chosen tree"
    assert n.identity(tm) == tmid and tm.read_bytes() == b"outside target"
    print("PASS: changed chain junction refused and both original/linked target untouched")

    ordinary_files = private_directory(base / "inherited file descriptor")
    ordinary = ordinary_files / "inherited.bin"
    ordinary.write_bytes(b"ordinary inherited file")
    old = n.identity(ordinary)
    assert tree_read(exe, n, ordinary_files)[-1] == "tree:1:1:1"
    assert policy_tree(exe, n, ordinary_files, "file descriptor") == ["refused"]
    assert ordinary.read_bytes() == b"ordinary inherited file" and n.identity(ordinary) == old
    group_files = private_directory(base / "extra read principal")
    group_file = create_private_file(group_files / "group.bin", b"group read only", group_read=True)
    gid = n.identity(group_file)
    assert tree_read(exe, n, group_files)[-1] == "tree:1:1:1"
    assert policy_tree(exe, n, group_files, "file descriptor") == ["refused"]
    assert group_file.read_bytes() == b"group read only" and n.identity(group_file) == gid
    print("PASS: ordinary inherited file and extra group-read ACE refused by strict descriptor gate")


def independent_privilege_observation(exe):
    # Query the same primary user token from the parent process without
    # enabling a privilege, changing token state, or opening another process.
    k = c.WinDLL("kernel32", use_last_error=True)
    adv = c.WinDLL("advapi32", use_last_error=True)
    k.GetCurrentProcess.restype = w.HANDLE
    k.CloseHandle.argtypes = [w.HANDLE]
    k.CloseHandle.restype = w.BOOL
    adv.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, c.POINTER(w.HANDLE)]
    adv.OpenProcessToken.restype = w.BOOL
    adv.GetTokenInformation.argtypes = [w.HANDLE, c.c_int, c.c_void_p, w.DWORD, c.POINTER(w.DWORD)]
    adv.GetTokenInformation.restype = w.BOOL
    adv.LookupPrivilegeValueW.argtypes = [w.LPCWSTR, w.LPCWSTR, c.c_void_p]
    adv.LookupPrivilegeValueW.restype = w.BOOL
    token = w.HANDLE()
    assert adv.OpenProcessToken(k.GetCurrentProcess(), 8, c.byref(token))
    try:
        used = w.DWORD()
        data = c.create_string_buffer(3072)
        assert adv.GetTokenInformation(token, 3, c.byref(data), len(data), c.byref(used))
        count = struct.unpack_from("<I", data.raw)[0]
        assert 4 + count*12 <= used.value <= len(data)
        values = {}
        for i in range(count):
            low, high, flags = struct.unpack_from("<III", data.raw, 4+12*i)
            assert (low, high) not in values
            values[low, high] = flags
        names = ("SeBackupPrivilege", "SeRestorePrivilege", "SeTakeOwnershipPrivilege",
                 "SeManageVolumePrivilege", "SeSecurityPrivilege")
        states = {}
        for name in names:
            luid = c.create_string_buffer(8)
            assert adv.LookupPrivilegeValueW(None, name, c.byref(luid))
            key = struct.unpack("<II", luid.raw)
            states[name] = "absent" if key not in values else ("enabled" if values[key] & 2 else "assigned")
    finally:
        assert k.CloseHandle(token)
    got = subprocess.check_output([str(exe), "0", "--privileges"], text=True, timeout=20).splitlines()
    present = sum(s != "absent" for s in states.values())
    enabled = sum(s == "enabled" for s in states.values())
    suffix = "assigned high-impact privileges" if present else "restricted observations only"
    expected = [f"{name}:{value}" for name, value in states.items()] + [
        f"privilege-count:{present}:{enabled}", f"not-certified: {suffix}"]
    assert got == expected, (got, expected)
    print(f"PASS: independent token observation: {present} high-impact assignments; {enabled} enabled; never certified")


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
    tree_cases(exe, n, base)
    policy_cases(exe, n, base)
    independent_privilege_observation(exe)
    assert sentinel.read_bytes() == b"not enumerated or changed"
    assert (root / "subdir" / "never-enumerated").read_bytes() == b"child"
    print("PASS: exact identity, alias, Unicode, type, and marker controls; no fixture cleanup")


if __name__ == "__main__":
    run()
