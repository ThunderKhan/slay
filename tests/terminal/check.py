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

def start(binary, cwd, cols, private_path=False):
    # Block exec until the parent has captured the original termios state.
    read, write = os.pipe()
    pid, fd = pty.fork()
    if pid == 0:
        try:
            os.close(write)
            if os.read(read, 1) != b'1':
                os._exit(127)
            os.close(read)
            os.chdir(cwd)
            env = dict(os.environ, HOME=cwd)
            if private_path:
                env['PATH'] = cwd
            os.execve(binary, [binary, '-s', 'path'], env)
        finally:
            os._exit(127)
    os.close(read)
    try:
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 32, cols, 0, 0))
        initial = termios.tcgetattr(fd)
        os.write(write, b'1')
    finally:
        os.close(write)
    return pid, fd, initial


def wait_for_exit(pid):
    # The alternate-screen marker precedes mode restoration in terminal.blood.
    # Reap the process before asserting termios; a stalled quit must still fail.
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        child, status = os.waitpid(pid, os.WNOHANG)
        if child:
            return os.waitstatus_to_exitcode(status)
        time.sleep(.01)
    raise AssertionError('terminal did not exit')


binary = str(Path(sys.argv[1]).resolve())
with tempfile.TemporaryDirectory() as tmp:
    for name in ['alpha', 'beta']:
        (Path(tmp) / name / 'node_modules').mkdir(parents=True)
    opener = Path(tmp) / 'xdg-open'
    opener.write_text('#!/bin/sh\nprintf %s "$1" > opened\n')
    opener.chmod(0o700)
    pid, fd, initial = start(binary, tmp, 100, private_path=True)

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
        frame(b'q', b'2 matches')
        frame(b'/beta\ro', b'1 matches')
        assert (Path(tmp) / 'opened').read_text() == str(Path(tmp) / 'beta')
        frame(b"t \r", b"Delete permanently: 1 requested")
        frame(b"n \ry", b"Cancelled")
        assert (Path(tmp) / "beta/node_modules").is_dir()
        frame(b" \r", b"Delete permanently: 1 requested")
        frame(b"y", b"Done: deleted 1 folder")
        assert not (Path(tmp) / "beta/node_modules").exists()
        assert (Path(tmp) / "alpha/node_modules").is_dir()
        # A path can be recreated between frames. A completed result must
        # never turn into a confirmation for the replacement, alone or in bulk.
        (Path(tmp) / 'beta/node_modules').mkdir()
        replacement = Path(tmp) / 'beta/node_modules/keep'
        replacement.write_text('new identity')
        assert b'[deleted]' in frame(b't ', b'[deleted]')
        after = frame(b'ta\ry', b'Selected: 0')
        assert b'requested' not in after and replacement.read_text() == 'new identity'
        frame(b'?', b'PgUp')
        frame(b'\x03', b'\x1b[?1049l')
        status = wait_for_exit(pid)
        pid = 0
        assert status == 0
        assert termios.tcgetattr(fd) == initial
    finally:
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)
        os.close(fd)

