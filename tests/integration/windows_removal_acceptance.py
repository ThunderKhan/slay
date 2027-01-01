"""Windows product removal acceptance gates, ONLY in a new hosted NTFS fixture.

No backend hooks, no user-tree paths. Select the explicit release policy; a
read-only pass is never a pass of either native deletion capability.
"""
import argparse
import ctypes as c
from ctypes import wintypes as w
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading

PROFILES = {
    "readonly": (False, False),
    "guarded-basic": (True, False),
    "guarded-links": (True, True),
    # Practical trusted-account pathname policy, not a staged-removal verdict.
    "practical": (True, True),
}
REPARSE = 0x400
READONLY = 1
BAD_HANDLE = c.c_void_p(-1).value
TIMEOUT = 30


class Native:
    def __init__(self):
        self.k = c.WinDLL("kernel32", use_last_error=True)
        self.open = self.bind("CreateFileW", [w.LPCWSTR, w.DWORD, w.DWORD,
                          c.c_void_p, w.DWORD, w.DWORD, w.HANDLE], w.HANDLE)
        self.close = self.bind("CloseHandle", [w.HANDLE], w.BOOL)
        self.info = self.bind("GetFileInformationByHandleEx", [w.HANDLE, c.c_int,
                              c.c_void_p, w.DWORD], w.BOOL)
        self.drive_type = self.bind("GetDriveTypeW", [w.LPCWSTR], w.UINT)
        self.volume = self.bind("GetVolumeInformationW", [w.LPCWSTR, w.LPWSTR,
                           w.DWORD, c.POINTER(w.DWORD), c.POINTER(w.DWORD),
                           c.POINTER(w.DWORD), w.LPWSTR, w.DWORD], w.BOOL)

    def bind(self, name, args, result):
        f = getattr(self.k, name)
        f.argtypes, f.restype = args, result
        return f

    def handle(self, path, access=0x80, share=7):
        h = self.open(str(path), access, share, None, 3, 0x02200000, None)
        if h in (None, BAD_HANDLE):
            raise c.WinError(c.get_last_error())
        return h

    def identity(self, path):
        h = self.handle(path)
        try:
            # FILE_ID_INFO = volume serial (u64) plus FILE_ID_128 (16 bytes).
            buf = (c.c_uint64 * 3)()
            if not self.info(h, 18, c.byref(buf), 24):
                raise c.WinError(c.get_last_error())
            value = bytes(buf)
            assert any(value[8:]), "zero file identity"
            return value
        finally:
            assert self.close(h)


def hosted_root(native):
    # Avoid running a destructive acceptance gate on a user's computer or on
    # a self-hosted runner. The only mutable root is allocated by us below.
    assert os.name == "nt", "native Windows required"
    assert os.getenv("GITHUB_ACTIONS") == "true"
    assert os.getenv("RUNNER_OS") == "Windows"
    assert os.getenv("RUNNER_ENVIRONMENT") == "github-hosted"
    temp = Path(os.environ["RUNNER_TEMP"])
    assert temp.is_absolute() and re.fullmatch(r"[A-Za-z]:\\", temp.anchor)
    assert temp != Path(temp.anchor) and ".." not in temp.parts
    cur = Path(temp.anchor)
    for part in temp.parts[1:]:
        cur /= part
        info = cur.lstat()
        assert stat.S_ISDIR(info.st_mode) and not info.st_file_attributes & REPARSE
    assert native.drive_type(temp.anchor) == 3, "fixed local volume required"
    fs = c.create_unicode_buffer(64)
    serial, max_name, flags = w.DWORD(), w.DWORD(), w.DWORD()
    assert native.volume(temp.anchor, None, 0, c.byref(serial), c.byref(max_name),
                         c.byref(flags), fs, len(fs)), c.WinError(c.get_last_error())
    assert fs.value.upper() == "NTFS", fs.value
    return temp


def exists(path):
    return os.path.lexists(path)


def attrs(path):
    return path.lstat().st_file_attributes


def assert_no_stage(parent):
    assert not list(parent.glob(".slay-*")), "unexpected quarantine in fixture"


def names(path):
    return {entry.name for entry in path.iterdir()}


