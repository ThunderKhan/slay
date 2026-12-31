"""Fixture-only Windows x64/NTFS handle mutation observations; never product code."""
from contextlib import ExitStack
import ctypes as c
from ctypes import wintypes as w
from dataclasses import dataclass
import os
from pathlib import Path
import struct
import sys

from fixture import (Native, hosted_root, private_root, private_directory,
                     create_private_file, user_sid, chain_baseline,
                     private_chain, independently_compare_tree)
from inventory import read_directory

# All names, contents and the fixture root are created here. There is no
# path/handle argument, user configuration, product or recursive cleanup.
READ_DATA = 1
ADD_FILE = 2
READ_ATTRIBUTES = 0x80
READ_CONTROL = 0x20000
DELETE = 0x10000
SYNC = 0x100000
READ = READ_DATA | READ_ATTRIBUTES | READ_CONTROL | SYNC
FILE = 0x40
DIRECTORY = 1
SHARE_READ = 1
SHARE_DELETE = 4
SHARING_VIOLATION = 0xc0000043
NOT_FOUND = 0xc0000034
NAME_COLLISION = 0xc0000035
SACRIFICE = "sacrifice.bin"
RETAINED = ("rollback.bin", "occupied-rollback.bin", SACRIFICE)
MUTABLE = RETAINED + ("stale.bin", "linked.bin")


class Refused(Exception):
    pass


class UnicodeString(c.Structure):
    _fields_ = [("length", c.c_ushort), ("maximum", c.c_ushort),
                ("buffer", c.c_void_p)]


class ObjectAttributes(c.Structure):
    _fields_ = [("length", w.ULONG), ("root", w.HANDLE),
                ("name", c.POINTER(UnicodeString)), ("attributes", w.ULONG),
                ("descriptor", c.c_void_p), ("qos", c.c_void_p)]


class IOStatus(c.Structure):
    _fields_ = [("status_or_pointer", c.c_void_p), ("information", c.c_size_t)]


class RenameInfo(c.Structure):
    _fields_ = [("replace", w.BOOL), ("root", w.HANDLE),
                ("length", w.DWORD), ("filename", w.WCHAR * 1)]


@dataclass(frozen=True)
class Snapshot:
    identity: bytes
    attributes: int
    links: int
    changed: int
    size: int
    pending: bool
    directory: bool


