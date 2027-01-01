"""Actual POSIX input fragmentation regression. Generated fixtures, no removal approvals."""
import errno
import fcntl
import os
from pathlib import Path
import pty
import select
import signal
import stat
import struct
import subprocess
import sys
import tempfile
import termios
import time

CLEAR = b"\x1b[2J"
NAMES = ("alpha", "beta", "ü-unique", "😀-unique")


class Session:
    def __init__(self, binary, root):
        self.master, self.slave = pty.openpty()
        self.resize(32, 120)
        self.before = termios.tcgetattr(self.slave)
        self.status_in, status_out = os.pipe()
        release_in, self.release_out = os.pipe()
        self.pid = os.fork()
        if self.pid == 0:
            try:
                os.close(self.master)
                os.close(self.status_in)
                os.close(self.release_out)
                # Keep a private shell-like session leader alive until after
                # mode restoration has been observed, including on Darwin.
                os.login_tty(self.slave)
                env = dict(os.environ, HOME=str(root), USERPROFILE=str(root),
                           XDG_CONFIG_HOME=str(root), TERM="xterm-256color",
                           NO_COLOR="1", LC_ALL="C.UTF-8")
                args = [str(binary), "--dry-run", "--no-stats", "-s", "path"]
                rc = subprocess.run(args, cwd=root, env=env).returncode
                os.write(status_out, struct.pack("i", rc))
                os.close(status_out)
                os.read(release_in, 1)
                os._exit(0)
            except BaseException:
                os._exit(127)
        os.close(status_out)
        os.close(release_in)
        os.set_blocking(self.master, False)

    def resize(self, rows, cols):
        fcntl.ioctl(self.slave, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def read(self):
        try:
            return os.read(self.master, 65536)
        except BlockingIOError:
            return b""
        except OSError as error:
            if error.errno == errno.EIO:
                return b""
            raise

    def expect(self, keys, predicate, timeout=5):
        if keys:
            os.write(self.master, keys)
        data = b""
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if select.select([self.master], [], [], .05)[0]:
                data += self.read()
                latest = data.rsplit(CLEAR, 1)[-1]
                if CLEAR in data and predicate(latest):
                    if not select.select([self.master], [], [], .035)[0]:
                        return latest
        raise AssertionError((keys, data[-1500:]))

    def fragment(self, prefix, suffix, predicate, resize=None):
        os.write(self.master, prefix)
        # Short deliberate separation (less than the decoder's fixed 160ms
        # continuation budget), not a single write of both halves.
        first = b""
        end = time.monotonic() + .075
        if resize is not None:
            self.resize(*resize)
        while time.monotonic() < end:
            if select.select([self.master], [], [], .005)[0]:
                first += self.read()
        # A partial prefix is not an actionable key and should not redraw.
        assert CLEAR not in first, first[-1000:]
        return self.expect(suffix, predicate)

    def details(self, name):
        def selected(frame):
            return b"Result Details" in frame and (name + "/node_modules").encode() in frame
        self.expect(b"l", selected)
        self.expect(b"q", lambda frame: b"matches" in frame)

    def finish(self, keys=b"\x03"):
        if keys:
            os.write(self.master, keys)
        end = time.monotonic() + 5
        while time.monotonic() < end:
            ready, _, _ = select.select([self.master, self.status_in], [], [], .05)
            if self.master in ready:
                self.read()
            if self.status_in in ready:
                status = os.read(self.status_in, 4)
                assert len(status) == 4 and struct.unpack("i", status)[0] == 0, status
                break
        else:
            raise AssertionError("terminal did not exit")
        assert termios.tcgetattr(self.slave) == self.before, "terminal mode not restored"
        os.write(self.release_out, b"x")
        end = time.monotonic() + 3
        while time.monotonic() < end:
            found, status = os.waitpid(self.pid, os.WNOHANG)
            if found:
                self.pid = 0
                assert os.waitstatus_to_exitcode(status) == 0
                return
            time.sleep(.025)
        raise AssertionError("terminal supervisor did not exit")

    def close(self):
        for fd in (self.status_in, self.release_out, self.master, self.slave):
            os.close(fd)
        if self.pid:
            try:
                os.killpg(self.pid, signal.SIGKILL)
            except ProcessLookupError:
                try:
                    os.kill(self.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            os.waitpid(self.pid, 0)
            self.pid = 0


def snapshot(root):
    result = {}
    for path in (root, *sorted(root.rglob("*"))):
        meta = path.lstat()
        assert stat.S_ISREG(meta.st_mode) or stat.S_ISDIR(meta.st_mode)
        result[str(path.relative_to(root))] = (
            meta.st_mode, meta.st_dev, meta.st_ino, meta.st_nlink, meta.st_size,
            meta.st_mtime_ns, meta.st_ctime_ns,
            path.read_bytes() if stat.S_ISREG(meta.st_mode) else None,
        )
    return result


def check(binary, eof=False):
    with tempfile.TemporaryDirectory(prefix="slay-posix-input-", dir=os.getenv("RUNNER_TEMP")) as tmp:
        root = Path(tmp)
        markers = [root / name / "node_modules" / "keep" for name in NAMES]
        for marker in markers:
            marker.parent.mkdir(parents=True)
            marker.write_bytes(b"intact")
        before = snapshot(root)
        s = Session(binary, root)
        matches = lambda n: lambda frame: f"{n} matches".encode() in frame
        complete = lambda frame: matches(4)(frame) and b"Scan complete" in frame
        try:
            s.expect(b"", complete)
            assert termios.tcgetattr(s.slave) != s.before, "raw mode never entered"
            if eof:
                # An actual private tty EOF: enable canonical VEOF while an
                # unfinished control packet is pending. No affirmative key
                # is sent. The product must exit and restore the original
                # slave mode, without dispatching the partial packet.
                os.write(s.master, b"\x1b[")
                time.sleep(.055)
                mode = termios.tcgetattr(s.slave)
                mode[3] |= termios.ICANON
                mode[6][termios.VEOF] = b"\x04"
                termios.tcsetattr(s.slave, termios.TCSANOW, mode)
                s.finish(b"\x04")
            else:
                s.expect(b"\x1b[H", matches(4))
                s.details("alpha")
                s.expect(b"\x1b[B", matches(4))
                s.details("beta")
                s.expect(b"\x1b[H", matches(4))
                s.fragment(b"\x1b[", b"B", matches(4), resize=(24, 80))
                s.details("beta")
                s.resize(32, 120)
                s.fragment(b"\x1bO", b"H", matches(4))
                s.details("alpha")
                # Exactly 63 one-byte keys then a CSI straddles the bounded
                # 64-byte read. All are navigation, never removal.
                s.expect(b"k" * 63 + b"\x1b[B", matches(4))
                s.details("beta")
                s.expect(b"/alpha", matches(1))
                s.fragment(b"\x1b[", b"B", matches(1))
                text = s.expect(b"\r", matches(1))
                assert b'Filter: "alpha"' in text, text
                s.details("alpha")
                s.expect(b"/", matches(1))
                started = time.monotonic()
                cleared = s.expect(b"\x1b", matches(4), timeout=2)
                assert b"Filter:" not in cleared
                # Allow scheduler latency; mean policy is 160ms, not a
                # mandatory 160ms wall-clock guarantee on shared CI.
                assert time.monotonic() - started < 2.0
                s.expect(b"/", matches(4))
                s.fragment(b"\xc3", b"\xbc", matches(1))
                text = s.expect(b"\r", matches(1))
                assert 'Filter: "ü"'.encode() in text
                s.details("ü-unique")
                s.expect(b"/\x1b", matches(4))
                s.expect(b"/", matches(4))
                s.fragment(b"\xf0\x9f", b"\x98\x80", matches(1))
                text = s.expect(b"\r", matches(1))
                assert 'Filter: "😀"'.encode() in text
                s.details("😀-unique")
                s.expect(b"/\x1b", matches(4))
                s.expect(b"\x1b[H", matches(4))
                # Let a CSI expire, then deliver its final byte late.
                # It cannot navigate (or turn into another standalone key).
                s.expect(b"\x1b[", matches(4))
                s.expect(b"B", matches(4))
                s.details("alpha")
                # A new introducer split over discarded reads must not
                # clear the stale-control state early.
                s.expect(b"\x1b[", matches(4))
                s.expect(b"\x1b", matches(4))
                s.expect(b"[", matches(4))
                s.expect(b"B", matches(4))
                s.details("alpha")
                s.expect(b"\x1b[B", matches(4))
                s.details("beta")
                if sys.platform == "linux":
                    # Negative authorization checks only. The session is
                    # explicitly --dry-run and contains generated fixtures.
                    # Neither a grouped approval nor a late CSI final can
                    # approve the displayed review; cancel it manually.
                    s.expect(b"\x1b[H", matches(4))
                    review = lambda frame: b"Dry run: 1 requested" in frame and b"alpha/node_modules" in frame
                    cancelled = lambda frame: b"Cancelled" in frame and matches(4)(frame)
                    grouped = s.expect(b" y", review)
                    assert b"would delete" not in grouped and b"[simulated]" not in grouped
                    assert snapshot(root) == before
                    s.expect(b"n", cancelled)
                    s.expect(b" ", review)
                    s.expect(b"\x1b[", review)  # wait for incomplete CSI expiry
                    late = s.expect(b"y", review)
                    assert b"would delete" not in late and b"[simulated]" not in late
                    assert snapshot(root) == before
                    s.expect(b"n", cancelled)
                    assert snapshot(root) == before
                s.finish()
        finally:
            s.close()
            assert snapshot(root) == before


if __name__ == "__main__":
    if os.name != "posix":
        raise SystemExit("requires a native POSIX tty")
    binary = Path(sys.argv[1]).resolve(strict=True)
    check(binary)
    check(binary, eof=True)
    print("PASS POSIX fragmented CSI/SS3/UTF8, read boundary, resize, timeout/late suffix, EOF and exact terminal restoration (no removal)")
    if sys.platform == "linux":
        print("PASS Linux dry-run-only negative review and complete fixture preservation")
