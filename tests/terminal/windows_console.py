"""Native console smoke/regression test. Never deletes real data.

Run on Windows: python tests/terminal/windows_console.py ./slay.exe
Each child gets a private CREATE_NEW_CONSOLE; console mode and screen are
observed via Win32, not redirected stdin/stdout, Wine, or fabricated frames.
"""
import argparse
import ctypes as c
from ctypes import wintypes as w
import json
import io
from contextlib import contextmanager
import msvcrt
import os
from pathlib import Path
import subprocess
import stat
import sys
import tempfile
import time
import traceback

K = c.WinDLL("kernel32", use_last_error=True)
HANDLE, DWORD, BOOL = w.HANDLE, w.DWORD, w.BOOL


class Coord(c.Structure):
    _fields_ = [("x", c.c_short), ("y", c.c_short)]


class Rect(c.Structure):
    _fields_ = [(name, c.c_short) for name in ("left", "top", "right", "bottom")]


class BufferInfo(c.Structure):
    _fields_ = [("size", Coord), ("cursor", Coord), ("attrs", w.WORD),
                ("window", Rect), ("maximum", Coord)]


class CursorInfo(c.Structure):
    _fields_ = [("size", DWORD), ("visible", BOOL)]


class Key(c.Structure):
    _fields_ = [("down", BOOL), ("repeat", w.WORD), ("vk", w.WORD),
                ("scan", w.WORD), ("char", c.c_wchar), ("ctrl", DWORD)]


class Event(c.Union):
    _fields_ = [("key", Key), ("padding", c.c_uint32 * 4)]


class Record(c.Structure):
    _fields_ = [("kind", w.WORD), ("event", Event)]


# Validate expected Win32 ABI before touching any handles.
assert c.sizeof(Coord) == 4 and c.sizeof(Rect) == 8
assert c.sizeof(BufferInfo) == 22 and c.sizeof(CursorInfo) == 8
assert c.sizeof(Key) == 16 and c.sizeof(Record) == 20


def api(name, args, result=BOOL):
    fn = getattr(K, name)
    fn.argtypes = args
    fn.restype = result
    return fn


OpenConsole = api("CreateFileW", [w.LPCWSTR, DWORD, DWORD, c.c_void_p, DWORD, DWORD, HANDLE], HANDLE)
Close = api("CloseHandle", [HANDLE])
GetMode = api("GetConsoleMode", [HANDLE, c.POINTER(DWORD)])
SetMode = api("SetConsoleMode", [HANDLE, DWORD])
GetInfo = api("GetConsoleScreenBufferInfo", [HANDLE, c.POINTER(BufferInfo)])
GetCursor = api("GetConsoleCursorInfo", [HANDLE, c.POINTER(CursorInfo)])
SetCursorPos = api("SetConsoleCursorPosition", [HANDLE, Coord])
ReadChars = api("ReadConsoleOutputCharacterW", [HANDLE, w.LPWSTR, DWORD,
                                               Coord, c.POINTER(DWORD)])
WriteChars = api("WriteConsoleW", [HANDLE, w.LPCWSTR, DWORD, c.POINTER(DWORD), c.c_void_p])
WriteInput = api("WriteConsoleInputW", [HANDLE, c.POINTER(Record), DWORD, c.POINTER(DWORD)])
FlushInput = api("FlushConsoleInputBuffer", [HANDLE])


def checked(ok):
    if not ok:
        raise c.WinError(c.get_last_error())