class API:
    def __init__(self, native, sid):
        self.n = native
        self.sid = sid
        self.nt = c.WinDLL("ntdll", use_last_error=True)
        self.adv = c.WinDLL("advapi32", use_last_error=True)
        self.ntopen = self.nt.NtOpenFile
        self.ntopen.argtypes = [c.POINTER(w.HANDLE), w.DWORD, c.POINTER(ObjectAttributes),
                                c.POINTER(IOStatus), w.ULONG, w.ULONG]
        self.ntopen.restype = w.LONG
        self.ntset = self.nt.NtSetInformationFile
        self.ntset.argtypes = [w.HANDLE, c.POINTER(IOStatus), c.c_void_p, w.ULONG, c.c_int]
        self.ntset.restype = w.LONG
        self.set_info = native.bind(
            "SetFileInformationByHandle", [w.HANDLE, c.c_int, c.c_void_p, w.DWORD], w.BOOL)
        self.seek = native.bind("SetFilePointerEx", [w.HANDLE, c.c_longlong,
                                 c.c_void_p, w.DWORD], w.BOOL)
        self.read = native.bind("ReadFile", [w.HANDLE, c.c_void_p, w.DWORD,
                                 c.POINTER(w.DWORD), c.c_void_p], w.BOOL)
        self.free = native.bind("LocalFree", [c.c_void_p], c.c_void_p)
        self.security = self.adv.GetSecurityInfo
        self.security.argtypes = [w.HANDLE, c.c_int, w.DWORD, c.c_void_p, c.c_void_p,
                                  c.c_void_p, c.c_void_p, c.POINTER(c.c_void_p)]
        self.security.restype = w.DWORD
        self.to_desc = self.adv.ConvertStringSecurityDescriptorToSecurityDescriptorW
        self.to_desc.argtypes = [w.LPCWSTR, w.DWORD, c.POINTER(c.c_void_p), c.c_void_p]
        self.to_desc.restype = w.BOOL
        self.to_text = self.adv.ConvertSecurityDescriptorToStringSecurityDescriptorW
        self.to_text.argtypes = [c.c_void_p, w.DWORD, w.DWORD, c.POINTER(c.c_void_p), c.c_void_p]
        self.to_text.restype = w.BOOL
        assert c.sizeof(UnicodeString) == 16 and c.sizeof(ObjectAttributes) == 48
        assert c.sizeof(IOStatus) == 16 and RenameInfo.filename.offset == 20

    def close(self, h):
        if not self.n.close(h):
            raise c.WinError(c.get_last_error())

    def text(self, descriptor):
        out = c.c_void_p()
        if not self.to_text(descriptor, 1, 5, c.byref(out), None):
            raise c.WinError(c.get_last_error())
        try:
            return c.wstring_at(out)
        finally:
            assert not self.free(out)

    def strict_descriptor(self, h, directory):
        # Only compare the actual retained handle's owner and protected DACL
        # with the explicit descriptor used to create this exact fixture kind.
        # Neither access rights nor token state is changed.
        acl = "OICI" if directory else ""
        expected = c.c_void_p()
        if not self.to_desc(f"O:{self.sid}D:P(A;{acl};FA;;;{self.sid})",
                            1, c.byref(expected), None):
            raise c.WinError(c.get_last_error())
        actual = c.c_void_p()
        try:
            rc = self.security(h, 1, 5, None, None, None, None, c.byref(actual))
            if rc != 0:
                raise Refused(f"security query: {rc}")
            if self.text(actual) != self.text(expected):
                raise Refused("strict fixture owner/protected DACL")
        finally:
            if actual.value:
                assert not self.free(actual)
            assert not self.free(expected)

    def metadata(self, h):
        identity, basic, standard = (c.create_string_buffer(n) for n in (24, 40, 24))
        for cls, buf in ((18, identity), (0, basic), (1, standard)):
            if not self.n.info(h, cls, c.byref(buf), len(buf)):
                raise c.WinError(c.get_last_error())
        ident = identity.raw
        assert any(ident[8:])
        attributes = struct.unpack_from("<I", basic.raw, 32)[0]
        changed = struct.unpack_from("<q", basic.raw, 24)[0]
        _, size, links, pending, directory = struct.unpack_from("<qqIBB", standard.raw)
        assert changed > 0 and size >= 0 and pending in (0, 1) and directory in (0, 1)
        return Snapshot(ident, attributes, links, changed, size, bool(pending), bool(directory))

    def bytes(self, h, size):
        assert 0 < size <= 128
        assert self.seek(h, 0, None, 0), c.WinError(c.get_last_error())
        data, used = c.create_string_buffer(size), w.DWORD()
        assert self.read(h, data, size, c.byref(used), None), c.WinError(c.get_last_error())
        assert used.value == size
        return data.raw

    def open_relative(self, parent, name, access, share, kind):
        # A single explicit, ordinary generated component; never an absolute
        # name, parent traversal, stream or user-supplied path. Existing only.
        if not name or name in (".", "..") or any(ch in name for ch in "\\/:\0"):
            raise Refused("not a single fixture name")
        name_bytes = name.encode("utf-16-le")
        assert len(name_bytes) < 128
        buf = c.create_unicode_buffer(name)
        ns = UnicodeString(len(name_bytes), len(name_bytes) + 2, c.addressof(buf))
        oa = ObjectAttributes(c.sizeof(ObjectAttributes), parent, c.pointer(ns), 0, None, None)
        ios, out = IOStatus(), w.HANDLE()
        status = self.ntopen(c.byref(out), access, c.byref(oa), c.byref(ios), share,
                             kind | 0x20 | 0x00200000) & 0xffffffff
        if status != 0:
            assert not out.value
            return status, None
        assert out.value
        return 0, out.value

    def attach(self, parent, name, access, share, kind):
        status, h = self.open_relative(parent, name, access, share, kind)
        if status:
            raise Refused(f"relative open: {status:08x}")
        return h

    def checked_dir(self, h, expected, volume):
        current = self.metadata(h)
        if (current.identity != expected or current.identity[:8] != volume or
                not current.directory or current.pending or current.attributes & 0x400):
            raise Refused("retained directory identity/type")
        self.strict_descriptor(h, True)
        return current

    def checked_file(self, h, expected, payload):
        current = self.metadata(h)
        if current.identity != expected.identity:
            raise Refused("stale object identity")
        if (current.directory or current.pending or current.attributes & ~(0x20 | 0x80)
                or current.links != 1 or current.size != len(payload)):
            raise Refused("not a normal single-link fixture file")
        self.strict_descriptor(h, False)
        if self.bytes(h, current.size) != payload:
            raise Refused("fixture payload changed")
        return current


