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
    (code / "main.blood").write_text(r'''
namespace slay
fn version() -> str { "test" }
pub fn main() needs { std.sys.Fs, std.os.Libc, std.sys.Random, std.sys.Stdio } fails { std.sys.IoError } {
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
''')
    subprocess.run(['blood', 'build', '-o', str(base / 'probe')], cwd=code, check=True)
    work = base / 'work'
    (base / "work-alt").mkdir()
    nested = work / 'node_modules/nested'
    nested.mkdir(parents=True)
    (nested / 'item').write_text('data')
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
