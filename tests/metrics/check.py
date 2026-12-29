import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for name, size, timestamp in [('a', 1024, 1500000000), ('b', 1048576, 1400000000), ('c', 1024, None)]:
        target = root / name / 'node_modules'
        target.mkdir(parents=True)
        (target / 'data').write_bytes(bytes(size))
        if timestamp:
            source = target.parent / 'app.js'
            source.touch()
            os.utime(source, (timestamp, timestamp))

    def check(options, order, sizes):
        result = subprocess.run([binary, *options.split()], cwd=tmp, env=dict(os.environ, HOME=tmp),
                                text=True, capture_output=True, check=True, timeout=5)
        assert [Path(json.loads(p)).parent.name for p in result.stdout.splitlines()] == list(order), result
        assert result.stderr.splitlines() == sizes, result

    check('-s size', 'bac', ['1 MB', '0 MB', '0 MB'])
    check('-s age --no-size', 'bac', [])
    check('-s path --no-stats', 'abc', [])
    check('--older-than 1 -s path --no-size', 'ab', [])

# The same fixture also runs standalone on Windows and macOS.
from allocated import check_allocated
check_allocated([str(binary)])
