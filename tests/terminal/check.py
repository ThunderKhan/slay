import os
from pathlib import Path
import pty
import select
import struct
import sys
import tempfile
import termios
import fcntl
import time
import signal

binary = str(Path(sys.argv[1]).resolve())
with tempfile.TemporaryDirectory() as tmp:
    for name in ['alpha', 'beta']:
        (Path(tmp) / name / 'node_modules').mkdir(parents=True)
    opener = Path(tmp) / 'xdg-open'
    opener.write_text('#!/bin/sh\nprintf %s "$1" > opened\n')
    opener.chmod(0o700)
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(tmp)
        os.environ['HOME'] = tmp
        os.environ['PATH'] = tmp
        os.execv(binary, [binary, '-s', 'path'])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 32, 100, 0, 0))
    initial = termios.tcgetattr(fd)

    def frame(key, text):
        if key:
            os.write(fd, key)
        buf = b''
        limit = time.monotonic() + 3
        while text not in buf and time.monotonic() < limit:
            if select.select([fd], [], [], .1)[0]:
                buf += os.read(fd, 8192)
        assert text in buf, buf
        return buf

    try:
        frame(b'', b'beta')
        frame(b'j', b'beta')
        frame(b'l', b'Modified')
        frame(b'/beta\ro', b'1 matches')
        assert (Path(tmp) / 'opened').read_text() == str(Path(tmp) / 'beta')
        frame(b"t \r", b"Delete permanently: 1 requested")
        frame(b"n \ry", b"Cancelled")
        assert (Path(tmp) / "beta/node_modules").is_dir()
        frame(b" \r", b"Delete permanently: 1 requested")
        frame(b"y", b"Done: deleted 1 folder")
        assert not (Path(tmp) / "beta/node_modules").exists()
        assert (Path(tmp) / "alpha/node_modules").is_dir()
        frame(b'?', b'PgUp')
        frame(b'\x03', b'\x1b[?1049l')
        assert termios.tcgetattr(fd) == initial
        assert os.waitpid(pid, 0)[1] == 0
        pid = 0
    finally:
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        os.close(fd)
