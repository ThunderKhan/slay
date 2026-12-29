from pathlib import Path
import os, sys, subprocess, tempfile

exe = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'work'
    target = root / 'app/node_modules'
    target.mkdir(parents=True)
    data = target / 'data'
    data.write_text('safe')
    sentinel = Path(tmp) / 'keep'
    sentinel.write_text('outside')
    (target / 'link').symlink_to(sentinel)
    def run(*args, answer='', code=0):
        p = subprocess.run([exe, '-D', *args], cwd=root, env=dict(os.environ, HOME=tmp),
                           text=True, capture_output=True, input=answer, timeout=5)
        assert p.returncode == code, p
        assert sentinel.read_text() == 'outside'
        return p.stdout
    run('-y', code=1)
    flags = ['-t', 'node_modules']
    assert 'Cancelled' in run(*flags, answer='no\n')
    assert 'would delete 1 folder' in run(*flags, '-y', '--dry-run')
    assert 'would delete 1 folder' in run(*flags, '-y', '--dry-run=false')
    assert data.read_text() == 'safe'
    assert 'deleted 1 folder' in run(*flags, answer='yes\n')
    assert not target.exists()
    target.mkdir()
    assert 'deleted 1 folder' in run(*flags, '-y')
    assert not target.exists()
    target.mkdir()
    os.mkfifo(target / 'special')
    (root / 'node_modules').mkdir()
    assert '1 failed' in run(*flags, '-y', code=1)
    assert (target / 'special').exists()
    (root / 'false/node_modules').mkdir(parents=True)
    assert 'would delete 1 folder' in run(*flags, '-d', 'false', '-y', '--dry-run')
    run(*flags, '--older-than', 'false', '-y', '--dry-run', code=1)
