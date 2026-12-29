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

        # Check distinct candidates as well as the aggregate above: incorrect
        # estimates on two file types cannot cancel each other out.
        per_file = {}
        for proj, data in [('empty', b''), ('tiny', b'x'), ('dense', bytes(range(256)) * 16 + b'x')]:
            candidate = root / proj / 'node_modules'
            candidate.mkdir(parents=True)
            leaf = candidate / 'file'
            leaf.write_bytes(data)
            per_file[candidate] = leaf
        hole_candidate = root / 'hole' / 'node_modules'
        hole_candidate.mkdir(parents=True)
        hole = hole_candidate / 'file'
        with hole.open('wb') as stream:
            if os.name == 'nt':
                # truncate alone does not mark a file sparse on NTFS.
                import ctypes
                from ctypes import wintypes
                import msvcrt
                control = ctypes.WinDLL('kernel32', use_last_error=True).DeviceIoControl
                control.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPVOID,
                                    wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                    ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
                control.restype = wintypes.BOOL
                count = wintypes.DWORD()
                # FSCTL_SET_SPARSE, no input buffer: set the sparse attribute.
                if not control(msvcrt.get_osfhandle(stream.fileno()), 0x900C4,
                               None, 0, None, 0, ctypes.byref(count), None):
                    error = ctypes.get_last_error()
                    if error not in {1, 50}:  # invalid function / not supported
                        raise ctypes.WinError(error)
                    print('Filesystem does not support explicitly sparse files.', file=sys.stderr)
            stream.truncate(4 * 1024 * 1024)
        per_file[hole_candidate] = hole
        values = json.loads(subprocess.check_output(
            ['node', '-e', USAGE_PROBE, *per_file.values()], text=True,
        ))
        observed = subprocess.run(
            [*command, '--json', '--no-age'], cwd=root,
            env=dict(os.environ, HOME=tmp, USERPROFILE=tmp), text=True,
            capture_output=True, check=True, timeout=30,
        )
        actual = {Path(row['path']).resolve(): row['size']
                  for row in json.loads(observed.stdout)['results']}
        assert actual == {target: expected, **dict(zip(per_file, values))}, (actual, values)


if __name__ == '__main__':
    check_allocated(sys.argv[1:])
