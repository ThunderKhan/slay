"""Real PTY color policy and an optional genuine fixture capture. No deletions."""
import argparse
import errno
import fcntl
import json
import os
from pathlib import Path
import pty
import re
import select
import signal
import struct
import subprocess
import tempfile
import termios
import time

SGR = re.compile(rb'\x1b\[[0-9;]*m')
CLEAR = b'\x1b[H\x1b[2J'
ANSI = b'\x1b'
BRAND = b'\x1b[1;38;2;245;233;222;48;2;165;29;53m'
FOCUS = b'\x1b[1;38;2;255;239;230;48;2;108;27;42m'
WARN = b'\x1b[1;38;2;23;20;25;48;2;230;180;80m'
SUCCESS = b'\x1b[38;2;23;20;25;48;2;122;184;164m'
PALETTES = {
    'truecolor': [BRAND, FOCUS, WARN, SUCCESS],
    'indexed': [b'\x1b[1;38;5;230;48;5;124m', b'\x1b[1;38;5;230;48;5;88m',
                b'\x1b[1;38;5;16;48;5;221m', b'\x1b[38;5;16;48;5;79m'],
    'basic': [b'\x1b[1;97;41m', b'\x1b[1;97;41m', b'\x1b[1;30;103m', b'\x1b[30;106m'],
}
ENVS = {
    'truecolor': ('xterm-256color', 'truecolor', ''),
    'indexed': ('xterm-256color', '', ''),
    'basic': ('xterm', '', ''),
    'no-color': ('xterm-256color', 'truecolor', '1'),
    'dumb': ('dumb', 'truecolor', ''),
    'monochrome': ('vt100', '', ''),
}


def environment(root, mode):
    term, colorterm, no_color = ENVS[mode]
    env = dict(os.environ, HOME=str(root), USERPROFILE=str(root),
               TERM=term, COLORTERM=colorterm)
    env.pop('NO_COLOR', None)
    if no_color:
        env['NO_COLOR'] = no_color
    return env


def start(root, binary, args, mode, size=(32, 120), home=None, locale=None):
    read, write = os.pipe()
    pid, fd = pty.fork()
    if not pid:
        try:
            os.close(write)
            os.read(read, 1)
            os.close(read)
            os.chdir(root)
            env=environment(root, mode)
            if home is not None: env.update(HOME=str(home), USERPROFILE=str(home))
            if locale is not None: env['LC_ALL']=locale
            os.execve(str(binary), [str(binary), *args], env)
        finally:
            os._exit(127)
    os.close(read)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', *size, 0, 0))
    baseline = termios.tcgetattr(fd)
    os.write(write, b'1')
    os.close(write)
    return pid, fd, baseline


def read_until(fd, needle=None, seconds=8):
    data = b''
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if not select.select([fd], [], [], 0.15)[0]:
            if needle is not None and needle in data:
                return data
            continue
        try:
            chunk = os.read(fd, 65536)
        except OSError as exc:
            if exc.errno != errno.EIO:
                raise
            break
        if not chunk:
            break
        data += chunk
    if needle is not None:
        assert needle in data, (needle, data[-4000:])
    return data


def last_frame(data):
    assert CLEAR in data, data[-2000:]
    return CLEAR + data.rsplit(CLEAR, 1)[-1]


def verify_colors(data, mode, roles):
    if mode in PALETTES:
        for role in roles:
            assert PALETTES[mode][role] in data, (mode, role, data[-4000:])
        assert b'\x1b[0m' in data
    else:
        assert not SGR.search(data), (mode, data[-4000:])