@contextmanager
def console(name, direction):
    # CPython WindowsConsoleIO prohibits a read/write console wrapper even
    # though Win32 mode/screen APIs require the native handle's GENERIC_READ.
    # Use CreateFileW with both access rights and wrap its owned CRT fd only
    # for subprocess inheritance (all console I/O is via Win32 below).
    h = OpenConsole(name, 0xC0000000, 0x0003, None, 3, 0, None)
    assert h not in (None, c.c_void_p(-1).value), c.WinError(c.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(h, os.O_BINARY | os.O_RDWR)
    except BaseException:
        checked(Close(h))
        raise
    try:
        file = io.FileIO(fd, direction)
    except BaseException:
        os.close(fd)
        raise
    with file:
        yield file


def handle(file):
    return msvcrt.get_osfhandle(file.fileno())


def mode(h):
    out = DWORD()
    checked(GetMode(h, c.byref(out)))
    return out.value


def info(h):
    out = BufferInfo()
    checked(GetInfo(h, c.byref(out)))
    return out


def cursor(h):
    out = CursorInfo()
    checked(GetCursor(h, c.byref(out)))
    return (out.size, bool(out.visible))


def screen():
    # CONOUT$ follows the current active buffer, including alternate-screen
    # switches. Do not read the original standard handle after a VT switch.
    # Both GENERIC_READ and GENERIC_WRITE are required for native mode and screen APIs.
    with console("CONOUT$", "wb") as fd:
        h = handle(fd)
        win = info(h).window
        width = win.right - win.left + 1
        lines = []
        for y in range(win.top, win.bottom + 1):
            buf = c.create_unicode_buffer(width + 1)
            got = DWORD()
            checked(ReadChars(h, buf, width, Coord(win.left, y), c.byref(got)))
            lines.append(buf[:got.value].rstrip())
        return "\n".join(lines)


def send(h, text="", vk=0, ctrl=0):
    chars = text or "\0"
    records = []
    for ch in chars:
        code = vk or (ord(ch.upper()) if ch.isascii() and ch.isalpha() else 0)
        if ch == "\r":
            code = 0x0D
        elif ch == "\x1b":
            code = 0x1B
        elif ch == " ":
            code = 0x20
        for down in (True, False):
            records.append(Record(1, Event(key=Key(down, 1, code, 0, ch, ctrl))))
    events = (Record * len(records))(*records)
    wrote = DWORD()
    checked(WriteInput(h, events, len(events), c.byref(wrote)))
    assert wrote.value == len(events), wrote.value


def run_instance(binary, root, out_vt, interrupt, log, policy, real=False):
    # Fresh private console, explicitly cooked input, and documented legacy
    # (or already-VT-enabled) output flags. The application must own its modes.
    with console("CONIN$", "rb") as inp, console("CONOUT$", "wb") as out:
        ih, oh = handle(inp), handle(out)
        checked(SetMode(ih, 0x0007))
        checked(SetMode(oh, 0x0003 | (0x0004 if out_vt else 0)))
        checked(FlushInput(ih))
        sentinel = "SLAY NATIVE CONSOLE RESTORE SENTINEL"
        n = DWORD()
        checked(WriteChars(oh, sentinel + "\r\n", len(sentinel) + 2, c.byref(n), None))
        before = (mode(ih), mode(oh), cursor(oh))
        env = dict(os.environ, HOME=str(root), USERPROFILE=str(root))
        args = [str(binary), "-d", str(root), "-t", "node_modules", "--include-sensitive",
                "--no-stats", "-s", "path"]
        if not real:
            args.append("--dry-run")
        proc = subprocess.Popen(args,cwd=root,env=env,stdin=inp,stdout=out,stderr=out)

        def expect(what, condition, timeout=7):
            deadline = time.monotonic() + timeout
            last = ""
            while time.monotonic() < deadline:
                last = screen()
                if condition(last):
                    time.sleep(.06)
                    current = screen()
                    if condition(current):
                        log.append({"step": what, "screen": current})
                        return current
                if proc.poll() is not None:
                    break
                time.sleep(.045)
            raise AssertionError(f"{what}: child={proc.poll()}, screen={last!r}")

        def key(text, label, token, vk=0, ctrl=0):
            send(ih, text, vk, ctrl)
            return expect(label, lambda s: token in s)

        try:
            if real:
                assert policy=="practical" and not interrupt
                expect("enter real confirmed-removal fixture", lambda s: "3 matches" in s and "Scanning..." not in s)
                assert (mode(ih) & 7) == 0
                send(ih,"/beta\r")
                expect("filter exact single disposable target",lambda s: "1 matches" in s and "beta" in s)
                def live_review(s):
                    return ("Delete permanently: 1 requested" in s and
                            "Path-based deletion: no guaranteed recovery." in s and
                            "Failure may leave partial changes." in s)
                send(ih," ")
                expect("review actual removal",live_review)
                key("n","cancel actual removal", "Cancelled")
                assert (root/"beta/node_modules/marker").read_text()=="untouched"
                send(ih," ")
                expect("review actual removal again",live_review)
                key("y","confirm actual selected removal", "Done: deleted 1 folder")
                assert not (root/"beta/node_modules").exists()
                assert not list((root/"beta").iterdir()), "cleanup left residual entries"
                send(ih,"q")
            elif interrupt:
                expect("interrupt session enters", lambda s: "3 matches" in s and "Scanning..." not in s)
                assert (mode(ih) & 7) == 0
                send(ih, "\x03", vk=ord("C"), ctrl=8)
            else:
                seen = expect("enter real TUI", lambda s: "3 matches" in s and "Scanning..." not in s)
                live = (mode(ih), mode(oh), cursor(oh))
                log.append({"step": "console modes in TUI", "before": before, "during": live})
                assert (live[0] & 7) == 0, ("input did not go raw", live)
                assert (live[0] & 0x0200) != 0, ("VT input disabled", live)
                if not out_vt:
                    assert (live[1] & 4) != 0, ("fresh console did not enable VT output", live, seen)
                # Active buffer must not display original console contents.
                assert sentinel not in seen and "[2J" not in seen, seen
                send(ih, "", vk=0x24)
                expect("Home", lambda s: any("alpha" in x and x.startswith("> ") for x in s.splitlines()))
                send(ih, "", vk=0x28)
                expect("Down", lambda s: any("beta" in x and x.startswith("> ") for x in s.splitlines()))
                key("l", "details", "Modified")
                send(ih, "h")
                expect("close details", lambda s: "3 matches" in s and "Modified" not in s)
                key("h", "options", "Sensitive results")
                key("h", "help", "Welcome")
                key("", "help next section", "Quick Reference", vk=0x28)
                key("l", "back options", "Sensitive results")
                key("j", "sort row", "> Sort by")
                key("\r", "sort change", 'Sort by: "size"')
                key("j", "dry-run row", "> Dry-run")
                # All test confirmations are in dry-run mode. Do not toggle
                # off and then confirm anything.
                key("j", "exclude row", "> Exclude")
                key("\r", "exclude edit", "Editing:")
                key("*\r", "invalid exclusion", "Invalid exclusion pattern")
                send(ih, "\x1b")
                expect("cancel bad edit", lambda s: "Sensitive results" in s
                       and "Editing:" not in s and "Invalid exclusion pattern" not in s)
                key("l", "return results", "3 matches")
                key("e", "error log", "Invalid exclusion pattern")
                key("e", "close error log", "3 matches")
                send(ih, "/(BETA)\r")
                expect("case-insensitive regex", lambda s: "1 matches" in s and "beta" in s)
                time.sleep(.1)
                key("t", "multi", "Selected: 0")
                key(" ", "select one", "Selected: 1")
                # The caller declares the expected native support. On a
                # scan-only host, selecting rows is fine but submitting a
                # removal request must not present a confirmation.
                if policy=="practical":
                    seen=key("\r", "review selected", "Dry run: 1 requested")
                    assert "Path-based deletion:" not in seen and "Failure may leave partial changes." not in seen,seen
                    key("n", "cancel", "Cancelled")
                    key(" ", "select preview", "Selected: 1")
                    seen=key("\r", "review preview", "Dry run: 1 requested")
                    assert "Path-based deletion:" not in seen and "Failure may leave partial changes." not in seen,seen
                    key("y","confirmed nonmutating preview","Dry run: would delete 1 folder")
                else:
                    refused = key("\r","refuse before confirmation","Could not remove: scan-only on this platform")
                    assert "Removal review" not in refused and "y confirm" not in refused, refused
                assert (root / "beta/node_modules/marker").read_text() == "untouched"
                send(ih, "q")
            assert proc.wait(timeout=7) == 0
            after = (mode(ih), mode(oh), cursor(oh))
            log.append({"step": "restore", "before": before, "after": after, "screen": screen()})
            assert after == before, ("console mode or cursor was not restored", before, after)
            assert sentinel in screen(), "alternate buffer not restored"
        finally:
            if proc.poll() is None:
                # Always ask the disposable test process to quit. Hard kill
                # is a timeout fallback on the private console only.
                try:
                    send(ih, "\x03", vk=ord("C"), ctrl=8)
                    proc.wait(timeout=2)
                except Exception:
                    proc.kill()
                    proc.wait(timeout=4)
            checked(SetMode(ih, before[0]))
            checked(SetMode(oh, before[1]))
            for name in (("alpha","zeta") if real else ("alpha","beta","zeta")):
                assert (root / name / "node_modules" / "marker").read_text() == "untouched"


def worker(binary, root, report, out_vt, interrupt, policy, real):
    # Direct worker invocation cannot target an arbitrary project path. The
    # generated parent carries a random permit and exact fixed fixture layout.
    assert policy in ("practical","refused")
    assert root.parent.name.startswith("slay-native-console-")
    assert root.name in {"fixture0", "fixture1", "fixture2", "fixture3"}
    assert (root.name=="fixture3")==real and (not real or policy=="practical")
    assert report.parent==root.parent and report.name==f"result{root.name[-1]}.json" and not report.exists()
    permit=root.parent/".fixture-permit"
    paths=[root.parent,root,permit]
    for name in ("alpha","beta","zeta"):
        paths.extend((root/name,root/name/"node_modules",root/name/"node_modules/marker"))
    for path in paths:
        assert not path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
    token=os.environ.get("SLAY_CONSOLE_FIXTURE_TOKEN","")
    assert len(token)==64 and permit.is_file() and permit.read_text()==token
    assert {p.name for p in root.iterdir()}=={"alpha","beta","zeta"}
    for name in ("alpha","beta","zeta"):
        assert {p.name for p in (root/name).iterdir()}=={"node_modules"}
        assert {p.name for p in (root/name/"node_modules").iterdir()}=={"marker"}
        assert (root/name/"node_modules/marker").read_text()=="untouched"
    log=[]
    result={"ok":False,"vt_pre_enabled":out_vt,"interrupt":interrupt,"removal_policy":policy,"real":real,"steps":log}
    try:
        run_instance(binary,root,out_vt,interrupt,log,policy,real)
        result["ok"]=True
    except BaseException:
        result["error"]=traceback.format_exc()
    with report.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False)


