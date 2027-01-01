"""Native Windows scan-identity evidence. Read-only probe over generated fixtures.

The probe compiles the exact production Blood sources, replacing only the entry
point. Win32 ctypes independently queries the same metadata in the fixture.
No cleanup routine, arbitrary user path, or mutation-capable native FFI is used.
"""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile


PROBE_MAIN = r'''
namespace slay
fn version() -> str { "identity-test" }
fn capture_result(result: Option<Identity>) -> str {
    if result is .Some(id) {
        assert id.platform is .Windows
        assert id.parents.is_empty() && id.dev == 0 && id.ino == 0 && id.changed == 0
        let .Some(win) = id.win else { assert false; return "null" }
        let entries = Vec.new<str>()
        for part in win.chain { entries.push("[${part.volume},${part.low},${part.high}]") }
        let chain = std.text.join(entries, ",")
        let dir = if win.dir { "true" } else { "false" }
        "{\"chain\":[$chain],\"changed_ticks\":${win.changed_ticks},\"attrs\":${win.attrs},\"tag\":${win.tag},\"dir\":$dir}"
    } else { "null" }
}
pub fn main() needs { std.sys.Env, std.sys.Fs, std.os.Libc, std.sys.Stdio } fails { std.sys.IoError } {
    let args = std.os.args()
    provide { WinIdentityRead, WinAllocation } {
        let request = parse(["--no-stats", "--targets", "node_modules"])
        if args.len() == 2 && args[0] == "--walk" {
            // Exercise the real canonical root, walker and Row capture before
            // any downstream confirmation path; no cleanup call is reachable.
            let base = std.path.resolve(args[1])?
            walk(base, request) { path =>
                let row = measure(request, path, "", "")
                let encoded = capture_result(row.identity_at_scan)
                std.sys.Stdio.write_out("{\"path\":${std.json.encode(row.path)},\"identity\":$encoded}\n")?
                true
            }?
        } else {
            assert args.len() == 1
            let row = measure(request, args[0], "", "")
            std.sys.Stdio.write_out("${capture_result(row.identity_at_scan)}\n")?
        }
    }
}
'''


class FileIdInfo(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_ulonglong), ("number", ctypes.c_ubyte * 16)]


class FileBasicInfo(ctypes.Structure):
    _fields_ = [("created", ctypes.c_longlong), ("accessed", ctypes.c_longlong),
                ("written", ctypes.c_longlong), ("changed", ctypes.c_longlong),
                ("attrs", ctypes.c_uint)]


class FileAttrTagInfo(ctypes.Structure):
    _fields_ = [("attrs", ctypes.c_uint), ("tag", ctypes.c_uint)]


def native_query(path):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                          wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD,
                          wintypes.HANDLE]
    open_file.restype = wintypes.HANDLE
    get_info = kernel.GetFileInformationByHandleEx
    get_info.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD]
    get_info.restype = wintypes.BOOL
    close = kernel.CloseHandle
    close.argtypes = [wintypes.HANDLE]
    close.restype = wintypes.BOOL
    # Read attributes, share all, OPEN_EXISTING, BACKUP_SEMANTICS+OPEN_REPARSE_POINT.
    handle = open_file(str(path), 0x80, 7, None, 3, 0x02200000, None)
    if handle == ctypes.c_void_p(-1).value or not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fields = [
            (18, FileIdInfo()),
            (0, FileBasicInfo()),
            (9, FileAttrTagInfo()),
        ]
        for cls, payload in fields:
            if not get_info(handle, cls, ctypes.byref(payload), ctypes.sizeof(payload)):
                raise ctypes.WinError(ctypes.get_last_error())
        fid, basic, tag = (payload for _, payload in fields)
        low, high = struct.unpack("<QQ", bytes(fid.number))
        assert low or high
        return ([fid.volume, low, high], basic.changed, tag.attrs, tag.tag)
    finally:
        assert close(handle)


def expected(path):
    prefixes = [Path(path.anchor)]
    for part in path.parts[1:]:
        prefixes.append(prefixes[-1] / part)
    metadata = [native_query(prefix) for prefix in prefixes]
    _, ticks, attrs, tag = metadata[-1]
    assert ticks > 0 and attrs & 0x10 and not attrs & 0x400 and tag == 0
    return {"chain": [value[0] for value in metadata],
            "changed_ticks": ticks, "attrs": attrs, "tag": tag, "dir": True}