class Fixture:
    def __init__(self, api, base, stack):
        self.api, self.n, self.base, self.stack = api, api.n, base, stack
        self.source = private_directory(base / "source")
        self.stage = private_directory(base / "stage")
        self.outside = private_directory(base / "outside")
        self.payload = {name: ("SLAY disposable " + name).encode() for name in MUTABLE}
        self.files = {}
        self.parents = {}
        self.directory_ids = {p: self.n.identity(p) for p in
                              (base, self.source, self.stage, self.outside)}
        self.volume = self.directory_ids[base][:8]
        assert all(v[:8] == self.volume for v in self.directory_ids.values())

    def create(self, folder, name, payload):
        assert folder in (self.source, self.stage, self.outside)
        path = create_private_file(folder / name, payload)
        self.files[path] = (self.n.identity(path), payload)
        return path

    def hold(self):
        root = self.n.handle(self.base, access=READ, share=SHARE_READ)
        self.stack.callback(self.api.close, root)
        self.api.checked_dir(root, self.directory_ids[self.base], self.volume)
        self.parents[self.base] = root
        for p in (self.source, self.stage, self.outside):
            # Target directory handle is retained with the observed attachment;
            # ordinary ADD_FILE access only where the fixed fixture can stage.
            access = READ | (0 if p == self.outside else ADD_FILE)
            h = self.api.attach(root, p.name, access, SHARE_READ, DIRECTORY)
            self.stack.callback(self.api.close, h)
            self.api.checked_dir(h, self.directory_ids[p], self.volume)
            self.parents[p] = h

    def check_parents(self):
        for p, h in self.parents.items():
            self.api.checked_dir(h, self.directory_ids[p], self.volume)

    def snapshot(self, path):
        assert path.parent in self.parents
        h = self.api.attach(self.parents[path.parent], path.name, READ, SHARE_READ | SHARE_DELETE | 2, FILE)
        try:
            actual = self.api.metadata(h)
            assert actual.identity == self.files[path][0]
            return actual
        finally:
            self.api.close(h)

    def absent(self, folder, name):
        status, h = self.api.open_relative(self.parents[folder], name, READ, 7, FILE)
        if h:
            self.api.close(h)
        assert status == NOT_FOUND and h is None, (name, hex(status))

    def acquire(self, folder, name, expected, payload):
        assert folder == self.source and name in MUTABLE
        self.check_parents()
        h = self.api.attach(self.parents[folder], name, READ | DELETE, SHARE_READ, FILE)
        try:
            current = self.api.checked_file(h, expected, payload)
            if current != expected:
                raise Refused("file metadata changed before mutation")
            # Re-open only the *same* retained-parent component; permit the
            # already-held DELETE request in this read-only observer's share.
            self.confirm_attachment(folder, name, h, current, payload)
            return h
        except BaseException:
            self.api.close(h)
            raise

    def confirm_attachment(self, folder, name, h, expected, payload):
        self.check_parents()
        got = self.api.checked_file(h, expected, payload)
        peer = self.api.attach(self.parents[folder], name, READ, SHARE_READ | SHARE_DELETE, FILE)
        try:
            if self.api.checked_file(peer, expected, payload) != got:
                raise Refused("retained and relative attachment differ")
        finally:
            self.api.close(peer)
        return got

    def rename(self, h, source, source_name, dest, dest_name, expected, payload):
        # Only the exact generated ordinary source/stage names may move. Never
        # use overwrite, POSIX semantics, ignore-readonly, or a pathname API.
        assert source != dest and {source, dest} == {self.source, self.stage}
        assert source_name in RETAINED and dest_name in RETAINED + ("already-there.bin",)
        before = self.confirm_attachment(source, source_name, h, expected, payload)
        target = dest / dest_name
        target_is_occupied = target in self.files
        self.check_markers()
        self.check_namespace()
        if not target_is_occupied:
            self.absent(dest, dest_name)
        text = dest_name.encode("utf-16-le")
        count = RenameInfo.filename.offset + len(text) + 2
        buf = c.create_string_buffer(count)
        header = c.cast(buf, c.POINTER(RenameInfo)).contents
        header.replace, header.root, header.length = False, self.parents[dest], len(text)
        c.memmove(c.addressof(buf) + RenameInfo.filename.offset, text, len(text))
        assert count >= c.sizeof(RenameInfo)
        # Use the documented native FileRenameInformation class with retained
        # RootDirectory. The Win32 FileRenameInfo wrapper returned error 87
        # on the initial equivalent fixture; no absolute-path fallback.
        result = IOStatus()
        status = self.api.ntset(h, c.byref(result), c.byref(buf), count, 10) & 0xffffffff
        if status != 0:
            # Collision must be established explicitly. Unknown native failure
            # is a failed positive gate, not a successful safety certificate.
            assert self.confirm_attachment(source, source_name, h, before, payload) == before
            self.check_markers()
            self.check_namespace()
            if not target_is_occupied:
                self.absent(dest, dest_name)
            print(f"PASS: refused rename {status:08x}; exact complete namespace, all original and outside markers unchanged", flush=True)
            if status != NAME_COLLISION or not target_is_occupied:
                raise Refused(f"native relative no-replace rename (occupied={target_is_occupied}): {status:08x}")
            return False
        after = self.confirm_attachment(dest, dest_name, h, before, payload)
        self.absent(source, source_name)
        assert after.identity == before.identity and after.links == 1
        return True

    def check_namespace(self):
        for folder in (self.base, self.source, self.stage, self.outside):
            ident, inventory, pages = read_directory(self.n, self.parents[folder])
            assert ident == self.directory_ids[folder] and pages > 0
            if folder == self.base:
                expected = {p.name.encode("utf-16-le"): self.directory_ids[p] for p in
                            (self.source, self.stage, self.outside)}
            else:
                expected = {p.name.encode("utf-16-le"): f[0] for p, f in self.files.items() if p.parent == folder}
            assert {name: val[0] for name, val in inventory.items()} == expected

    def check_markers(self, exclude=()):
        # Files in the expected stage/source namespace are read relatively.
        # No path-based authority is inferred from this independent oracle.
        for path, (ident, payload) in self.files.items():
            if path in exclude:
                continue
            h = self.api.attach(self.parents[path.parent], path.name, READ, 7, FILE)
            try:
                actual = self.api.metadata(h)
                assert actual.identity == ident and not actual.pending
                assert self.api.bytes(h, actual.size) == payload
            finally:
                self.api.close(h)