class Suite:
    def __init__(self, exe, base, native, profile):
        self.exe, self.base, self.native = exe, base, native
        self.ordinary, self.name_only = PROFILES[profile]
        self.profile = profile
        # Keep user configuration, GitHub runner defaults and ANSI outside
        # the result contract. Every process starts from a disposable cwd/home.
        home = base / "isolated-home"
        home.mkdir()
        self.env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                        NO_COLOR="1")
        self.volume = native.identity(base)[:8]

    def marker(self, path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return self.capture(path)

    def capture(self, path):
        assert not attrs(path) & REPARSE
        ident = self.native.identity(path)
        assert ident[:8] == self.volume
        return ident, path.read_bytes()

    def preserved(self, path, expected):
        assert self.capture(path) == expected, f"fixture marker changed: {path.name}"

    def fixture(self, name):
        case = self.base / name
        root = case / "workspace"
        target = root / "café project" / "node_modules"
        marker = target / "nested" / "keep.bin"
        outside = case / "outside" / "node_modules" / "outside.bin"
        inside = self.marker(marker, b"inside\x00\xff")
        out = self.marker(outside, b"outside\x00\xfe")
        return case, root, target, marker, inside, outside, out

    def cmd(self, root, *flags):
        return [str(self.exe), "-d", str(root), "-t", "node_modules",
                "--no-stats", *flags]

    def run(self, case, argv, data=None):
        result = subprocess.run(argv, cwd=case, env=self.env, input=data,
                                capture_output=True, timeout=TIMEOUT)
        assert b"\x1b" not in result.stdout and b"\x1b" not in result.stderr
        return result

    def rows(self, case, root, mode, *, deletion=None, preview=False):
        flags = [mode] + (["-D", "-y"] if deletion is not None else [])
        if preview:
            flags.append("--dry-run")
        result = self.run(case, self.cmd(root, *flags))
        if mode == "--json":
            payload = json.loads(result.stdout)
            rows = payload["results"]
            assert payload["meta"]["resultsCount"] == len(rows)
        else:
            rows = [json.loads(line)["result"] for line in result.stdout.splitlines()]
        assert len(rows) == 1, rows
        if deletion is not None:
            assert result.returncode == (0 if deletion else 1), result
            assert rows[0]["deletion"]["success"] is deletion, rows
            if not deletion:
                assert rows[0]["deletion"]["error"], rows
        else:
            assert result.returncode == 0 and "deletion" not in rows[0], result
        return rows[0]

    def exact_scan(self, case, root, target):
        expected = self.native.identity(target)
        for spelling in (root, root.as_posix()):
            for mode in ("--json", "--json-stream"):
                row = self.rows(case, spelling, mode)
                actual = Path(row["path"])
                assert actual == target
                assert self.native.identity(actual) == expected
                assert row["riskAnalysis"]["isSensitive"] is False
        return expected

    def internal(self, case, path, success):
        result = self.run(case, [str(self.exe), "--internal-v1", "remove", str(path)])
        assert json.loads(result.stdout) is success, result
        # Internal boolean contract may use zero for a refused operation.
        if success:
            assert result.returncode == 0, result
        return result

    def confirm(self, case, root, *, answer, after_prompt=lambda: None):
        # Wait for the genuine batch prompt. This synchronizes fixture races
        # AFTER scan identity capture without sleeps or product debug hooks.
        argv = self.cmd(root, "-D")
        proc = subprocess.Popen(argv, cwd=case, env=self.env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = bytearray(), bytearray()
        prompt = threading.Event()
        errors = []

        def collect(stream, sink, watch=False):
            try:
                while chunk := stream.read1(4096):
                    sink.extend(chunk)
                    if watch and b"[y/N]" in sink:
                        prompt.set()
                    if len(sink) > 1_000_000:
                        raise AssertionError("unbounded fixture output")
            except Exception as exc:
                errors.append(exc)

        out = threading.Thread(target=collect, args=(proc.stdout, stdout, True), daemon=True)
        err = threading.Thread(target=collect, args=(proc.stderr, stderr), daemon=True)
        out.start()
        err.start()
        try:
            assert prompt.wait(10) and proc.poll() is None, (bytes(stdout), bytes(stderr))
            action = after_prompt()
            chosen = answer if action is not False else b"n\n"
            proc.stdin.write(chosen)
            proc.stdin.close()
            rc = proc.wait(timeout=TIMEOUT)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5)
            out.join(5)
            err.join(5)
            proc.stdout.close()
            proc.stderr.close()
        assert not errors and not out.is_alive() and not err.is_alive(), errors
        return rc, bytes(stdout), bytes(stderr), action

    def ordinary_routes(self):
        case, root, target, marker, inside, outside, out = self.fixture("ordinary")
        self.exact_scan(case, root, target)
        for mode in ("--json", "--json-stream"):
            self.rows(case, root, mode, deletion=self.ordinary, preview=True)
            self.preserved(marker, inside)
            self.preserved(outside, out)
            assert_no_stage(target.parent)

        # Machine-mode destructive requests without -y are invalid at the
        # parser, even if stdin contains consent. No result stream is emitted.
        for mode in ("--json", "--json-stream"):
            result = self.run(case, self.cmd(root, mode, "-D"), b"yes\n")
            assert result.returncode == 1 and not result.stdout.strip(), result
            error = json.loads(result.stderr)
            assert set(error) == {"version", "error", "message", "timestamp"}, error
            assert error["version"] == 1 and error["error"] is True and "Add -y" in error["message"], result
            assert isinstance(error["timestamp"], int) and error["timestamp"] > 0, error
            self.preserved(marker, inside)
            self.preserved(outside, out)
            assert_no_stage(target.parent)
        rc, stdout, _, _ = self.confirm(case, root, answer=b"n\n")
        assert rc == 0 and b"Cancelled" in stdout
        self.preserved(marker, inside)
        eof = self.run(case, self.cmd(root, "-D"), b"")
        assert eof.returncode == 0 and b"Cancelled" in eof.stdout, eof
        self.preserved(marker, inside)
        assert_no_stage(target.parent)

        rc, stdout, stderr, _ = self.confirm(case, root, answer=b"y\n")
        assert rc == (0 if self.ordinary else 1), (stdout, stderr)
        if self.ordinary:
            assert not exists(target) and b"Deleted" in stdout
        else:
            self.preserved(marker, inside)
            assert b"Failed" in stderr
        assert_no_stage(target.parent)
        assert names(target.parent) == (set() if self.ordinary else {target.name})
        self.preserved(outside, out)

        for mode in ("--json", "--json-stream"):
            case, root, target, marker, inside, outside, out = self.fixture("actual-" + mode[2:])
            self.rows(case, root, mode, deletion=self.ordinary)
            if self.ordinary:
                assert not exists(target)
            else:
                self.preserved(marker, inside)
            assert_no_stage(target.parent)
            assert names(target.parent) == (set() if self.ordinary else {target.name})
            self.preserved(outside, out)

        case, root, target, marker, inside, outside, out = self.fixture("adapter")
        self.internal(case, target, self.ordinary)
        if self.ordinary:
            assert not exists(target)
            self.internal(case, target, True)  # successful absent-path no-op
        else:
            self.preserved(marker, inside)
        leaf = case / "single.txt"
        leaf_id = self.marker(leaf, b"single explicit file")
        self.internal(case, leaf, self.ordinary)
        if self.ordinary:
            assert not exists(leaf)
        else:
            self.preserved(leaf, leaf_id)
        self.preserved(outside, out)
        assert_no_stage(target.parent)
        assert names(target.parent) == (set() if self.ordinary else {target.name})
        assert_no_stage(case)
        print("PASS ordinary scan, preview, CLI confirmation, JSON/NDJSON, direct API policy")

    def stale_confirmation(self, level):
        case, root, target, marker, inside, outside, out = self.fixture("stale-" + level)
        old_target_id = self.exact_scan(case, root, target)
        original = {"target": target, "ancestor": target.parent, "root": root}[level]
        saved = original.with_name(original.name + "-saved")
        relative_marker = marker.relative_to(original)
        relative_target = target.relative_to(original)
        # Prove this self-created path was eligible for a DELETE-capable
        # metadata open *before* scan/confirmation (no mutation).
        permitted = self.native.handle(original, access=0x00010080)
        assert self.native.close(permitted)

        def replace():
            try:
                original.rename(saved)
            except OSError as exc:
                # A retained no-delete handle can prevent a swap. It is
                # alternative protection, not proof of a successful race.
                if getattr(exc, "winerror", None) not in (5, 32, 33):
                    raise
                assert not exists(saved)
                # A native deny-delete sharing violation is an observable
                # alternative protection, not proof of stale-ID rejection.
                try:
                    probe = self.native.handle(original, access=0x00010080)
                except OSError as blocked:
                    assert blocked.winerror == 32, blocked
                else:
                    assert self.native.close(probe)
                    raise AssertionError("swap blocked without proven deny-delete anchor")
                return False
            new_id = self.marker(marker, b"replacement")
            assert self.native.identity(target) != old_target_id
            return new_id

        rc, stdout, stderr, action = self.confirm(case, root, answer=b"y\n", after_prompt=replace)
        if action is False:
            assert rc == 0 and b"Cancelled" in stdout
            self.preserved(marker, inside)
            assert self.native.identity(target) == old_target_id
            print(f"PASS {level} deny-delete anchor kept name attached; stale swap not exercised")
        else:
            assert rc != 0 and b"Failed" in stderr, (rc, stdout, stderr)
            self.preserved(saved / relative_marker, inside)
            self.preserved(marker, action)
            assert self.native.identity(saved / relative_target) == old_target_id
            assert_no_stage((saved / relative_target).parent)
            print(f"PASS stale {level} replacement after scan refused")
        self.preserved(outside, out)
        assert_no_stage(target.parent)

    def create_junction(self, link, target):
        # Fixed PowerShell code; paths are data via env, both self-created.
        script = ("$ErrorActionPreference='Stop'; "
                  "New-Item -ItemType Junction -Path $env:SLAY_TEST_LINK "
                  "-Target $env:SLAY_TEST_TARGET | Out-Null")
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                       env=dict(self.env, SLAY_TEST_LINK=str(link), SLAY_TEST_TARGET=str(target)),
                       check=True, timeout=20)
        assert attrs(link) & REPARSE

    def link_object(self, kind, alias, referent):
        if kind == "hardlink":
            os.link(referent, alias)
            assert self.native.identity(alias) == self.native.identity(referent)
        elif kind == "junction":
            self.create_junction(alias, referent)
        else:
            try:
                alias.symlink_to(referent, target_is_directory=kind == "dir-symlink")
            except OSError as exc:
                if getattr(exc, "winerror", None) not in (5, 1314, 50):
                    raise
                if self.name_only:
                    raise AssertionError("required name-only symlink fixture unavailable") from exc
                print(f"UNVERIFIED {kind} creation: privilege/filesystem restriction")
                return False
            assert attrs(alias) & REPARSE
        return True

    def links(self):
        for kind in ("hardlink", "file-symlink", "dir-symlink", "junction", "dangling"):
            for nested in (False, True):
                name = kind + ("-nested" if nested else "-direct")
                case, root, target, marker, inside, outside, out = self.fixture(name)
                alias = target / "alias" if nested else root / "alias"
                referent = (outside.parent if kind in ("dir-symlink", "junction")
                            else case / "absent" if kind == "dangling" else outside)
                if not self.link_object(kind, alias, referent):
                    continue
                aid = self.native.identity(alias)
                links_before = outside.stat().st_nlink
                if nested:
                    self.rows(case, root, "--json", deletion=self.name_only)
                    if self.name_only:
                        assert not exists(target)
                    else:
                        self.preserved(marker, inside)
                        assert self.native.identity(alias) == aid
                else:
                    self.internal(case, alias, self.name_only)
                    if not self.name_only:
                        assert self.native.identity(alias) == aid
                    self.preserved(marker, inside)
                assert exists(alias) is (not self.name_only)
                self.preserved(outside, out)
                if kind == "hardlink":
                    assert outside.stat().st_nlink == links_before - int(self.name_only)
                if kind == "dangling":
                    assert not exists(referent)
                assert_no_stage(target.parent)
                assert_no_stage(root)
                assert names(target.parent) == (set() if nested and self.name_only else {target.name})
                print("PASS", name, "name-only removal" if self.name_only else "refused")

    def scope(self):
        case, root, target, marker, inside, outside, out = self.fixture("scope")
        shortcut = root / "shortcut"
        # Traversal link and direct API ancestor link cannot authorize removal
        # of the target's node_modules even though it's inside our test sandbox.
        self.create_junction(shortcut, outside.parent.parent)
        self.exact_scan(case, root, target)
        for mode in ("--json", "--json-stream"):
            result = self.run(case, self.cmd(shortcut, mode, "-D", "-y"))
            assert result.returncode != 0 and not result.stdout.strip(), result
            assert json.loads(result.stderr)["error"], result
        self.internal(case, shortcut / "node_modules", False)
        self.preserved(marker, inside)
        self.preserved(outside, out)
        assert attrs(shortcut) & REPARSE
        assert_no_stage(outside.parent.parent)
        print("PASS root/ancestor junction refused; scoped and outside markers intact")

    def recovery_probe(self, probe):
        """Optional test-only driver contract, never injected in shipped CLI.

        The driver must be built from the exact candidate's guard code using
        only a deterministic test cancellation boundary. It is launched on
        our fresh NTFS fixture, not on any user-selected path. A driver that
        hasn't been built/run is not evidence of product recovery.
        """
        for stop_after in (0, 1):
            case, root, target, marker, inside, outside, out = self.fixture(f"recovery-{stop_after}")
            second = target / "nested" / "second.bin"
            second_id = self.marker(second, b"second recovery marker")
            target_id = self.native.identity(target)
            result = subprocess.run(
                [str(probe)], cwd=case, env=dict(self.env,
                    SLAY_TEST_FIXTURE=str(case), SLAY_TEST_ROOT=str(root),
                    SLAY_TEST_TARGET=str(target), SLAY_TEST_CANCEL_AFTER=str(stop_after)),
                capture_output=True, timeout=TIMEOUT,
            )
            assert result.returncode == 0, result
            report = json.loads(result.stdout)
            assert report["success"] is False and report["cancelled"] is True, report
            assert report["removedLeaves"] == stop_after, report
            stage = Path(report["recoveryPath"])
            # Never open an unvalidated path from test output.
            assert stage.is_absolute() and stage.parent == target.parent
            assert stage.name.startswith(".slay-") and ".." not in stage.parts
            assert not attrs(stage) & REPARSE and stage.is_dir()
            held = Path(report["stagedTarget"])
            assert held.parent == stage and held.name in ("item", "pending")
            assert not attrs(held) & REPARSE and held.is_dir()
            assert not attrs(held / "nested") & REPARSE and (held / "nested").is_dir()
            assert self.native.identity(held) == target_id
            assert not exists(target)
            kept = 0
            for old, expected in ((marker, inside), (second, second_id)):
                item = held / old.relative_to(target)
                if exists(item):
                    self.preserved(item, expected)
                    kept += 1
            assert kept == 2 - stop_after
            self.preserved(outside, out)
            assert names(target.parent) == {stage.name}
            print("PASS deterministic post-quarantine interruption", stop_after)

    def practical_policy(self):
        """Additional practical-mode controls, using only known generated paths."""
        case, root, target, marker, inside, outside, out = self.fixture("two-inside-aliases")
        one, two = target / "nested" / "first-alias", target / "nested" / "second-alias"
        os.link(outside, one)
        os.link(outside, two)
        assert self.native.identity(one) == self.native.identity(two) == out[0]
        assert outside.stat().st_nlink == 3
        target_id = self.native.identity(target)
        self.rows(case, root, "--json", deletion=True, preview=True)
        assert self.native.identity(target) == target_id and outside.stat().st_nlink == 3
        self.preserved(marker, inside)
        self.preserved(one, out)
        self.preserved(two, out)
        self.rows(case, root, "--json", deletion=True)
        assert not exists(target) and not exists(one) and not exists(two)
        self.preserved(outside, out)
        assert outside.stat().st_nlink == 1
        assert_no_stage(target.parent)
        print("PASS practical two internal hardlink names removed; outside identity, bytes and final link count preserved")

        case, root, target, marker, inside, outside, out = self.fixture("protected-home")
        old = self.env
        try:
            self.env = dict(old, HOME=str(target), USERPROFILE=str(target))
            target_id = self.native.identity(target)
            for preview in (True, False):
                self.rows(case, root, "--json", deletion=False, preview=preview)
                self.preserved(marker, inside)
                self.preserved(outside, out)
                assert self.native.identity(target) == target_id
                assert_no_stage(target.parent)
            self.internal(case, target, False)
            self.preserved(marker, inside)
            self.preserved(outside, out)
            assert self.native.identity(target) == target_id
        finally:
            self.env = old
        print("PASS practical generated home root refused in preview, live and explicit API")

        case, root, target, marker, inside, outside, out = self.fixture("reserved-descendant")
        recovery = target / (".slay-" + "1" * 32)
        keep = recovery / "keep.bin"
        rec = self.marker(keep, b"reserved recovery marker")
        target_id = self.native.identity(target)
        for preview in (True, False):
            self.rows(case, root, "--json", deletion=False, preview=preview)
            self.preserved(marker, inside)
            self.preserved(keep, rec)
            self.preserved(outside, out)
            assert self.native.identity(target) == target_id
            assert_no_stage(target.parent)
        self.internal(case, target, False)
        self.internal(case, recovery, False)
        self.preserved(marker, inside)
        self.preserved(keep, rec)
        self.preserved(outside, out)
        assert self.native.identity(target) == target_id
        assert names(target) == {"nested", recovery.name}
        assert names(target.parent) == {target.name}
        print("PASS practical reserved recovery descendant and direct request refuse before mutation")

        case, root, target, marker, inside, outside, out = self.fixture("verified-absence")
        absent = root / "uncreated" / "file.bin"
        assert not exists(absent.parent)
        self.internal(case, absent, True)
        assert not exists(absent.parent)
        self.preserved(marker, inside)
        self.preserved(outside, out)
        # A file instead of an ancestor is not an ordinary missing directory.
        file = root / "not-a-directory"
        file_id = self.marker(file, b"keep ordinary file ancestor")
        self.internal(case, file / "absent.bin", False)
        self.preserved(file, file_id)
        self.preserved(marker, inside)
        self.preserved(outside, out)
        print("PASS practical confirmed absent path no-op, non-directory ancestor refusal")

    def practical_partial(self):
        """Test-only final-root error after real child unlink; not kernel fault coverage."""
        case, root, target, marker, inside, outside, out = self.fixture("partial-injection")
        companion = target.parent / "companion.bin"
        companion_id = self.marker(companion, b"unselected companion")
        target_id = self.native.identity(target)
        parent_id = self.native.identity(target.parent)
        nested_id = self.native.identity(marker.parent)
        assert names(target) == {"nested"} and names(marker.parent) == {marker.name}
        # Compile an isolated copy of the exact checkout. One test-only seam
        # replaces the final name operation for this exact generated target;
        # all real production entries and the product binary remain untouched.
        source = Path(__file__).resolve().parents[2]
        copied = case / "test-source"
        copied.mkdir()
        for item in sorted(source.glob("*.blood")):
            shutil.copyfile(item, copied / item.name)
        shutil.copyfile(source / "package.lock", copied / "package.lock")
        module = copied / "removal_win.blood"
        original = module.read_text(encoding="utf-8")
        old = ('        let ok = if stamp.directory { WinPathRemoval.remove_directory(wide.view_of()) }\n'
               '            else { WinPathRemoval.delete_file(wide.view_of()) }\n'
               '        if ok == 0 {\n'
               '            let error = WinPathRemoval.error()\n')
        literal = str(target)
        assert target.is_absolute() and target.is_relative_to(self.base)
        assert '"#' not in literal and not any(ord(ch) < 32 for ch in literal)
        new = (f'        let injected = index == 0 && count == 3 && stamp.directory && stamp.tag == 0 && item.path == r#"{literal}"#\n'
               '        let ok = if injected { 0 } else if stamp.directory { WinPathRemoval.remove_directory(wide.view_of()) }\n'
               '            else { WinPathRemoval.delete_file(wide.view_of()) }\n'
               '        if ok == 0 {\n'
               '            let error = if injected { 5 } else { WinPathRemoval.error() }\n')
        assert original.count(old) == 1, "exact Windows operation seam changed"
        module.write_text(original.replace(old, new), encoding="utf-8", newline="\n")
        probe = case / "partial-test-only.exe"
        assert not exists(probe) and probe != self.exe
        subprocess.run(["blood", "build", "--frozen", "-o", str(probe)],
                       cwd=copied, check=True, timeout=180)
        assert probe.is_file()
        argv = [str(probe), "-d", str(root), "-t", "node_modules", "--no-stats",
                "--json", "-D", "-y"]
        preview = self.run(case, [*argv, "--dry-run"])
        assert preview.returncode == 0, preview
        rows = json.loads(preview.stdout)["results"]
        assert len(rows) == 1 and Path(rows[0]["path"]) == target
        assert rows[0]["deletion"]["success"] is True
        assert self.native.identity(target) == target_id
        assert self.native.identity(marker.parent) == nested_id
        self.preserved(marker, inside)
        self.preserved(outside, out)
        self.preserved(companion, companion_id)
        result = self.run(case, argv)
        assert result.returncode == 1, result
        rows = json.loads(result.stdout)["results"]
        assert len(rows) == 1 and Path(rows[0]["path"]) == target
        assert rows[0]["deletion"]["success"] is False and rows[0]["deletion"]["error"], rows
        assert result.stderr.count(b"Windows removal stopped; it may be partial.") == 1, result
        assert b"native name removal failed (Windows error 5)" in result.stderr, result
        assert self.native.identity(target) == target_id and names(target) == set()
        assert not exists(marker) and not exists(marker.parent)
        assert self.native.identity(target.parent) == parent_id
        assert names(target.parent) == {target.name, companion.name}
        self.preserved(companion, companion_id)
        self.preserved(outside, out)
        assert_no_stage(target.parent)
        assert (source / "removal_win.blood").read_text(encoding="utf-8") == original
        print("PASS practical injected final-root failure after real child cleanup; false machine result, partial warning, root and outside/companion preserved; no stage or retry (test-only error injection, not native kernel interruption)")

    def practical_protected_env(self):
        """Unknown protected namespaces must refuse even a generated ordinary target."""
        case, root, target, marker, inside, outside, out = self.fixture("unknown-protected-env")
        old = self.env
        target_id = self.native.identity(target)
        try:
            # A Windows child may use USERPROFILE without HOME, or vice versa.
            # Keep the actual SystemRoot and disposable account root for positives.
            for missing in ({"home"}, {"userprofile"}):
                self.env = {k: v for k, v in old.items() if k.casefold() not in missing}
                self.rows(case, root, "--json", deletion=True, preview=True)
                self.preserved(marker, inside)
                self.preserved(outside, out)
                assert self.native.identity(target) == target_id
            for missing in ({"home", "userprofile"}, {"systemroot"}):
                self.env = {k: v for k, v in old.items() if k.casefold() not in missing}
                for preview in (True, False):
                    self.rows(case, root, "--json", deletion=False, preview=preview)
                    self.preserved(marker, inside)
                    self.preserved(outside, out)
                    assert self.native.identity(target) == target_id
                    assert_no_stage(target.parent)
                self.internal(case, target, False)
                self.preserved(marker, inside)
                self.preserved(outside, out)
                assert self.native.identity(target) == target_id
                assert names(target) == {"nested"}
                assert names(target.parent) == {target.name}
        finally:
            self.env = old
        print("PASS practical unknown home/system namespace refused; either known home variable works")

    def practical_short_home(self):
        """Do not create short names or change volume settings; query a generated one."""
        case, root, target, marker, inside, outside, out = self.fixture("short-home")
        get_short = self.native.bind("GetShortPathNameW", [w.LPCWSTR, w.LPWSTR, w.DWORD], w.DWORD)
        short = c.create_unicode_buffer(32768)
        used = get_short(str(target), short, len(short))
        if not used or used >= len(short):
            print("UNVERIFIED generated 8.3 alias query unavailable; no short names created")
            return
        alias = Path(short.value)
        if str(alias).casefold() == str(target).casefold():
            print("UNVERIFIED generated target has no 8.3 alias on hosted volume; no settings changed")
            return
        assert alias.is_absolute()
        target_id = self.native.identity(target)
        assert self.native.identity(alias) == target_id, "short alias is not the generated target"
        old = self.env
        try:
            self.env = dict(old, HOME=str(alias), USERPROFILE=str(alias))
            self.rows(case, root, "--json", deletion=False, preview=True)
            self.preserved(marker, inside)
            self.preserved(outside, out)
            self.internal(case, target, False)
            self.preserved(marker, inside)
            self.preserved(outside, out)
            assert self.native.identity(target) == target_id
            assert_no_stage(target.parent)
        finally:
            self.env = old
        print("PASS practical native 8.3 HOME alias protects the same actual generated target")

    def practical_subst(self):
        """Only a generated alias of this hosted fixture; never map a real path."""
        case, root, target, marker, inside, outside, out = self.fixture("subst-alias")
        get_drives = self.native.bind("GetLogicalDrives", [], w.DWORD)
        occupied = get_drives()
        assert occupied, c.WinError(c.get_last_error())
        letter = next((name for name in "ZYXWVUTSRQP" if not occupied & (1 << (ord(name)-65))), None)
        assert letter is not None, "no unused drive letter for isolated alias fixture"
        drive = letter + ":"
        alias_root = Path(drive + "\\")
        assert not occupied & (1 << (ord(letter)-65))
        subst = Path(os.environ["SystemRoot"]) / "System32" / "subst.exe"
        assert subst.is_file()
        case_id, target_id = self.native.identity(case), self.native.identity(target)
        # No shell or privilege change. Map only our fresh generated fixture.
        subprocess.run([str(subst), drive, str(case)], cwd=case, env=self.env,
                       check=True, capture_output=True, timeout=20)
        old = self.env
        try:
            assert get_drives() & (1 << (ord(letter)-65))
            assert self.native.drive_type(alias_root.anchor) == 3, "expected fixed-drive alias"
            assert self.native.identity(alias_root) == case_id
            alias_scan = alias_root / root.relative_to(case)
            alias_target = alias_root / target.relative_to(case)
            assert self.native.identity(alias_target) == target_id
            # The actual old HOME equals the target in this synthetic tree.
            # If a raw DOS alias bypass ever occurs, only disposable data is
            # affected, and the independent preserved-marker check fails.
            self.env = dict(old, HOME=str(target), USERPROFILE=str(target))
            result = self.run(case, self.cmd(alias_scan, "--json", "-D", "-y", "--dry-run"))
            assert result.returncode != 0, result
            if result.stdout.strip():
                assert all(not row["deletion"]["success"] for row in json.loads(result.stdout)["results"])
            else:
                assert json.loads(result.stderr)["error"], result
            self.internal(case, alias_target, False)
            self.preserved(marker, inside)
            self.preserved(outside, out)
            assert self.native.identity(target) == target_id
            assert_no_stage(target.parent)
            print("PASS practical fixed NTFS SUBST alias refused; generated protected target and sentinels intact")
        finally:
            self.env = old
            # Remove only the mapping we created, never a changed/unrelated
            # mapping or underlying directory. Hosted runner handles cleanup
            # if identity cannot be proven.
            assert self.native.identity(alias_root) == case_id, "mapping changed; do not remove"
            subprocess.run([str(subst), drive, "/D"], cwd=case, env=self.env,
                           check=True, capture_output=True, timeout=20)
            assert not get_drives() & (1 << (ord(letter)-65))
        self.preserved(marker, inside)
        self.preserved(outside, out)

    def locked_readonly(self):
        for kind in ("locked", "readonly"):
            case, root, target, marker, inside, outside, out = self.fixture(kind)
            h = None
            companions = {}
            if self.profile == "practical":
                for name in ("aaa.bin", "zzz.bin"):
                    path = marker.parent / name
                    companions[path] = self.marker(path, name.encode("ascii"))
            target_id = self.native.identity(target)
            nested_id = self.native.identity(marker.parent)

            def unchanged():
                self.preserved(marker, inside)
                self.preserved(outside, out)
                for path, ident in companions.items():
                    self.preserved(path, ident)
                assert self.native.identity(target) == target_id
                assert self.native.identity(marker.parent) == nested_id
                assert names(marker.parent) == {marker.name, *(p.name for p in companions)}
                assert_no_stage(target.parent)

            try:
                if kind == "locked":
                    # Existing read handle refuses sharing WRITE/DELETE.
                    h = self.native.handle(marker, access=0x80000000, share=1)
                else:
                    os.chmod(marker, stat.S_IREAD)
                    assert attrs(marker) & READONLY
                for preview in (True, False):
                    self.rows(case, root, "--json", deletion=False, preview=preview)
                    unchanged()
                self.internal(case, target, False)
                unchanged()
                assert names(target.parent) == {target.name}
                if kind == "readonly":
                    assert attrs(marker) & READONLY
            finally:
                if h is not None:
                    assert self.native.close(h)
                if kind == "readonly" and exists(marker):
                    # Restore only the synthetic fixture's own attribute for cleanup.
                    os.chmod(marker, stat.S_IWRITE | stat.S_IREAD)
            print("PASS", kind, "refused before mutation; markers, companions and attributes preserved")


