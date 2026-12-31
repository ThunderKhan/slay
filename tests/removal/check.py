"""Synthetic Linux removal checks; never use a user directory or workspace.

These independent snapshots observe retained names, identities and contents.
They do not establish custody under hostile concurrent ancestry/private-stage
mutation, stage-owner substitution or power-loss durability.
"""
import json
import os
from pathlib import Path
import re
import select
import shutil
import stat
import subprocess
import sys
import tempfile
import time

if not sys.platform.startswith("linux") or not __debug__:
    raise RuntimeError("native unoptimized Linux fixture only")


def entry(path):
    """Observe a known disposable entry without traversing a link."""
    st = path.lstat()
    info = {"id": (st.st_dev, st.st_ino),
            "mode": stat.S_IMODE(st.st_mode), "owner": (st.st_uid, st.st_gid)}
    if stat.S_ISDIR(st.st_mode):
        return dict(info, kind="directory")
    if stat.S_ISREG(st.st_mode):
        return dict(info, kind="file", links=st.st_nlink, data=path.read_bytes())
    if stat.S_ISLNK(st.st_mode):
        return dict(info, kind="symlink", target=os.readlink(path))
    raise AssertionError(f"unexpected fixture entry type: {path}")


def inventory(root):
    """Every exact relative name; do not follow nested or external links."""
    assert entry(root)["kind"] == "directory"
    found = {}
    def visit(directory):
        for path in directory.iterdir():
            key = path.relative_to(root).as_posix()
            info = entry(path)
            assert key not in found
            found[key] = info
            if info["kind"] == "directory":
                visit(path)
    visit(root)
    return found


def relocate(before, moves, omit=()):
    """Expected fixture names after explicitly specified renames/removal."""
    result = {}
    for key, info in before.items():
        if any(key == old or key.startswith(old + "/") for old in omit):
            continue
        for old, new in moves:
            if key == old or key.startswith(old + "/"):
                key = new + key[len(old):]
                break
        assert key not in result, key
        result[key] = info
    return result


def receive(probe, label):
    """Read one fixed checkpoint, with a bounded wait."""
    limit = time.monotonic() + 10
    line = b""
    while not line.endswith(b"\n"):
        remain = limit - time.monotonic()
        assert remain > 0 and select.select([probe.stdout], [], [], remain)[0], label
        data = os.read(probe.stdout.fileno(), 256)
        assert data, f"fixture probe exited before {label}"
        line += data
        assert len(line) <= 256, line
    assert line == (label + "\n").encode("ascii"), (label, line)


def check_phase(probe, fixture, label, expected):
    receive(probe, label)
    assert inventory(fixture) == expected, f"unexpected fixture mutation at {label}"
    # The generated test-only probe is blocked here until the independent
    # inventory agrees. It cannot hide an earlier change with later cleanup.
    probe.stdin.write(b"!")
    probe.stdin.flush()
    print(f"PASS exact synthetic snapshot: {label}", flush=True)


