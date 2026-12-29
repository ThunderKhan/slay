"""Portable read-only smoke test. No symlink or elevated privileges required."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    target = root / "project/node_modules"
    target.mkdir(parents=True)
    (target/'marker').write_text('preserve')
    for mode in ['--json', '--json-stream']:
        process = subprocess.run([binary, mode, '--no-stats'], cwd=root,
                                 env=dict(os.environ,HOME=str(root),USERPROFILE=str(root)),
                                 check=True, capture_output=True, encoding="utf-8",timeout=15)
        data = json.loads(process.stdout)
        rows = data['results'] if mode == '--json' else [data['result']]
        assert [Path(r['path']).resolve() for r in rows] == [target],rows
        assert (target/'marker').read_text() == 'preserve'