def main():
    # Safety assertions are part of this fixture runner's containment.
    if not __debug__:
        raise RuntimeError("Do not run this fixture harness with Python -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary", type=Path, nargs="?")
    p.add_argument("--profile", choices=PROFILES, default="readonly",
                   help="explicit expected capability; never autodetect success")
    p.add_argument("--recovery-probe", type=Path,
                   help="separate fixture-only driver from exact candidate; not the product CLI")
    p.add_argument("--list", action="store_true", help="print scopes; no native operations")
    args = p.parse_args()
    if args.list:
        print(json.dumps({k: {"ordinary_removal": v[0], "name_only_links": v[1]}
                          for k, v in PROFILES.items()}, indent=2))
        return
    assert args.binary is not None
    assert os.name == "nt", "native Windows required (not Wine/Linux)"
    native = Native()
    temp = hosted_root(native)
    exe = args.binary.resolve(strict=True)
    assert exe.is_file()
    with tempfile.TemporaryDirectory(prefix="slay-win-removal-acceptance-", dir=temp) as tmp:
        base = Path(tmp)
        assert not attrs(base) & REPARSE and base.parent == temp
        assert native.identity(base)[:8] == native.identity(temp)[:8]
        suite = Suite(exe, base, native, args.profile)
        suite.ordinary_routes()
        for level in ("target", "ancestor", "root"):
            suite.stale_confirmation(level)
        suite.links()
        suite.scope()
        suite.locked_readonly()
        if args.profile == "practical":
            assert args.recovery_probe is None, "practical policy has no private-quarantine recovery claim"
            suite.practical_policy()
            suite.practical_partial()
            suite.practical_protected_env()
            suite.practical_short_home()
            suite.practical_subst()
        elif args.recovery_probe is not None:
            assert suite.ordinary, "recovery probe only applies to an enabled guarded candidate"
            probe = args.recovery_probe.resolve(strict=True)
            assert probe.is_file() and probe != exe
            suite.recovery_probe(probe)
        else:
            print("UNVERIFIED product post-quarantine interruption: no exact-candidate test driver")
    print("PASS Windows fixture acceptance policy:", args.profile)
    if args.profile == "readonly":
        print("NOT a pass of native Windows deletion; only refusal and nonmutation.")
    elif args.profile == "guarded-basic":
        print("NOT full link-name parity; link mutation remains refused.")
    elif args.profile == "practical":
        print("Practical path-based fixture outcomes only. No atomic race, private staging or rollback certification.")


if __name__ == "__main__":
    main()
