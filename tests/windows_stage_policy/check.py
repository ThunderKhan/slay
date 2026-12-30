"""Windows x64 read-only stage policy proof, using only newly created fixtures.

The child receives one borrowed inherited handle, not a path. Do not remove any
tree: hosted-runner cleanup owns the fresh fixture, including its junction.
"""
from contextlib import ExitStack
import csv
import ctypes as C
from ctypes import wintypes as W
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys


def signature(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.argtypes, fn.restype = list(args), result
    return fn


def main(exe):
    if os.name != "nt" or C.sizeof(C.c_void_p) != 8:
        raise RuntimeError("requires native Windows x64")
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise RuntimeError("run only in a disposable GitHub-hosted job")

    kernel = C.WinDLL("kernel32", use_last_error=True)
    advapi = C.WinDLL("advapi32", use_last_error=True)

    class Attributes(C.Structure):
        _fields_ = [("size", W.DWORD), ("descriptor", C.c_void_p), ("inherit", W.BOOL)]

    attrs_ptr = C.POINTER(Attributes)
    convert = signature(advapi, "ConvertStringSecurityDescriptorToSecurityDescriptorW",
                        W.BOOL, W.LPCWSTR, W.DWORD, C.POINTER(C.c_void_p), C.c_void_p)
    mkdir = signature(kernel, "CreateDirectoryW", W.BOOL, W.LPCWSTR, attrs_ptr)
    release = signature(kernel, "LocalFree", W.HLOCAL, W.HLOCAL)
    open_handle = signature(kernel, "CreateFileW", W.HANDLE, W.LPCWSTR, W.DWORD,
                            W.DWORD, attrs_ptr, W.DWORD, W.DWORD, W.HANDLE)
    close = signature(kernel, "CloseHandle", W.BOOL, W.HANDLE)

    def make_directory(path, sddl):
        descriptor = C.c_void_p()
        if not convert(sddl, 1, C.byref(descriptor), None):
            raise C.WinError(C.get_last_error())
        try:
            attrs = Attributes(C.sizeof(Attributes), descriptor.value, False)
            if not mkdir(str(path), C.byref(attrs)):
                raise C.WinError(C.get_last_error())  # existing names are never adopted
        finally:
            if release(descriptor.value):
                raise RuntimeError("could not release test descriptor")

    cases = []

    def check(label, path, want, rights=0x20080):
        # READ_CONTROL | FILE_READ_ATTRIBUTES, never DELETE or data-write.
        attrs = Attributes(C.sizeof(Attributes), None, True)
        h = open_handle(str(path), rights, 7, C.byref(attrs), 3, 0x02200000, None)
        if not h or h == C.c_void_p(-1).value:
            raise C.WinError(C.get_last_error())
        try:
            info = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [h]})
            got = subprocess.run([exe, str(h)], startupinfo=info, close_fds=True,
                                 capture_output=True, text=True, check=True, timeout=15)
            if got.stdout.splitlines() != [want]:
                raise AssertionError(f"{label}: expected {want}, got {got.stdout!r}")
            cases.append(label)
        finally:
            if not close(h):
                raise C.WinError(C.get_last_error())

    whoami = Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe"
    csv_row = subprocess.check_output([str(whoami), "/user", "/fo", "csv", "/nh"], text=True)
    sid = next(csv.reader(csv_row.splitlines()))[-1].strip()
    if not re.fullmatch(r"S-1-(?:\d+-)+\d+", sid):
        raise RuntimeError("no valid process-user SID")
    owner = "O:" + sid
    owner_ace = "(A;OICI;FA;;;" + sid + ")"
    exact = owner + "D:P" + owner_ace
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    base = temp / ("slay-stage-policy-" + secrets.token_hex(16))
    make_directory(base, exact)
    marker = base / "marker.txt"
    marker.write_bytes(b"untouched\n")
    check("explicit protected owner-only directory", base, "private")
    check("ordinary file", marker, "refused")
    check("handle without READ_CONTROL", base, "refused", rights=0x80)
    # Alternate principal gets read-only access for this negative case; no
    # test creates a null DACL or grants other accounts write/delete access.
    variants = {
        "extra-principal": owner + "D:P" + owner_ace + "(A;;FR;;;BU)",
        "without-inheritance-flags": owner + "D:P(A;;FA;;;" + sid + ")",
        "ordinary-inherited-dacl": owner + "D:" + owner_ace,
        "limited-owner-mask": owner + "D:P(A;OICI;FR;;;" + sid + ")",
    }
    for label, descriptor in variants.items():
        p = base / label
        make_directory(p, descriptor)
        check(label, p, "refused")

    target, junction = base / "target", base / "junction"
    make_directory(target, exact)
    target_marker = target / "never-follow"
    target_marker.write_bytes(b"outside the link\n")
    # Constant command: pass only self-generated fixture paths via environment.
    env = dict(os.environ, SLAY_STAGE_TEST_LINK=str(junction), SLAY_STAGE_TEST_TARGET=str(target))
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                    "$ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path "
                    "$env:SLAY_STAGE_TEST_LINK -Target $env:SLAY_STAGE_TEST_TARGET | Out-Null"],
                   env=env, check=True, timeout=20)
    check("reparse name opened no-follow", junction, "refused")
    check("positive control after all refusals", target, "private")
    got = subprocess.check_output([exe, "0"], text=True, timeout=15).strip()
    if got != "refused":
        raise AssertionError(f"invalid handle returned {got}")
    cases.append("invalid handle")
    # Fixed literal basename, multiple ordinary directory entries for one file.
    # The Blood code independently binds each name relative to its live parent.
    # Do not unlink any alias, even for test cleanup.
    alias_cases = []

    def check_group(label, names, want):
        with ExitStack() as stack:
            handles = []
            for parent in names:
                attrs = Attributes(C.sizeof(Attributes), None, True)
                h = open_handle(str(parent), 0x200A0, 7, C.byref(attrs), 3, 0x02200000, None)
                if not h or h == C.c_void_p(-1).value:
                    raise C.WinError(C.get_last_error())
                stack.callback(close, h)
                handles.append(h)
            info = subprocess.STARTUPINFO(lpAttributeList={"handle_list": handles})
            got = subprocess.run([exe, "--alias-group", *map(str, handles)],
                                 startupinfo=info, close_fds=True, capture_output=True,
                                 text=True, check=True, timeout=15)
            if got.stdout.splitlines() != [want]:
                raise AssertionError(f"{label}: expected {want}, got {got.stdout!r}")
            alias_cases.append(label)

    group = base / "group"
    left = group / "nested" / "one"
    right = group / "nested" / "deeper" / "two"
    external = base / "separate"
    other = base / "distinct"
    for p in (left, right, external, other):
        p.mkdir(parents=True)
    first, second, third = (p / "leaf.bin" for p in (left, right, external))
    first.write_bytes(b"alias fixture\n")
    os.link(first, second)
    if not os.path.samefile(first, second) or first.stat().st_nlink != 2:
        raise AssertionError("fixture did not create two links")
    check_group("two nested names, same ID and total count", [left, right], "observed-group")
    check_group("one entry repeated through two parent handles", [left, left], "refused")
    check_group("slot without leaf", [left, external], "refused")
    with first.open("rb+") as existing_writer:
        check_group("pre-existing writable file handle", [left, right], "refused")
    # Two distinct equal-content files, each with two names: link count alone
    # must not establish aliasing.
    different = other / "leaf.bin"
    different.write_bytes(first.read_bytes())
    os.link(different, other / "second-name")
    check_group("matching contents and counts but different ID", [left, other], "refused")
    os.link(first, third)
    check_group("additional alias not in supplied set", [left, right], "refused")
    check_group("all three known names (mechanical proof only)", [left, right, external], "observed-group")
    # The third is outside the candidate; a product manifest MUST NOT add it to
    # make counts agree. The prior two-name rejection is the applicable result.
    if any(p.read_bytes() != b"alias fixture\n" or p.stat().st_nlink != 3
           or not os.path.samefile(first, p) for p in (first, second, third)):
        raise AssertionError("a hardlink or payload changed")
    if different.stat().st_nlink != 2 or different.read_bytes() != b"alias fixture\n":
        raise AssertionError("separate same-content control changed")
    print(f"PASS: {len(alias_cases)} read-only alias cases; all five names and bytes intact. "
          + "; ".join(alias_cases))
    if marker.read_bytes() != b"untouched\n" or target_marker.read_bytes() != b"outside the link\n":
        raise AssertionError("marker changed")
    print(f"PASS: {len(cases)} native cases; both markers intact. " + "; ".join(cases))


if __name__ == "__main__":
    main(str(Path(sys.argv[1]).resolve(strict=True)))
