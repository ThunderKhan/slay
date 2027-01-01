"""Real macOS path-removal entrypoints. All data is generated beneath one temp root."""
import errno
import json
import os
import platform
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("native removal fixtures require assertions enabled")
if sys.platform != "darwin" or platform.machine() != "arm64" or len(sys.argv) != 2:
    raise RuntimeError("native macOS arm64 fixture and one built-binary argument required")
binary = Path(sys.argv[1]).resolve(strict=True)
repo = Path(__file__).resolve().parents[2]


def snapshot(path):
    """No symlink traversal or special-file reads; ignore read-updated atime."""
    result = {}
    def visit(p):
        st = p.lstat()
        data = None
        if stat.S_ISLNK(st.st_mode):
            data = os.readlink(p)
        elif stat.S_ISREG(st.st_mode):
            data = p.read_bytes()
        result[str(p.relative_to(path))] = (
            st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_mtime_ns,
            st.st_ctime_ns, st.st_flags, data,
        )
        if stat.S_ISDIR(st.st_mode):
            for child in sorted(p.iterdir()):
                visit(child)
    visit(path)
    return result


with tempfile.TemporaryDirectory(prefix="slay-darwin-path-", dir=os.getenv("RUNNER_TEMP") or None) as tmp:
    base = Path(tmp).resolve(strict=True)
    # Compile against the actual runner SDK, not a guessed struct layout.
    # The probe reads only the generated temp root descriptor.
    abi_source = base / "mount-abi.c"
    abi_source.write_text(r"""
#include <sys/mount.h>
#include <stddef.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
_Static_assert(sizeof(struct statfs) == 2168, "statfs LP64 ABI changed");
_Static_assert(offsetof(struct statfs, f_flags) == 64, "f_flags ABI changed");
_Static_assert(MNT_LOCAL == 0x1000, "local flag ABI changed");
int main(int argc, char **argv) {
    if (argc != 2) return 1;
    int fd = open(argv[1], O_RDONLY | O_DIRECTORY | O_NOFOLLOW);
    if (fd < 0) return 2;
    struct statfs fs;
    int result = fstatfs(fd, &fs);
    close(fd);
    if (result != 0 || !(fs.f_flags & MNT_LOCAL)) return 3;
    puts("native SDK statfs ABI and local temp volume verified");
    return 0;
}
""", encoding="utf-8")
    abi_probe = base / "mount-abi"
    subprocess.run(["cc", "-Wall", "-Wextra", "-Werror", str(abi_source), "-o", str(abi_probe)],
                   cwd=base, check=True, timeout=60)
    assert subprocess.check_output([abi_probe, str(base)], text=True, timeout=10).strip() == "native SDK statfs ABI and local temp volume verified"
    print("PASS native arm64 SDK statfs size/offset/flag and generated local-volume probe")
    home, work, outside = (base / name for name in ("home", "work", "outside"))
    for p in (home, work, outside):
        p.mkdir()
    (outside / "sentinel").write_bytes(b"outside sentinel")
    outside_before = snapshot(outside)
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))

    def run(*args, code=0, environment=env):
        p = subprocess.run([binary, *args], cwd=work, env=environment,
                           text=True, capture_output=True, timeout=30)
        assert p.returncode == code, (args, p.returncode, p.stdout, p.stderr)
        assert snapshot(outside) == outside_before, p
        assert not list(work.rglob(".slay-????????????????????????????????")), "unexpected recovery staging"
        return p

    def bridge(path, ok, *, environment=env):
        p = run("--internal-v1", "remove", str(path), environment=environment)
        assert json.loads(p.stdout) is ok, p
        return p

    def batch(target, *, mode="--json", preview=False, ok=True):
        parent = target.parent
        flags = ["-d", str(parent), "-t", target.name, "-D", "-y", "--no-stats", mode]
        if preview:
            flags += ["--dry-run"]
        p = run(*flags, code=0 if ok else 1)
        rows = (json.loads(p.stdout)["results"] if mode == "--json"
                else [json.loads(line)["result"] for line in p.stdout.splitlines()])
        assert len(rows) == 1 and Path(rows[0]["path"]) == target, rows
        assert rows[0]["deletion"]["success"] is ok, rows
        if not ok:
            assert rows[0]["deletion"]["error"] == "Removal refused or incomplete", rows
        return p

    # Exercise both machine modes, real positive cleanup, and nontraversal
    # of directory/dangling symlinks. Cover several raw cursor blocks.
    for index, mode in enumerate(("--json", "--json-stream")):
        target = work / f"ok{index}" / "node_modules"
        (target / "nested").mkdir(parents=True)
        marker = target / "nested" / "marker"
        marker.write_bytes(b"generated file")
        (target / "nested" / "duplicate").hardlink_to(marker)
        (target / "outside-link").symlink_to(outside)
        (target / "dangling-link").symlink_to(base / "absent")
        for i in range(180):
            (target / "nested" / (f"{i:04d}-" + "x" * 72 + "-雪")).write_bytes(b"raw cursor")
        before = snapshot(target)
        batch(target, mode=mode, preview=True)
        assert snapshot(target) == before
        batch(target, mode=mode)
        assert not target.exists()
    print("PASS macOS JSON/NDJSON dry-run and real removal with nested links/hardlinks and raw directory cursor")

    # No-follow on ancestors, but explicit adapter leaf links are removed
    # as names (including dangling links), not used to reach their referents.
    alias = work / "alias"
    alias.symlink_to(outside)
    bridge(alias / "sentinel", False)
    assert alias.is_symlink()
    bridge(alias, True)
    assert not alias.is_symlink()
    dangling = work / "dangling"
    dangling.symlink_to(base / "absent")
    bridge(dangling, True)
    assert not dangling.is_symlink()
    regular = work / "file"
    regular.write_bytes(b"explicit file")
    bridge(regular, True)
    assert not regular.exists()
    bridge(regular, True)   # Genuine ENOENT is an adapter no-op.
    bridge(work / "missing-parent" / "child", True)
    assert not (work / "missing-parent").exists()
    print("PASS explicit bridge file/link/no-op and symlink-ancestor refusal")

    # All malformed/protected cases are synthetic paths, never actual home
    # or OS directories. Dot components are passed literally.
    protected = work / "protected" / "node_modules"
    protected.mkdir(parents=True)
    (protected / "keep").write_bytes(b"home marker")
    before = snapshot(protected)
    bridge(str(protected.parent) + "/./node_modules", False)
    bridge(str(protected) + "/../node_modules", False)
    bridge(str(protected.parent) + "//node_modules", False)
    protected_env = dict(env, HOME=str(protected), USERPROFILE=str(protected))
    bridge(protected, False, environment=protected_env)
    bridge(protected.parent, False, environment=protected_env)
    assert snapshot(protected) == before
    print("PASS raw path and synthetic home/ancestor protection")
    # HOME is a protection boundary, so absent/unresolvable environments
    # must not grant deletion. APFS normalization aliases are real native
    # object equality, not a lexical lowercased string comparison.
    no_home = dict(env)
    no_home.pop("HOME")
    bridge(protected, False, environment=no_home)
    unknown_home = dict(env, HOME=str(base / "missing-home"))
    bridge(protected, False, environment=unknown_home)
    assert snapshot(protected) == before
    nfc_parent = work / "caf\u00e9"
    nfd_parent = work / "cafe\u0301"
    unicode_home = nfc_parent / "home"
    unicode_home.mkdir(parents=True)
    (unicode_home / "keep").write_bytes(b"unicode home sentinel")
    assert os.path.samefile(nfc_parent, nfd_parent), "native canonical equivalence required"
    assert os.path.samefile(unicode_home, nfd_parent / "home")
    before_unicode = snapshot(nfc_parent)
    unicode_env = dict(env, HOME=str(unicode_home), USERPROFILE=str(unicode_home))
    bridge(nfd_parent / "home", False, environment=unicode_env)
    bridge(nfd_parent, False, environment=unicode_env)
    assert snapshot(nfc_parent) == before_unicode
    print("PASS native HOME and ancestor ID refusal through NFC/NFD alias, unknown HOME refusal")


    # Preflight refuses unsupported entries before mutating *any* child.
    target = work / "blocked" / "node_modules"
    target.mkdir(parents=True)
    (target / "keep").write_bytes(b"preflight sentinel")
    fifo = target / "fifo"
    os.mkfifo(fifo)
    before = snapshot(target)
    batch(target, preview=True, ok=False)
    batch(target, ok=False)
    bridge(target, False)
    assert snapshot(target) == before
    fifo.unlink()
    locked = target / "locked"
    locked.write_bytes(b"immutable marker")
    try:
        os.chflags(locked, stat.UF_IMMUTABLE)
        before = snapshot(target)
        batch(target, preview=True, ok=False)
        batch(target, ok=False)
        bridge(target, False)
        assert snapshot(target) == before
    finally:
        os.chflags(locked, 0)
    print("PASS FIFO and immutable-file preflight refusal before any mutation")

    # APFS can refuse malformed bytes at creation. If the filesystem accepts
    # them, test that the raw cursor refuses rather than skipping the name.
    invalid = os.fsencode(target) + b"/\xff-invalid"
    try:
        with open(invalid, "xb") as handle:
            handle.write(b"invalid-name sentinel")
    except OSError as exc:
        assert exc.errno in (errno.EINVAL, errno.EILSEQ), exc
        print(f"NOTE test volume rejected invalid UTF-8 name at creation; raw invalid-name mutation not exercised (errno={exc.errno})")
    else:
        # Snapshot the malformed name separately: Python text serialization
        # of the error is not needed; use exact byte list and contents.
        names = sorted(os.listdir(os.fsencode(target)))
        batch(target, preview=True, ok=False)
        batch(target, ok=False)
        bridge(target, False)
        assert sorted(os.listdir(os.fsencode(target))) == names
        with open(invalid, "rb") as handle:
            assert handle.read() == b"invalid-name sentinel"
        assert (target / "keep").read_bytes() == b"preflight sentinel"
        os.unlink(invalid)
        print("PASS malformed raw-name preflight refusal")

    # Deterministic partial failure: a writable target with a nonwritable
    # parent permits deleting its generated contents but denies final rmdir.
    # No mode changes or retries in the product; restore fixture mode ourselves.
    assert os.geteuid() != 0, "an unprivileged native runner is needed for the denial fixture"
    parent = work / "partial"
    target = parent / "cache"
    target.mkdir(parents=True)
    marker = target / "generated"
    marker.write_bytes(b"partial marker")
    parent.chmod(0o500)
    try:
        failure = bridge(target, False)
        assert "partial cleanup is possible" in failure.stderr, failure
        assert target.is_dir() and not marker.exists(), (target, failure)
    finally:
        parent.chmod(0o700)
    print("PASS partial failure reported honestly after actual native rmdir permission denial")

    # An interrupted Linux quarantine namespace is not an ordinary child
    # even if present under a newly selected Darwin target.
    reserved = base / "recovery-candidate"
    hold = reserved / ".slay-0123456789abcdef0123456789abcdef" / "item"
    hold.mkdir(parents=True)
    (hold / "keep").write_bytes(b"recovery sentinel")
    before = snapshot(reserved)
    bridge(reserved, False)
    assert snapshot(reserved) == before
    print("PASS reserved recovery namespace is preserved")

    # Captured scan identity is passed explicitly to the same Darwin guard
    # from a disposable Blood driver, without relying on a timing race.
    # Build only in generated scratch with the existing locked compiler.
    code = base / "driver-source"
    code.mkdir()
    for source in repo.glob("*.blood"):
        if source.name != "main.blood":
            shutil.copy2(source, code)
    shutil.copy2(repo / "package.lock", code)
    (code / "main.blood").write_text(r'''
namespace slay
fn version() -> str { "test" }
pub fn main() needs { std.sys.Fs, std.os.Libc, std.sys.Stdio, std.sys.Env } fails { std.sys.IoError } {
    provide { DarwinMountRead } {
    let argv = std.os.args()
    assert argv.len() == 1
    let base = argv[0]
    let root = "$base/stale"
    let target = "$root/cache"
    let old = identity(target)
    assert old.is_some()
    assert darwin_remove_checked(root, target, old, true)
    std.sys.Fs.rename(target, "$root/saved")?
    std.sys.Fs.rename("$root/replacement", target)?
    assert !darwin_remove_checked(root, target, old, false)
    let next = "$base/ancestor"
    let item = "$next/cache"
    let expected = identity(item)
    assert expected.is_some()
    std.sys.Fs.rename(next, "$base/ancestor-old")?
    std.sys.Fs.rename("$base/ancestor-replacement", next)?
    std.sys.Fs.rename("$base/ancestor-old/cache", item)?
    assert !darwin_remove_checked(next, item, expected, false)
    // A rename can update the child's ctime. Refresh ONLY the leaf's
    // metadata, keeping the old ancestor chain, to isolate the chain check.
    let .Some(prior) = expected else { assert false; return }
    let .Some(current) = identity(item) else { assert false; return }
    assert current.dev == prior.dev && current.ino == prior.ino
    let stale_chain = Identity { platform: .Darwin, parents: prior.parents.clone(), dev: current.dev, ino: current.ino, changed: current.changed }
    assert !darwin_remove_checked(next, item, .Some(stale_chain), false)
    let attached = "$base/absent-parent"
    let missing = "$attached/absent"
    let .Some(parts) = darwin_parts(missing) else { assert false; return }
    let .Some(captured) = identity(attached) else { assert false; return }
    let held = std.os.DirFd.open_dir_nofollow(attached) catch { _ => { assert false; return } }
    assert darwin_parent_attached(held, parts, parts.len()-1, captured.parents)
    let renamed = try {
        std.sys.Fs.rename(attached, "$base/absent-parent-old")?
        std.sys.Fs.rename("$base/absent-parent-new", attached)?
        true
    } catch { _ => false }
    let still_attached = darwin_parent_attached(held, parts, parts.len()-1, captured.parents)
    held.close_quiet()
    assert renamed && !still_attached
    std.sys.Stdio.write_out("stale cases passed\n")?
    }
}
''', encoding="utf-8")
    stale = base / "stale"
    (stale / "cache").mkdir(parents=True)
    (stale / "cache" / "keep").write_bytes(b"original")
    (stale / "replacement").mkdir()
    (stale / "replacement" / "keep").write_bytes(b"replacement")
    (base / "ancestor" / "cache").mkdir(parents=True)
    (base / "ancestor" / "cache" / "keep").write_bytes(b"moved original")
    (base / "ancestor-replacement").mkdir()
    # The original cache inode survives the ancestor change. A different
    # parent identity must alone be sufficient to refuse the stale request.
    moved_inode = (base / "ancestor" / "cache").stat().st_ino
    (base / "absent-parent").mkdir()
    (base / "absent-parent" / "keep").write_bytes(b"original parent")
    (base / "absent-parent-new").mkdir()
    (base / "absent-parent-new" / "keep").write_bytes(b"replacement parent")
    probe = base / "identity-probe"
    subprocess.run(["blood", "build", "--frozen", "-o", str(probe)],
                   cwd=code, check=True, timeout=300)
    result = subprocess.run([probe, str(base)], cwd=base, env=env, text=True,
                            capture_output=True, check=True, timeout=30)
    assert result.stdout == "stale cases passed\n", result
    assert (stale / "saved" / "keep").read_bytes() == b"original"
    assert (stale / "cache" / "keep").read_bytes() == b"replacement"
    assert (base / "ancestor" / "cache" / "keep").read_bytes() == b"moved original"
    assert (base / "ancestor" / "cache").stat().st_ino == moved_inode
    assert (base / "absent-parent-old" / "keep").read_bytes() == b"original parent"
    assert (base / "absent-parent" / "keep").read_bytes() == b"replacement parent"
    assert snapshot(outside) == outside_before
    assert list(base.rglob(".slay-*")) == [hold.parent]  # Only explicit recovery fixture.
    print("PASS stale captured target, swapped ancestor, detached absent-parent check")

print("PASS native Darwin trusted-workspace path-removal cases; no adversarial race claim")

