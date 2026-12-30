"""Read-only PTY contract. Never sends removal, opener, or confirmation keys."""
import fcntl
import os
from pathlib import Path
import pty
import select
import signal
import struct
import termios
import time


def verify(binary, root):
    report = root / "project" / "node_modules" / "hold"
    report.parent.mkdir(parents=True)
    report.write_text("intact")
    barrier_r, barrier_w = os.pipe()
    pid, fd = pty.fork()
    if pid == 0:
        try:
            os.close(barrier_w)
            os.read(barrier_r, 1)
            os.close(barrier_r)
            os.chdir(root)
            os.environ["HOME"] = str(root)
            os.execv(str(binary), [str(binary), "--no-stats"])
        finally:
            os._exit(127)
    os.close(barrier_r)
    try:
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 32, 180, 0, 0))
        baseline = termios.tcgetattr(fd)
        os.write(barrier_w, b"1")

        def expect(key, needle):
            if key:
                os.write(fd, key)
            buf = b""
            end = time.monotonic() + 8
            while needle not in buf and time.monotonic() < end:
                if select.select([fd], [], [], .25)[0]:
                    chunk = os.read(fd, 8192)
                    if not chunk:
                        break
                    buf = (buf + chunk)[-65536:]
            assert needle in buf, (needle, buf[-2500:])

        expect(None, b"1 matches")
        expect(b"l", b"Modified")
        expect(b"q", b"1 matches")  # back from details; q at results quits
        expect(b"q", b"\x1b[?1049l")
        end = time.monotonic() + 8
        while time.monotonic() < end:
            child, status = os.waitpid(pid, os.WNOHANG)
            if child:
                pid = 0
                assert os.waitstatus_to_exitcode(status) == 0, status
                break
            time.sleep(.025)
        assert not pid, "CLI did not exit"
        assert termios.tcgetattr(fd) == baseline, "terminal mode not restored"
        assert report.read_text() == "intact"
    finally:
        os.close(barrier_w)
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)
        os.close(fd)
