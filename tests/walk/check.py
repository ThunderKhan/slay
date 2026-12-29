import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'work'
    for child in ['app/node_modules/nested/node_modules', 'app/src', 'node_modules_backup',
                  '.git/node_modules', 'project/target', 'other/target', 'app/.next']:
        (root / child).mkdir(parents=True)
    (root / 'project/Cargo.toml').touch()
    (root / 'app/package.json').touch()
    (root / 'loop').symlink_to(root)
    outside = Path(tmp) / 'outside'
    (outside / 'node_modules').mkdir(parents=True)
    (root / 'link').symlink_to(outside)

    def scan(*args):
        result = subprocess.run([exe, *args], env=dict(os.environ, HOME=tmp), cwd=root,
                                capture_output=True, text=True, check=True, timeout=5)
        return sorted(str(Path(json.loads(s)).relative_to(root)) for s in result.stdout.splitlines())

    assert scan() == ['app/.next', 'app/node_modules']
    assert scan('-E', 'app') == []
    assert scan('-p', 'rust') == ['project/target']
    assert scan('-t', 'node_modules', '--no-ignore-default') == ['.git/node_modules', 'app/node_modules']
    assert scan('-E', str(root / 'app/.next')) == ['app/node_modules']
    assert (outside / 'node_modules').is_dir()
    denied = root / 'denied'
    denied.mkdir()
    denied.chmod(0)
    try:
        assert scan() == ['app/.next', 'app/node_modules']
    finally:
        denied.chmod(0o700)
    (root / r'a\b/node_modules').mkdir(parents=True)
    assert scan('-E', r'a\\b') == ['app/.next', 'app/node_modules']
    for bad in ['missing', 'app/package.json']:
        result = subprocess.run([exe, '-d', bad], cwd=root, env=dict(os.environ, HOME=tmp),
                                capture_output=True, timeout=5)
        assert result.returncode == 1 and b'directory' in result.stdout
    protected = Path(tmp) / '.config'
    (protected / 'node_modules').mkdir(parents=True)
    assert scan('-d', str(protected)) == []
    visible = subprocess.run([exe, '-d', str(protected), '--include-sensitive'],
                             env=dict(os.environ, HOME=tmp), cwd=root, capture_output=True,
                             check=True, text=True, timeout=5)
    assert json.loads(visible.stdout) == str(protected / 'node_modules')
    assert 'Contains user configuration data' in visible.stderr
    assert (protected / 'node_modules').is_dir()
    relative = subprocess.run([exe, '-d', '.config'], cwd=tmp, env=dict(os.environ, HOME='.'),
                              capture_output=True, timeout=5, check=True)
    assert relative.stdout == b''
