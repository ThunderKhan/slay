"""Run against an already built checkout of the T000 oracle."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary, ref = map(lambda s: Path(s).resolve(), sys.argv[1:])
assert subprocess.check_output(['git','-C',ref,'rev-parse','HEAD'],text=True).strip() == 'ca908483869c51ccf81dcde05a717c165b053785'
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for p in ['app/node_modules','app/.next','backend/target','unused/target','lib/__pycache__']:
        (root / p).mkdir(parents=True)
    (root/'app/package.json').write_text('{}')
    (root/'backend/Cargo.toml').touch()
    def capture(cmd, options):
        p = subprocess.run([*cmd,'--json','--no-stats',*options], cwd=root, env=dict(os.environ,HOME=tmp), text=True, capture_output=True, timeout=10,check=True)
        assert not p.stderr,p.stderr
        result = json.loads(p.stdout)
        del result['meta']['runDuration']
        result['results'].sort(key=lambda r:r['path'])
        return result
    for options in [[], ['-p','rust'], ['-p','python,node'], ['-E','app'], ['-t','target'], ['-t','node_modules','-D','-y','--dry-run']]:
        expected = capture(['node',ref/'lib/cli.js'],options)
        actual = capture([binary],options)
        assert actual == expected,(options,actual,expected)
        print('PASS', options)

# Audit every frozen built-in rule through both public machine formats.
from profile_matrix import main as compare_profiles
compare_profiles(binary, ref)
