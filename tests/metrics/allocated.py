"""Verify size estimates against the pinned npkill runtime's filesystem semantics."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

# Node's Stats contract is portable; Python does not expose st_blocks on Windows.
USAGE_PROBE = """
const fs = require('node:fs');
const sizes = process.argv.slice(1).map(path => {
    const stat = fs.lstatSync(path);
    return typeof stat.blocks === 'number' ? 512 * stat.blocks : stat.size;
});
console.log(JSON.stringify(sizes));
"""


def check_allocated(command):
    with tempfile.TemporaryDirectory(dir=os.getenv('RUNNER_TEMP') or Path.cwd()) as tmp:
        root = Path(tmp).resolve()
        target = root / 'app' / 'node_modules'
        child = target / 'child'
        (child / 'empty').mkdir(parents=True)
        tiny, sparse, second_name = (target / name for name in ('tiny', 'sparse', 'second-name'))
        tiny.write_bytes(b'z')
        with sparse.open('wb') as f:
            f.truncate(4 * 1024 * 1024)
        os.link(tiny, second_name)
        try:
            (target / 'skip-link').symlink_to(child, target_is_directory=True)
        except OSError:
            if os.name != 'nt':
                raise  # Windows may require developer mode to make symlinks.
        blocks = json.loads(subprocess.check_output(
            ['node', '-e', USAGE_PROBE, tiny, sparse, second_name], text=True,
        ))
        result = subprocess.run(
            [*command, '--json', '--no-age'], cwd=root,
            env=dict(os.environ, HOME=tmp, USERPROFILE=tmp), text=True,
            capture_output=True, check=True, timeout=30,
        )
        rows = json.loads(result.stdout)['results']
        assert len(rows) == 1 and Path(rows[0]['path']).resolve() == target, rows
        # Charge both child directories but not the candidate root or symlink.
        expected = 2 * 4096 + sum(blocks)
        assert rows[0]['size'] == expected, (rows[0]['size'], expected, blocks)


if __name__ == '__main__':
    check_allocated(sys.argv[1:])
