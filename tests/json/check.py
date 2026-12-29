from pathlib import Path
import json, os, subprocess, sys, tempfile

exe = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    def run(*args, code=0):
        p = subprocess.run([exe,*args], cwd=root, env=dict(os.environ, HOME=tmp),
                           text=True, capture_output=True, timeout=5)
        assert p.returncode == code and '\x1b' not in p.stdout, p
        return p
    assert json.loads(run('--json').stdout)['results'] == []
    assert run('--json-stream').stdout == ''
    for name in ['alpha', 'b"eta']:
        (root / name / 'node_modules').mkdir(parents=True)
    data = json.loads(run('--json','--no-stats','-s','path').stdout)
    assert data['version'] == 1 and data['meta']['resultsCount'] == 2
    assert data['meta']['runDuration'] >= 0
    stream = [json.loads(s) for s in run('--json-stream','--no-stats').stdout.splitlines()]
    assert sorted([s['result'] for s in stream], key=lambda r:r['path']) == data['results']
    assert all(r['size'] is None and r['projectModificationTime'] is None for r in data['results'])
    args = ['-D','-t','node_modules','-y','--dry-run','--json']
    assert all(r['deletion']['success'] for r in json.loads(run(*args).stdout)['results'])
    os.mkfifo(root / 'alpha/node_modules/block')
    assert not all(r['deletion']['success'] for r in json.loads(run(*args,code=1).stdout)['results'])
    bad = run('--json', '-d', 'absent', code=1)
    assert bad.stdout == '' and json.loads(bad.stderr)['error'] is True
    for opts in [['-d', '--json'], ['--json-stream', '-d']]:
        bad = run(*opts, '--dry-run', code=1)
        assert bad.stdout == '' and json.loads(bad.stderr)['error'] is True
