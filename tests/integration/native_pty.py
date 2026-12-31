"""macOS PTY contract: path-based review and cancellation without live approval or opener keys."""
import fcntl
import os
from pathlib import Path
import pty
import select
import signal
import struct
import termios
import time


def complete_frame(buffer, needle, ending, line_end=False):
    """Find a completed repaint, not an already-present status fragment."""
    clear = b"\x1b[H\x1b[2J"
    while True:
        start = buffer.find(clear)
        if start < 0:
            return None, buffer[-(len(clear)-1):]
        buffer = buffer[start:]
        next_frame = buffer.find(clear, len(clear))
        end = buffer.find(ending, len(clear))
        if end >= 0:
            end += len(ending)
            if line_end:
                newline = buffer.find(b"\r\n", end)
                end = newline + 2 if newline >= 0 else -1
        if end >= 0 and (next_frame < 0 or end <= next_frame):
            frame, buffer = buffer[:end], buffer[end:]
            if needle in frame:
                return frame, buffer
            continue
        if next_frame >= 0:
            buffer = buffer[next_frame:]
            continue
        return None, buffer


def verify(binary, root):
    report = root / "project" / "node_modules" / "hold"
    report.parent.mkdir(parents=True)
    report.write_text("intact")
    verify_session(binary, root, report, None)
    # Alias ancestor, not a final symlink: the read-only scan may resolve it,
    # but removal must stay disabled even after re-saving the same Cwd option.
    shortcut = root / "shortcut"
    shortcut.symlink_to(root, target_is_directory=True)
    verify_session(binary, root, report, shortcut / "project")


def verify_session(binary, root, report, alias_root):
    barrier_r, barrier_w = os.pipe()
    pid, fd = pty.fork()
    if pid == 0:
        try:
            os.close(barrier_w)
            os.read(barrier_r, 1)
            os.close(barrier_r)
            os.chdir(root)
            os.environ["HOME"] = str(root)
            argv = [str(binary), "--no-stats"]
            if alias_root is not None:
                argv.extend(["-d", str(alias_root)])
            os.execv(str(binary), argv)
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
            return buf

        def expect_frame(key, needle, ending, line_end=False):
            if key:
                os.write(fd, key)
            buffer = b""
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                frame, buffer = complete_frame(buffer, needle, ending, line_end)
                if frame is not None:
                    return frame
                if select.select([fd], [], [], .25)[0]:
                    chunk = os.read(fd, 8192)
                    if not chunk:
                        break
                    buffer = (buffer + chunk)[-65536:]
            raise AssertionError((needle, ending, buffer[-2500:]))

        if alias_root is None:
            expect(None, b"1 matches")
            # Request only, with the actual permanent-deletion warning.
            # Cancel explicitly without ever granting live approval.
            review = expect(b" ", b"Failure may leave partial changes.")
            assert b"Removal review" in review and b"Delete permanently" in review, review
            assert b"y confirm" in review and b"n cancel" in review, review
            assert b"Path-based deletion: no guaranteed recovery." in review, review
            assert report.read_text() == "intact"
            expect(b"n", b"Cancelled")
        else:
            # This warning is already present on the initial browse-only
            # screen. Wait for a full scan-complete repaint and then a fresh
            # completed repaint after each key; residual output must not
            # cause h to be queued behind Space in the same input packet.
            footer = b"[q] Quit"
            warning = b"Could not remove: unverified scan root"
            initial = expect_frame(None, b"Scan complete", footer)
            assert b"1 matches" in initial and warning in initial, initial
            denied = expect_frame(b" ", warning, footer)
            assert b"Removal review" not in denied and b"y confirm" not in denied, denied
            assert report.read_text() == "intact"
            # Opening and saving the unchanged scope must keep its raw alias
            # spelling, rather than turn the resolved browsing path into an
            # implicit authorization. No removal confirmation key is sent.
            expect_frame(b"h", b"Options", b"Targets:", True)
            expect_frame(b"jjjjj", b"> Cwd:", b"Targets:", True)
            editing = expect_frame(b"\r", b"Editing:", b"Ctrl+U clears", True)
            assert str(alias_root).encode() in editing, editing
            expect_frame(b"\r", b"> Cwd:", b"Targets:", True)
            resumed = expect_frame(b"l", b"Scan complete", footer)
            assert b"1 matches" in resumed and warning in resumed, resumed
            denied = expect_frame(b" ", warning, footer)
            assert b"Removal review" not in denied and b"y confirm" not in denied, denied
            assert report.read_text() == "intact"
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
