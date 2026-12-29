"""Exercise explicit, local and home lookup without touching real settings."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()
for _ in range(2):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        cwd = home / 'project'
        cwd.mkdir()

        def check(args, valid):
            result = subprocess.run([binary, *args], env=dict(os.environ, HOME=tmp),
                                    cwd=cwd, capture_output=True, timeout=5)
            # T001 dispatches accepted requests to a temporary exit-2 scan stub.
            assert result.returncode == (2 if valid else 1), (args, result)

        (home / '.npkillrc').write_text('{"unknown":1}')
        check([], False)
        (cwd / '.npkillrc').write_text('{"defaultProfiles":["node"]}')
        check([], True)
        check(['--config', 'missing'], False)
        (cwd / 'override').write_text('{"profiles":{"x":{"description":"x","targets":[{}]}}}')
        check(['--config', 'override'], False)
        (cwd / '.npkillrc').write_text('{')
        check([], False)
        (cwd / 'override').write_text('{}')
        check(['--config', 'override'], True)
