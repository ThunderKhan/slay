"""Test only the removal core in an isolated copy with a fixture entry point."""
from pathlib import Path
import tempfile
import subprocess
import shutil

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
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
    assert !remove_checked(root, "$root/saved", current, false)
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
    outside = base / 'outside'
    outside.mkdir()
    (outside / 'keep').write_text('safe')
    (nested / 'link').symlink_to(outside)
    (work / 'link').symlink_to(outside)
    assert subprocess.check_output([base / 'probe'], cwd=base, timeout=10) == b'ok'
    assert not (work / 'saved').exists()
    assert (outside / 'keep').read_text() == 'safe'
    assert (work / 'node_modules/keep').read_text() == 'new'

    # Inject swaps in the disposable build only, precisely between check
    # and rename. A replacement must survive and be locatable by the caller.
    import json
    import re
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
        result = subprocess.run([base / 'probe'], cwd=case, check=True, capture_output=True, text=True)
        path = Path(json.loads(re.search(r'Inspect (.*) for item', result.stderr)[1]))
        assert path.parent == case / 'work'
        if mode == 'outer':
            assert (path / 'item/keep').read_text() == 'safe'
        else:
            assert sorted(p.read_text() for p in path.rglob('*') if p.is_file()) == ['original', 'safe']
