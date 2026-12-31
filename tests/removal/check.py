"""Synthetic Linux removal checks; never use a user directory or workspace.

These independent snapshots observe retained names, identities and contents.
They do not establish custody under hostile concurrent ancestry/private-stage
mutation, stage-owner substitution or power-loss durability.
"""
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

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
pub fn main() needs { std.sys.Fs, std.os.Libc, std.sys.Random, std.sys.Stdio } fails { std.sys.IoError } {
    provide { LinuxRename } {
    let root = std.path.resolve("work")?
    let target = "$root/node_modules"
    let old = identity(target)
    std.sys.Fs.rename(root, "$root-old")?
    std.sys.Fs.rename("$root-alt", root)?
    std.sys.Fs.rename("$root-old/node_modules", target)?
    assert !remove_checked(root, target, old, false)
    std.sys.Fs.rename(target, "$root-old/node_modules")?
    std.sys.Fs.rename(root, "$root-alt")?
    std.sys.Fs.rename("$root-old", root)?
    let fresh = identity(target)
    assert remove_checked(root, target, fresh, true)
    assert std.sys.Fs.exists("$target/nested/item")?
    assert !remove_checked(root, root, identity(root), false)
    assert !remove_checked(root, "$root/../work/node_modules", old, false)
    assert !remove_checked(root, "$root/link", identity("$root/link"), false)
    std.sys.Fs.rename(target, "$root/saved")?
    std.sys.Fs.rename("$root/replacement", target)?
    assert !remove_checked(root, target, old, false)
    let current = identity("$root/saved")
    assert remove_checked(root, "$root/saved", current, false)
    assert !std.sys.Fs.exists("$root/saved")?
    assert !remove_checked(root, "$root/saved", current, false)
    // A new object was allocated while the old directory still existed.
    // Recreate its name, then retry with the old approval identity.
    std.sys.Fs.rename("$root/retry", "$root/saved")?
    assert !remove_checked(root, "$root/saved", current, false)
    assert std.sys.Fs.exists("$root/saved/retry-marker")?
    std.sys.Stdio.write_out("ok")?
    }
}
''')
    subprocess.run(['blood', 'build', '--frozen', '-o', str(base / 'probe')], cwd=code, check=True)
    work = base / 'work'
    (base / "work-alt").mkdir()
    nested = work / 'node_modules/nested'
    nested.mkdir(parents=True)
    (nested / 'item').write_text('data')
    (nested / 'dup').hardlink_to(nested / 'item')
    (work / 'replacement').mkdir()
    (work / 'replacement/keep').write_text('new')
    retry = work / 'retry'
    retry.mkdir()
    (retry / 'retry-marker').write_text('recreated name must survive')
    outside = base / 'outside'
    outside.mkdir()
    (outside / 'keep').write_text('safe')
    (outside / 'alias').hardlink_to(nested / 'item')
    (nested / 'link').symlink_to(outside)
    (work / 'link').symlink_to(outside)
    work_id = entry(work)
    alt_id = entry(base / "work-alt")
    before_work = inventory(work)
    before_outside = inventory(outside)
    assert before_work['node_modules']['id'] != before_work['retry']['id']
    assert before_outside['alias']['links'] == 3
    assert before_outside['alias']['id'] == before_work['node_modules/nested/item']['id']
    assert subprocess.check_output([base / 'probe'], cwd=base, timeout=10) == b'ok'
    assert entry(work) == work_id and entry(base / 'work-alt') == alt_id
    assert inventory(base / 'work-alt') == {}
    expected_work = relocate(before_work, [('replacement', 'node_modules'), ('retry', 'saved')],
                             omit=('node_modules',))
    assert inventory(work) == expected_work, 'ordinary removal or stale retry altered another entry'
    expected_outside = dict(before_outside)
    expected_outside['alias'] = dict(before_outside['alias'], links=1)
    assert inventory(outside) == expected_outside, 'outside sentinel or hardlink referent changed'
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
    assert !remove_checked(root, target, identity(target), false)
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
