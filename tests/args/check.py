"""Compare stdout, stderr and status on fresh, isolated fixtures."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()
reference = json.loads((Path(__file__).parents[1] / 'foundation/reference.json').read_text())
for args in ['-p', '--invalid', '-D', '-p node -t x', '--version', '--help']:
    trace = reference['traces']['T000.' + args]
    expected = trace['stdout'].replace('v1.0.0', 'v0.1.0').replace('NPKILL', 'SLAY').replace('Npkill', 'Slay').replace('npkill', 'slay').replace('.slayrc', '.npkillrc')
    for _ in range(2):
        with tempfile.TemporaryDirectory() as root:
            p = subprocess.run([binary, *args.split()], cwd=root, env=dict(os.environ, HOME=root),
                               encoding="utf-8", capture_output=True, timeout=5)
            assert p.returncode == trace['exit'] and p.stderr == trace['stderr'], (args, p)
            assert [s.rstrip() for s in p.stdout.splitlines()] == [s.rstrip() for s in expected.splitlines()], args
            assert not list(Path(root).iterdir())