def tui(root, binary, mode, capture=None):
    pid, fd, baseline = start(root, binary, ['--include-sensitive', '--no-age', '-s', 'path'], mode)
    try:
        data = read_until(fd, b'3 matches')
        frame = last_frame(data)
        # If the initial sorted cursor is on the sensitive row, move to a
        # normal row before asserting the distinct focus and warning colors.
        if mode in PALETTES and PALETTES[mode][1] not in frame:
            os.write(fd, b'j')
            frame = last_frame(read_until(fd, b'3 matches'))
            if PALETTES[mode][1] not in frame:
                os.write(fd, b'k')
                frame = last_frame(read_until(fd, b'3 matches'))
        assert all(any(name in line and b'node_modules' in line for line in frame.splitlines()) for name in (b'alpha',b'omega'))
        assert b'! ' in frame
        verify_colors(frame, mode, [1, 2])
        assert b'slay' in frame or b'SLAY' in frame
        if capture is not None:
            capture.write_bytes(frame)
        # Preview an irreversible-removal prompt but cancel without y.
        os.write(fd, b' ')
        data = read_until(fd, b'Delete permanently: 1 requested')
        assert b'y confirm / n cancel' in data
        verify_colors(data, mode, [2])
        os.write(fd, b'n')
        data = read_until(fd, b'Cancelled')
        assert b'Cancelled' in data
        os.write(fd, b'h')
        data = read_until(fd, b'> Sensitive results')
        verify_colors(data, mode, [0])
        if mode in PALETTES:
            assert {'truecolor': b'\x1b[1;38;2;23;20;25;48;2;240;74;85m', 'indexed': b'\x1b[1;38;5;16;48;5;203m','basic': b'\x1b[1;30;101m'}[mode] in data
        os.write(fd, b'h')
        data = read_until(fd, b'Help')
        verify_colors(data, mode, [0])
        os.write(fd, b'l')
        read_until(fd, b'Options')
        os.write(fd, b'l')
        read_until(fd, b'3 matches')
        os.write(fd, b'e')
        data = read_until(fd, b'No errors!')
        verify_colors(data, mode, [2, 3])
        os.write(fd, b'e')
        read_until(fd, b'3 matches')
        os.write(fd, b'q')
        read_until(fd, b'\x1b[?1049l')
        child, status = os.waitpid(pid, 0)
        pid = 0
        assert os.waitstatus_to_exitcode(status) == 0
        assert termios.tcgetattr(fd) == baseline
    finally:
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)
        os.close(fd)


def direct(root, binary, args, mode):
    pid, fd, _ = start(root, binary, args, mode)
    try:
        data = read_until(fd)
        child, status = os.waitpid(pid, 0)
        pid = 0
        return os.waitstatus_to_exitcode(status), data.replace(b'\r\n', b'\n')
    finally:
        if pid:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
        os.close(fd)


def verify(binary, capture=None, only_capture=False):
    with tempfile.TemporaryDirectory(prefix='slay-theme-') as tmp:
        root = Path(tmp).resolve()
        targets = {name: root / name / 'node_modules' / 'marker' for name in
                   ['alpha', 'omega', '.config']}
        for index, marker in enumerate(targets.values(), 1):
            marker.parent.mkdir(parents=True)
            marker.write_bytes(bytes(index * 2 * 1024 * 1024))
        for mode in (['truecolor'] if only_capture else ENVS):
            tui(root, binary, mode, capture if mode == 'truecolor' else None)
            print('PASS TUI', mode)
        if not only_capture:
            for args in (['--help'], ['--version']):
                plain = subprocess.check_output([binary, *args], cwd=root,
                                                env=environment(root, 'truecolor'))
                assert ANSI not in plain
                code, colored = direct(root, binary, args, 'truecolor')
                assert code == 0 and BRAND in colored
                assert SGR.sub(b'', colored) == plain
                code, opted = direct(root, binary, args, 'no-color')
                assert code == 0 and opted == plain
            for args in (['--json'], ['--json-stream']):
                code, data = direct(root, binary, [*args, '--no-stats'], 'truecolor')
                assert code == 0 and ANSI not in data
                for line in data.splitlines():
                    json.loads(line)
                invalid, diagnostic = direct(root, binary, [*args, '--invalid'], 'truecolor')
                assert invalid != 0 and ANSI not in diagnostic
                assert json.loads(diagnostic)['error'] is True
            scan = subprocess.run([binary, '--include-sensitive', '--no-age'], cwd=root,
                                  env=environment(root, 'truecolor'), capture_output=True, check=True)
            assert ANSI not in scan.stdout and ANSI not in scan.stderr
            print('PASS TTY help/version, JSON/NDJSON diagnostics and redirected scan')
        for index, marker in enumerate(targets.values(), 1):
            assert marker.read_bytes() == bytes(index * 2 * 1024 * 1024)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('binary', type=Path)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--only-capture', action='store_true')
    args = parser.parse_args()
    verify(args.binary.resolve(), args.capture, args.only_capture)