with tempfile.TemporaryDirectory(prefix="slay-linux-removal-") as tmp:
    base = Path(tmp).resolve(strict=True)
    code = base / "code"
    code.mkdir()
    for source in Path.cwd().glob('*.blood'):
        if source.name != 'main.blood':
            shutil.copy(source, code)
    shutil.copy(Path.cwd() / "package.lock", code)
    (code / "main.blood").write_text(r'''
namespace slay
fn version() -> str { "test" }
// This handshake exists only in a generated disposable fixture probe.
fn fixture_checkpoint(label: str) needs { std.sys.Stdio } fails { std.sys.IoError } {
    std.sys.Stdio.write_out("$label\n")?
    let ack = std.bytes.Bytes.new()
    assert std.sys.Stdio.read_in_max(mut ack, 1)? == 1
    assert (ack.to_str() ?? "") == "!"
}
pub fn main() needs { std.sys.Fs, std.os.Libc, std.sys.Random, std.sys.Stdio } fails { std.sys.IoError } {
    provide { LinuxRename } {
    let root = std.path.resolve("work")?
    let target = "$root/node_modules"
    let old = identity(target)
    std.sys.Fs.rename(root, "$root-old")?
    std.sys.Fs.rename("$root-alt", root)?
    std.sys.Fs.rename("$root-old/node_modules", target)?
    assert !linux_remove_checked(root, target, old, false)
    fixture_checkpoint("ancestor-swap-refused")?
    std.sys.Fs.rename(target, "$root-old/node_modules")?
    std.sys.Fs.rename(root, "$root-alt")?
    std.sys.Fs.rename("$root-old", root)?
    fixture_checkpoint("ancestor-restored")?
    let fresh = identity(target)
    assert linux_remove_checked(root, target, fresh, true)
    assert std.sys.Fs.exists("$target/nested/item")?
    fixture_checkpoint("dry-run")?
    assert !linux_remove_checked(root, root, identity(root), false)
    fixture_checkpoint("root-refused")?
    assert !linux_remove_checked(root, "$root/../work/node_modules", old, false)
    fixture_checkpoint("dot-refused")?
    assert !linux_remove_checked(root, "$root/link", identity("$root/link"), false)
    fixture_checkpoint("link-refused")?
    std.sys.Fs.rename(target, "$root/saved")?
    std.sys.Fs.rename("$root/replacement", target)?
    assert !linux_remove_checked(root, target, old, false)
    fixture_checkpoint("stale-target-refused")?
    let current = identity("$root/saved")
    assert linux_remove_checked(root, "$root/saved", current, false)
    assert !std.sys.Fs.exists("$root/saved")?
    fixture_checkpoint("approved-removal")?
    assert !linux_remove_checked(root, "$root/saved", current, false)
    fixture_checkpoint("absent-retry-refused")?
    // A new object was allocated while the old directory still existed.
    // Recreate its name, then retry with the old approval identity.
    std.sys.Fs.rename("$root/retry", "$root/saved")?
    fixture_checkpoint("recreated-name")?
    assert !linux_remove_checked(root, "$root/saved", current, false)
    assert std.sys.Fs.exists("$root/saved/retry-marker")?
    fixture_checkpoint("stale-recreated-refused")?
    std.sys.Stdio.write_out("ok\n")?
    }
}
''')
    subprocess.run(['blood', 'build', '--frozen', '-o', str(base / 'probe')], cwd=code, check=True)
    fixture = base / 'normal'
    fixture.mkdir()
    work = fixture / 'work'
    (fixture / "work-alt").mkdir()
    nested = work / 'node_modules/nested'
    nested.mkdir(parents=True)
    (nested / 'item').write_text('data')
    (nested / 'dup').hardlink_to(nested / 'item')
    (work / 'replacement').mkdir()
    (work / 'replacement/keep').write_text('new')
    retry = work / 'retry'
    retry.mkdir()
    (retry / 'retry-marker').write_text('recreated name must survive')
    outside = fixture / 'outside'
    outside.mkdir()
    (outside / 'keep').write_text('safe')
    (outside / 'alias').hardlink_to(nested / 'item')
    (nested / 'link').symlink_to(outside)
    (work / 'link').symlink_to(outside)
    before = inventory(fixture)
    assert before['work/node_modules']['id'] != before['work/retry']['id']
    assert before['outside/alias']['links'] == 3
    assert before['outside/alias']['id'] == before['work/node_modules/nested/item']['id']
    # Keep the target's identity/name through the first deliberate ancestor
    # swap, while the parent identity at the visible root changes.
    ancestor_swapped = relocate(before, [('work/node_modules', 'work/node_modules'),
                                         ('work', 'work-old'), ('work-alt', 'work')])
    target_swapped = relocate(before, [('work/node_modules', 'work/saved'),
                                       ('work/replacement', 'work/node_modules')])
    removed = relocate(target_swapped, [], omit=('work/saved',))
    removed['outside/alias'] = dict(before['outside/alias'], links=1)
    recreated = relocate(removed, [('work/retry', 'work/saved')])
    with subprocess.Popen([base / 'probe'], cwd=fixture,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as probe:
        try:
            for label, expected in (
                    ('ancestor-swap-refused', ancestor_swapped),
                    ('ancestor-restored', before),
                    ('dry-run', before),
                    ('root-refused', before),
                    ('dot-refused', before),
                    ('link-refused', before),
                    ('stale-target-refused', target_swapped),
                    ('approved-removal', removed),
                    ('absent-retry-refused', removed),
                    ('recreated-name', recreated),
                    ('stale-recreated-refused', recreated)):
                check_phase(probe, fixture, label, expected)
            receive(probe, 'ok')
            assert probe.wait(timeout=10) == 0
            assert not probe.stdout.read() and not probe.stderr.read()
        finally:
            # A failing snapshot leaves the disposable probe blocked before
            # its next operation. Stop it instead of allowing more cleanup.
            if probe.poll() is None:
                probe.kill()
                probe.wait(timeout=10)
    assert inventory(fixture) == recreated
    print("PASS exact synthetic normal-tree inventory, outside alias and stale-identity recreated-name refusal")

    # Inject swaps in the disposable build only, precisely between check
    # and rename. Verify the complete fixture, not just the staged replacement.
    original = (code / 'removal.blood').read_text()
    for mode in ['outer', 'leaf']:
        if mode == 'outer':
            marker = '    move_new(parent, name, stage,'
            handle = 'parent'
        else:
            marker = '    move_new(fd, name, stage,'
            handle = 'fd'
        hook = f'''    {handle}.rename_at_bytes(std.bytes.of_str(name), {handle}, std.bytes.of_str("original"))?
    {handle}.rename_at_bytes(std.bytes.of_str("replacement"), {handle}, std.bytes.of_str(name))?
'''
        if mode == 'leaf':
            hook = hook.replace('fd.rename_at_bytes(std.bytes.of_str("replacement")', 'stage.rename_at_bytes(std.bytes.of_str("replacement")')
        assert original.count(marker) == 1
        patched = original.replace(marker, hook + marker)
        if mode == 'leaf':
            injection = '    parent.rename_at_bytes(std.bytes.of_str("replacement"), stage, std.bytes.of_str("replacement"))?\n'
            patched = patched.replace('    let held = stage.open_dir_at_nofollow', injection + '    let held = stage.open_dir_at_nofollow')
        (code / 'removal.blood').write_text(patched)
        (code / 'main.blood').write_text(r'''
namespace slay
fn version() -> str { "test" }
pub fn main() needs { std.sys.Fs, std.os.Libc, std.sys.Random, std.sys.Stdio } fails { std.sys.IoError } {
    provide { LinuxRename } {
    let root = std.path.resolve("work")?
    let target = "$root/cache"
    assert !linux_remove_checked(root, target, identity(target), false)
    }
}
''')
        subprocess.run(['blood', 'build', '--frozen', '-o', str(base / 'probe')], cwd=code, check=True)
        case = base / mode
        directory = case / 'work/cache'
        directory.mkdir(parents=True)
        (directory / 'data').write_text('original')
        if mode == 'outer':
            replacement = directory.parent / 'replacement'
            replacement.mkdir()
            (replacement / 'keep').write_text('safe')
        else:
            (directory.parent / 'replacement').write_text('safe')
        outside_case = case / 'outside'
        outside_case.mkdir()
        (outside_case / 'marker').write_bytes(b'outside sentinel\x00\xff')
        before = inventory(case)
        result = subprocess.run([base / 'probe'], cwd=case, check=True, capture_output=True, text=True)
        diagnostics = re.findall(r'Inspect (.*) for item and pending', result.stderr)
        assert len(diagnostics) == 1, result.stderr
        path = Path(json.loads(diagnostics[0]))
        assert path.is_absolute() and path.parent == case / 'work'
        assert re.fullmatch(r'\.slay-[0-9a-f]{32}', path.name)
        stage_key = path.relative_to(case).as_posix()
        after = inventory(case)
        stage_entry = after.pop(stage_key)
        assert stage_entry['kind'] == 'directory'
        assert stage_entry['owner'][0] == os.geteuid() and stage_entry['mode'] & 0o077 == 0
        if mode == 'outer':
            # The original remains at "original"; the swapped-in directory
            # was moved but not deleted and has the same native identity.
            moves = [('work/cache', 'work/original'),
                     ('work/replacement', stage_key + '/item')]
        else:
            # Verify both exact names and identities; sorted content alone
            # could miss a lost name, exchanged identity or wrong stage slot.
            moves = [('work/cache/data', stage_key + '/item/original'),
                     ('work/cache', stage_key + '/item'),
                     ('work/replacement', stage_key + '/pending')]
        expected = relocate(before, moves)
        assert after == expected, (mode, sorted(expected), sorted(after))
        print(f"PASS {mode} swap refused; exact recovery names, original/replacement IDs and outside bytes preserved")
