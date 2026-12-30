"""Process exit after guarded quarantine; separate read-only inspector, no cleanup."""
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import re
import subprocess
import sys


def check(preparer, reader):
    if os.name != "nt" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or os.getenv("GITHUB_ACTIONS") != "true":
        raise RuntimeError("disposable hosted Windows runner only")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    p = subprocess.run([preparer], cwd=temp, capture_output=True, text=True, timeout=45)
    if p.returncode:
        raise RuntimeError(f"guarded fixture failed: {p.stdout[-800:]} {p.stderr[-800:]}")
    lines = [s.split() for s in p.stdout.splitlines() if s.startswith("RECEIPT ")]
    if len(lines) != 1 or len(lines[0]) != 6:
        raise AssertionError("expected exactly one complete receipt")
    _, name, *receipt = lines[0]
    if not re.fullmatch("slay-report-[0-9a-f]{32}", name):
        raise AssertionError("untrusted parent name")
    if not all(re.fullmatch(r"\d+:\d+:\d+", value) for value in receipt[:3]) or not re.fullmatch(r"\d+(?::\d+){6}", receipt[3]):
        raise AssertionError("malformed native receipt")
    base = temp / name
    # The independently constructed path is used only to acquire a read-only
    # no-follow parent handle. The observer must verify its full ID and ACL.
    class SA(c.Structure):
        _fields_ = [("size", w.DWORD), ("sd", c.c_void_p), ("inherit", w.BOOL)]
    kernel = c.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,c.POINTER(SA),w.DWORD,w.DWORD,w.HANDLE]
    open_file.restype = w.HANDLE
    close = kernel.CloseHandle
    close.argtypes, close.restype = [w.HANDLE], w.BOOL
    stage = base / ".slay-00000000000000000000000000000001"
    marker, replacement, outside = stage/"pending"/"marker", base/"candidate"/"replacement", base/"outside"
    expected = {marker:b"staged bytes", replacement:b"new occupant", outside:b"unchanged sibling"}
    before = {f:(f.stat().st_ino,f.read_bytes()) for f in expected}
    if any(got[1]!=expected[f] for f,got in before.items()):
        raise AssertionError("fixture sentinel mismatch")
    if {p.name for p in stage.iterdir()} != {"pending"} or {p.name for p in (stage/"pending").iterdir()} != {"marker"}:
        raise AssertionError("unexpected generated stage shape")
    n=0
    def read(parent, values, want):
        nonlocal n
        attr=SA(c.sizeof(SA),None,True)
        h=open_file(str(parent),0x001200A1,1,c.byref(attr),3,0x02200000,None)
        if not h or h==c.c_void_p(-1).value: raise c.WinError(c.get_last_error())
        try:
            si=subprocess.STARTUPINFO(lpAttributeList={"handle_list":[h]})
            result=subprocess.check_output([reader,"--observe-recovery",str(h),*values],
                                           startupinfo=si,close_fds=True,cwd=temp,text=True,timeout=15)
            if result.splitlines()!=[want]: raise AssertionError(f"expected {want}, got {result!r}")
            n+=1
        finally:
            if not close(h): raise c.WinError(c.get_last_error())
    ok="recorded-objects-present; inspect manually"
    unknown="unverified; inspect manually"
    read(base,receipt,ok)
    read(base,receipt,ok)
    for i in range(len(receipt)):
        broken=receipt.copy(); broken[i]="0:0:0"
        read(base,broken,unknown)
    read(base/"candidate",receipt,unknown)
    if {f:(f.stat().st_ino,f.read_bytes()) for f in expected}!=before:
        raise AssertionError("manual report changed a fixture")
    print(f"PASS: {n} separate recovery reporter processes, intact staged, replacement and outside markers; no automatic action")


if __name__=="__main__":
    check(*(str(Path(p).resolve(strict=True)) for p in sys.argv[1:]))