def main():
    if not __debug__:
        raise RuntimeError("Do not run the disposable console fixture harness with Python -O")
    binary = Path(sys.argv[1]).resolve()
    if len(sys.argv) > 2 and sys.argv[2] == "--worker":
        assert len(sys.argv)==9
        worker(binary,Path(sys.argv[3]),Path(sys.argv[4]),sys.argv[5]=="1",sys.argv[6]=="1",sys.argv[7],sys.argv[8]=="1")
        return
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("--removal-policy",choices=("practical","refused"),default="practical")
    policy=parser.parse_args().removal_policy
    assert binary.is_file()
    outcomes = []
    with tempfile.TemporaryDirectory(prefix="slay-native-console-",
                                       dir=os.getenv("RUNNER_TEMP") or str(Path.cwd())) as name:
        root = Path(name).resolve()
        token=os.urandom(32).hex()
        (root/".fixture-permit").write_text(token)
        scenarios=[(False,False,False),(True,False,False),(False,True,False)]
        if policy=="practical":
            scenarios.append((False,False,True))
        for i,(vt,interrupt,real) in enumerate(scenarios):
            workspace = root / f"fixture{i}"
            for folder in ("alpha", "beta", "zeta"):
                item = workspace / folder / "node_modules"
                item.mkdir(parents=True)
                (item / "marker").write_text("untouched")
            report = root / f"result{i}.json"
            cmd = [sys.executable, str(Path(__file__).resolve()), str(binary), "--worker",
                   str(workspace),str(report),str(int(vt)),str(int(interrupt)),policy,str(int(real))]
            child=subprocess.Popen(cmd,creationflags=subprocess.CREATE_NEW_CONSOLE,
                                   env=dict(os.environ,SLAY_CONSOLE_FIXTURE_TOKEN=token))
            try:
                rc = child.wait(timeout=100)
                if rc != 0 or not report.is_file():
                    outcomes.append({"ok": False, "error": "private console helper failed",
                                     "code": rc, "vt_pre_enabled": vt, "interrupt": interrupt})
                else:
                    outcomes.append(json.loads(report.read_text(encoding="utf-8")))
            finally:
                if child.poll() is None:
                    # Bound the fallback to the PID that *we* created and
                    # its descendants; never search for or kill named apps.
                    try:
                        subprocess.run([str(Path(os.environ["SystemRoot"]) / "System32/taskkill.exe"),
                                        "/PID", str(child.pid), "/T", "/F"],
                                       capture_output=True, timeout=8, check=False)
                    finally:
                        if child.poll() is None:
                            child.kill()
                        child.wait(timeout=5)
            for folder in (("alpha","zeta") if real else ("alpha","beta","zeta")):
                assert (workspace/folder/"node_modules/marker").read_text()=="untouched"
            if real:
                assert not list((workspace/"beta").iterdir())
    print(json.dumps({"native_console_outcomes": outcomes}, ensure_ascii=True))
    if not all(o["ok"] for o in outcomes):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