# Exercise session-only option changes against a real CLI. Test data and the
# terminal are private to this child; not one action targets the checkout.
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / 'alpha/node_modules').mkdir(parents=True)
    (root / 'zeta/node_modules').mkdir(parents=True)
    (root / 'zeta/node_modules/payload').write_bytes(b'z' * (2 << 20))
    (root / 'good/.next').mkdir(parents=True)
    (root / 'good/package.json').write_text('{}')
    (root / 'bad/.next').mkdir(parents=True)
    (root / '.config/node_modules').mkdir(parents=True)
    (root / 'other/cache').mkdir(parents=True)
    (root / 'root-link').symlink_to(root / 'other', target_is_directory=True)
    pid, fd, initial = start(binary, tmp, 120)

    def screen(keys=b''):
        if keys:
            os.write(fd, keys)
        buf = b''
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if select.select([fd], [], [], .12)[0]:
                buf += os.read(fd, 1 << 17)
            elif b'\x1b[2J' in buf:
                break
        assert b'\x1b[2J' in buf, (keys, buf)
        return buf.rsplit(b'\x1b[2J', 1)[-1]

    def show(keys, expected):
        data = screen(keys)
        assert expected in data, (keys, expected, data)
        return data

    def row(frame, project, target):
        # The table exposes project and target in separate columns; a match
        # must occur on one actual result row, not in the filter or scope.
        return any(b'[ ]' in line and target in line and project in line for line in frame.splitlines())

    try:
        show(b'', b'3 matches')
        filtered = show(b'/(ALPHA|ZeTa)/node_modul[e]s$\r', b'2 matches')
        assert row(filtered, b'alpha', b'node_modules') and row(filtered, b'zeta', b'node_modules')
        assert not row(filtered, b'good', b'.next')
        show(b'/\x1b', b'3 matches')
        show(b'/[\r', b'0 matches')
        show(b'/\x1b', b'3 matches')
        show(b'e', b'No errors!')
        show(b'e', b'3 matches')
        show(b'h', b'> Sensitive results')
        show(b' ', b'Sensitive results: "on"')
        data = show(b'l', b'4 matches')
        assert row(data, b'.config', b'node_modules')
        show(b'h ', b'Sensitive results: "off"')
        data = show(b'l', b'3 matches')
        assert not row(data, b'.config', b'node_modules')
        show(b'h', b'> Sensitive results')
        show(b'h', b'Help')
        show(b'\x1b[B', b'Quick Reference')
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 7, 100, 0, 0))
        show(b'\x1b[F', b'h: options')
        show(b'\x1b[H', b'j/k or arrows')
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 32, 120, 0, 0))
        show(b'l', b'Options')
        show(b'j\r', b'Sort by: "size"')
        data = show(b'l', b'3 matches')
        assert data.index(b'zeta') < data.index(b'alpha'), data
        show(b't ', b'Selected: 1')
        show(b'hj ', b'Dry-run: "on"')
        data = show(b'l', b'3 matches')
        assert b'Selected:' not in data, data
        show(b' ', b'Dry run: 1 requested')
        show(b'y', b'Dry run: would delete 1')
        assert (root / 'zeta/node_modules').is_dir()
        data = show(b' ', b'[simulated]')
        assert b'requested' not in data
        show(b'jt ', b'Selected: 1')
        show(b'hj\r', b'Editing:')
        show(b'\x15bad*\r', b'Invalid exclusion pattern')
        show(b'\x15alpha\r', b'Exclude: "alpha"')
        data = show(b'l', b'2 matches')
        assert not row(data, b'alpha', b'node_modules') and b'Selected: 1' not in data
        show(b'hj\r', b'Size unit: "mb"')
        show(b'\r', b'Size unit: "gb"')
        show(b'l', b'0.00 GB')
        show(b'hj\r', b'Editing:')
        show(b'\x15not-a-directory\r', b'Expected an accessible directory')
        show(b'\x1b', b'Options')
        show(b'l', b'2 matches')
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 7, 120, 0, 0))
        show(b'e', b'Invalid exclusion pattern')
        show(b'e', b'Expected an accessible directory')
        show(b'e', b'2 matches')
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 32, 120, 0, 0))
        show(b'h\r', b'Editing:')
        show(b'\x15root-link\r', b'Expected an accessible directory')
        show(b'\x1b', b'Options')
        data = show(b'l', b'2 matches')
        assert row(data, b'zeta', b'node_modules'), data
        show(b'hj\r', b'Editing:')
        show(b'\x15.next,cache\r', b'Targets: ".next,cache"')
        data = show(b'l', b'2 matches')
        assert row(data, b'good', b'.next') and row(data, b'other', b'cache') and not row(data, b'bad', b'.next'), data
        show(b'hk\r', b'Editing:')
        show(b'\x15other\r', b'Options')
        data = show(b'l', b'1 matches')
        assert (b'/other' in data and row(data, b'.', b'cache') and not row(data, b'good', b'.next')), data
        # Result-mode commands bundled behind a modal exit must be discarded.
        show(b'h', b'Options')
        data = show(b'l y', b'1 matches')
        assert b'confirm' not in data and (root / 'other/cache').is_dir()
        frame(b'q', b'\x1b[?1049l')
        status = wait_for_exit(pid)
        pid = 0
        assert status == 0
        assert termios.tcgetattr(fd) == initial
    finally:
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)
        os.close(fd)

# These programs take the same built binary, create fresh private trees and
# check terminal restoration; do not let a passing legacy suite skip new UI.
import subprocess
for suite in ("interactions.py", "layout.py", "input_fragments.py"):
    subprocess.run([sys.executable, str(Path(__file__).with_name(suite)), binary], check=True)