def expect_refused(api, fn, reason):
    try:
        h = fn()
    except Refused as exc:
        assert reason in str(exc), (reason, str(exc))
    else:
        # No mutation if a refusal unexpectedly succeeds.
        api.close(h)
        raise AssertionError(f"required refusal was not observed: {reason}")


def run():
    if len(sys.argv) != 1 or not __debug__ or os.name != "nt" or c.sizeof(c.c_void_p) != 8:
        raise RuntimeError("unoptimized GitHub-hosted Windows x64 NTFS fixture only; no arguments")
    n = Native()
    temp = hosted_root(n)
    exe = (temp / "slay-exact-names.exe").resolve(strict=True)
    base = private_root(temp)
    api = API(n, user_sid())
    with ExitStack() as stack:
        f = Fixture(api, base, stack)
        for name in MUTABLE:
            f.create(f.source, name, f.payload[name])
        f.create(f.source, "source-marker.bin", b"source preserved")
        f.create(f.stage, "stage-marker.bin", b"stage preserved")
        f.create(f.stage, "already-there.bin", b"occupied staging name")
        f.create(f.outside, "outside-marker.bin", b"outside preserved")
        # All strict source/stage/outside descriptors and retained ancestor
        # attachments must pass the *existing separate Blood observer* first.
        for folder in (f.source, f.stage, f.outside):
            baseline = chain_baseline(exe, n, base, [folder])
            observed = private_chain(exe, n, base, baseline)
            assert observed[0] == "chain:1"
            independently_compare_tree(observed[1:], n, folder, [],
                                       [p for p in f.files if p.parent == folder])
        print("PASS: separate native Blood strict fixture chain/file census before mutation tests", flush=True)

        # Serial, generated marker swap before any mutation-capable acquisition.
        stale = f.source / "stale.bin"
        old_id = f.files[stale][0]
        h = n.handle(stale)
        try:
            old = api.metadata(h)
        finally:
            api.close(h)
        saved = f.source / "stale-saved.bin"
        stale.rename(saved)
        f.files[saved] = f.files.pop(stale)
        f.create(f.source, stale.name, f.payload["stale.bin"])
        assert f.files[saved][0] == old_id != f.files[stale][0]
        alias = f.outside / "outside-alias.bin"
        linked = f.source / "linked.bin"
        os.link(linked, alias)
        f.files[alias] = f.files[linked]
        f.hold()

        expect_refused(api, lambda: f.acquire(f.source, stale.name, old, f.payload[stale.name]),
                       "stale object identity")
        expect_refused(api, lambda: f.acquire(f.source, linked.name, f.snapshot(linked), f.payload[linked.name]),
                       "single-link")
        f.check_markers()
        print("PASS: stale identity and extra external link refused; old, replacement, alias and all markers intact", flush=True)

        rollback = f.source / "rollback.bin"
        original = f.snapshot(rollback)
        existing = api.attach(f.parents[f.source], rollback.name, READ, SHARE_READ, FILE)
        try:
            expect_refused(api, lambda: f.acquire(f.source, rollback.name, original, f.payload[rollback.name]),
                           f"{SHARING_VIOLATION:08x}")
        finally:
            api.close(existing)
        f.check_markers()
        print("PASS: existing deny-delete reader refuses mutation-capable acquisition", flush=True)

        h = f.acquire(f.source, rollback.name, original, f.payload[rollback.name])
        try:
            for access in (READ | DELETE, READ | ADD_FILE):
                # ADD_FILE aliases WRITE_DATA for an ordinary file; request
                # competing write authority but never actually write.
                status, competing = api.open_relative(f.parents[f.source], rollback.name,
                                                      access, 7, FILE)
                if competing:
                    api.close(competing)
                assert status == SHARING_VIOLATION and competing is None
            print("PASS: retained mutation handle denies second delete/write open", flush=True)
            # Diagnose whether the earlier native sharing refusal is specific
            # to an occupied destination by testing a vacant name first;
            # retain the identical access/share/descriptor/identity gates.
            assert f.rename(h, f.source, rollback.name, f.stage, rollback.name,
                            original, f.payload[rollback.name])
            stage_file = f.stage / rollback.name
            f.files[stage_file] = f.files.pop(rollback)
            f.check_markers()
            assert f.rename(h, f.stage, stage_file.name, f.source, rollback.name,
                            original, f.payload[rollback.name])
            f.files[rollback] = f.files.pop(stage_file)
            f.check_markers()
            f.check_namespace()
            assert not f.rename(h, f.source, rollback.name, f.stage, "already-there.bin",
                                original, f.payload[rollback.name])
            f.check_markers()
            f.check_namespace()
            print("PASS: occupied staging name refuses; current source and occupied marker intact", flush=True)
        finally:
            api.close(h)
        f.check_markers()
        print("PASS: no-overwrite relative stage and vacant-name rollback retained exact identity, one link and bytes", flush=True)

        occupied = f.source / "occupied-rollback.bin"
        before = f.snapshot(occupied)
        h = f.acquire(f.source, occupied.name, before, f.payload[occupied.name])
        try:
            assert f.rename(h, f.source, occupied.name, f.stage, occupied.name, before, f.payload[occupied.name])
            staged = f.stage / occupied.name
            f.files[staged] = f.files.pop(occupied)
            f.create(f.source, occupied.name, b"new occupied original, do not overwrite")
            assert f.files[occupied][0] != before.identity
            assert not f.rename(h, f.stage, staged.name, f.source, occupied.name, before, f.payload[occupied.name])
        finally:
            api.close(h)
        f.check_markers()
        print("PASS: occupied original blocks rollback; staged original and new marker both preserved", flush=True)

        # Only this independently generated sacrificial ordinary leaf can be
        # marked for deletion, and only after all prior gates succeeded.
        sacrifice = f.source / SACRIFICE
        before = f.snapshot(sacrifice)
        h = f.acquire(f.source, SACRIFICE, before, f.payload[SACRIFICE])
        try:
            assert f.rename(h, f.source, SACRIFICE, f.stage, SACRIFICE, before, f.payload[SACRIFICE])
            staged = f.stage / SACRIFICE
            f.files[staged] = f.files.pop(sacrifice)
            f.check_markers()
            exact = f.confirm_attachment(f.stage, SACRIFICE, h, before, f.payload[SACRIFICE])
            assert exact.identity == before.identity and exact.links == 1
            flag = w.BOOL(True)
            if not api.set_info(h, 4, c.byref(flag), c.sizeof(flag)):
                raise c.WinError(c.get_last_error())
            # No query, path operation or other use of a pending-delete handle.
        finally:
            api.close(h)
        f.absent(f.stage, SACRIFICE)
        f.absent(f.source, SACRIFICE)
        f.files.pop(staged)
        f.check_markers()
        f.check_parents()
        print("PASS: only staged generated single-link sacrificial leaf disposed by its retained handle", flush=True)
    # After releasing handles, independently compare complete expected names,
    # all identities/bytes and exact link counts. No recursive fixture cleanup.
    for folder in (f.source, f.stage, f.outside):
        assert set(folder.iterdir()) == {p for p in f.files if p.parent == folder}
    for path, (ident, payload) in f.files.items():
        assert n.identity(path) == ident and path.read_bytes() == payload
        assert path.stat().st_nlink == (2 if path in (linked, alias) else 1)
    for directory, ident in f.directory_ids.items():
        assert n.identity(directory) == ident
    assert set(base.iterdir()) == {f.source, f.stage, f.outside}
    print("PASS: final exact namespace, retained ancestor IDs, all non-sacrificial bytes and link counts", flush=True)
    print("NOT CERTIFIED: arbitrary user paths, same-user competitors, directory mutation, crash durability, product removal")


if __name__ == "__main__":
    run()