def main():
    assert os.name == "nt", "requires an actual native Windows worker"
    assert ctypes.sizeof(FileIdInfo) == 24
    assert ctypes.sizeof(FileBasicInfo) == 40
    assert ctypes.sizeof(FileAttrTagInfo) == 8
    root = Path(__file__).resolve().parents[2]

    with tempfile.TemporaryDirectory(prefix="slay-id-proof-",
                                     dir=os.environ.get("RUNNER_TEMP")) as td:
        base = Path(td).resolve()
        code = base / "probe source"
        code.mkdir()
        for source in root.glob("*.blood"):
            if source.name != "main.blood":
                shutil.copyfile(source, code / source.name)
        shutil.copyfile(root / "package.lock", code / "package.lock")
        (code / "main.blood").write_text(PROBE_MAIN, encoding="utf-8")
        exe = base / "scan-identity.exe"
        subprocess.run(["blood", "build", "--frozen", "-o", str(exe)],
                       cwd=code, check=True, timeout=300)

        def capture(path):
            result = subprocess.run([exe, str(path)], check=True, capture_output=True,
                                    encoding="utf-8", timeout=30)
            assert not result.stderr, result.stderr
            return json.loads(result.stdout)

        project = base / "Project files ü" / "project"
        target = project / "node_modules"
        target.mkdir(parents=True)
        marker = target / "keep"
        marker.write_text("unchanged", encoding="utf-8")
        ordinary = capture(target)
        assert ordinary == expected(target), (ordinary, expected(target))
        assert ordinary == capture(str(target).replace("\\", "/"))
        scanned = subprocess.run([exe, "--walk", str(project)], check=True,
                                 capture_output=True, encoding="utf-8", timeout=30)
        rows = [json.loads(line) for line in scanned.stdout.splitlines()]
        assert not scanned.stderr and len(rows) == 1
        assert Path(rows[0]["path"]).resolve() == target.resolve()
        assert rows[0]["identity"] == ordinary, rows
        assert capture(target.anchor) is None

        unrelated = base / "unrelated"
        other = unrelated / "node_modules"
        other.mkdir(parents=True)
        outside = other / "keep"
        outside.write_text("outside", encoding="utf-8")
        # Creating a directory junction needs no symbolic-link privilege.
        alias = base / "nested junction"
        subprocess.run(["node", "-e",
                        "require('fs').symlinkSync(process.argv[1],process.argv[2],'junction')",
                        str(unrelated), str(alias)], check=True, timeout=15)
        assert capture(alias) is None
        assert capture(alias / "node_modules") is None
        assert capture(str(target) + "\\.") is None
        assert capture(str(target) + "\\") is None
        assert capture(str(target) + ":stream") is None
        assert capture(str(project) + "\\..\\project\\node_modules") is None
        assert capture("\\\\?\\" + str(target)) is None

        # Preserve the exact candidate inode while replacing an ancestor. Any
        # future removal gate must compare every component, not just the leaf.
        saved_project = project.with_name("old-project")
        project.rename(saved_project)
        project.mkdir()
        (saved_project / "node_modules").rename(target)
        moved = capture(target)
        assert moved == expected(target)
        assert moved["chain"][-1] == ordinary["chain"][-1]
        assert moved["chain"][:-1] != ordinary["chain"][:-1]
        assert marker.read_text(encoding="utf-8") == "unchanged"

        # A same-name replacement is distinguishable too; both stay intact.
        saved_target = project / "old-target"
        target.rename(saved_target)
        target.mkdir()
        (target / "replacement").write_text("replacement", encoding="utf-8")
        replacement = capture(target)
        assert replacement == expected(target)
        assert replacement["chain"][-1] != moved["chain"][-1]
        assert (saved_target / "keep").read_text(encoding="utf-8") == "unchanged"
        assert (target / "replacement").read_text(encoding="utf-8") == "replacement"
        assert outside.read_text(encoding="utf-8") == "outside"
        print("PASS Windows strict scan identity: full FileIdInfo, raw ChangeTime, nofollow components, junction refusal, ancestor/leaf replacement and nonmutation")


if __name__ == "__main__":
    main()
