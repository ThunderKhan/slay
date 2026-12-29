"""Capture the pinned reference in an isolated Linux terminal and fixture."""
import fcntl
import json
import os
from pathlib import Path
import pty
import re
import select
import struct
import subprocess as sp
import sys
import tempfile
import termios
import time

HERE = Path(__file__).resolve().parent
REF = Path(sys.argv[1]).resolve()
PIN = 'ca908483869c51ccf81dcde05a717c165b053785'
CLI = ['node', str(REF / 'lib/cli.js')]


def inventory():
    src = REF / 'src'
    options = (src / 'constants/cli.constants.ts').read_text()
    groups = re.findall(r'arg: \[(.*?)\]', options)
    assert len(groups) == 22
    rows = {}
    for i, group in enumerate(groups):
        rows[f'T001.flag.{i:02}'] = re.findall("'([^']+)'", group)
    for ui in sorted((src / 'cli/ui/components').rglob('*.ui.ts')):
        body = ui.read_text()
        if 'readonly KEYS' in body:
            keys = body.split('readonly KEYS')[1].split('= {', 1)[1].split('\n  };')[0]
            for key in re.findall(r"^    ['\"]?([\w/?]+)['\"]?:", keys, re.M):
                ticket = 'T008' if ui.name == 'results.ui.ts' and key in 'space delete t return enter v a'.split() else 'T007'
                rows[f'{ticket}.{ui.stem}.{key}'] = key
    js = REF / 'lib/core/constants/profiles.constants.js'
    data = sp.check_output(['node', '--input-type=module', '-e',
        f'import {{BASE_PROFILES}} from {json.dumps(js.as_uri())};console.log(JSON.stringify(BASE_PROFILES))'])
    for profile, spec in json.loads(data).items():
        for i, rule in enumerate(spec['targets']):
            rows[f'T003.{profile}.{i:02}'] = rule
    for name in re.findall(r'\b[A-Z]\w+', (src / 'index.ts').read_text()):
        rows['T012.export.' + name] = name
    for test in sorted((REF / 'tests').rglob('*.test.ts')):
        rel = str(test.relative_to(REF))
        for i, match in enumerate(re.finditer(r"\b(?:it|test)\s*\(\s*(['\"`])(.+?)\1", test.read_text())):
            rows[f'T013.{rel}.{i:03}'] = match[2]
        rows['T013.suite.' + rel] = rel
    return rows


def terminal(env):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 32, 110, 0, 0))
    with sp.Popen(CLI, stdin=slave, stdout=slave, stderr=slave, env=env) as child:
        raw = b''
        try:
            for key in [b'/', b'app', b'\r', b'q']:
                limit = time.monotonic() + (2 if key == b'/' else .25)
                while time.monotonic() < limit:
                    if select.select([master], [], [], .05)[0]:
                        raw += os.read(master, 65536)
                assert child.poll() is None
                os.write(master, key)
            assert child.wait(timeout=5) == 0
            assert b'node_modules' in raw and b'\x1b[' in raw
            return {'keys': ['/', 'app', 'Enter', 'q'], 'rendered': 'node_modules', 'exit': 0}
        finally:
            if child.poll() is None:
                child.kill()
            os.close(master)
            os.close(slave)


def capture(root):
    fixture = json.loads((HERE / 'fixture.json').read_text())
    home = root / 'home'
    home.mkdir()
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), TERM='xterm')
    sentinel = root / 'sentinel'
    sentinel.write_text('keep')
    work = root / 'work'
    work.mkdir()
    os.chdir(work)
    for path in fixture['directories']:
        Path(path).mkdir(parents=True)
    for path, value in fixture['files'].items():
        Path(path).write_text(value)

    def snapshot():
        return {str(p): p.read_bytes() if p.is_file() else None for p in root.rglob('*')}

    before = snapshot()
    traces = {}
    for args in [['--version'], ['--help'], ['--invalid'], ['-p'], ['--json', '--no-stats'],
                 ['--json', '--no-stats', '-E', 'app'], ['-p', 'node', '-t', 'x'], ['-D']]:
        result = sp.run(CLI + args, env=env, capture_output=True, text=True, timeout=10)
        out = result.stdout.replace(str(work), '<root>')
        err = result.stderr.replace(str(work), '<root>')
        if '--json' in args:
            assert result.returncode == 0
            data = json.loads(out)
            expected = [] if '-E' in args else fixture['expected']
            assert [r['path'] for r in data['results']] == ['<root>/' + s for s in expected], data
            data['meta']['runDuration'] = '<elapsed>'
            out = data
        traces['T000.' + ' '.join(args)] = dict(exit=result.returncode, stdout=out, stderr=err)
    traces['T007.terminal'] = terminal(env)
    assert snapshot() == before
    return traces


if __name__ == '__main__':
    assert sp.check_output(['git', '-C', REF, 'rev-parse', 'HEAD'], text=True).strip() == PIN
    result = dict(pin=PIN, cases=inventory())
    with tempfile.TemporaryDirectory() as tmp:
        result['traces'] = capture(Path(tmp))
    print(json.dumps(result, indent=2, sort_keys=True))
