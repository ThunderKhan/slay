"""Real PTY interaction probes, limited to reads/cancellation on private fixtures.

Pass --reference /path/to/pinned/npkill/lib/cli.js to check the same modal
interactions against the reference built from ca9084838. No confirmation keys.
"""
import argparse
import os
from pathlib import Path
import shutil
import signal
import tempfile
import termios
import time

from theme import last_frame, read_until, SGR, start


def check(binary, reference=False):
    with tempfile.TemporaryDirectory(prefix="slay-keys-") as tmp:
        root = Path(tmp)
        files = [root / p / "node_modules" / "sentinel" for p in ("alpha", "beta")]
        for path in files:
            path.parent.mkdir(parents=True)
            path.write_text("intact")
        if reference:
            args = [str(binary), "--dry-run", "--no-stats", "-s", "path"]
            binary = Path(shutil.which("node")).resolve()
        else:
            args = ["--dry-run", "--no-stats", "-s", "path"]
        pid, fd, before = start(root, binary, args, "truecolor")
        try:
            def key(keys, expected):
                if keys:
                    os.write(fd, keys)
                data = read_until(fd, expected)
                return SGR.sub(b"", data if reference else last_frame(data))

            key(None, b"node_modules")
            key(b"l", b"Result Details")
            # A details view is read-only. Result keys cannot act on that row.
            if not reference:
                frame = key(b" jt /", b"Result Details")
                assert b"requested" not in frame and b"Selected:" not in frame, frame
            key(b"q", b"node_modules")  # return to list, do not exit CLI
            key(b"/alpha", b"alpha")
            if not reference:
                frame = key(b"\x1b[B\x15", b"1 matches")
                assert b'Filter: "alpha"' in frame, frame
                frame = key(b"\x08\r", b"1 matches")
                assert b'Filter: "alph"' in frame, frame
                key(b"/\x1b", b"2 matches")
                frame = key(b"/   \r", b"2 matches")
                assert b'Filter:' not in frame and b'alpha' in frame and b'beta' in frame, frame
                frame = key(b"\x1bOF", b"2 matches")
                assert any(line.startswith(b"> ") and b"beta" in line for line in frame.splitlines())
                frame = key(b"\x1bOH", b"2 matches")
                assert any(line.startswith(b"> ") and b"alpha" in line for line in frame.splitlines())
                # Ctrl+C restores terminal from search typing.
                key(b"/", b"2 matches")
                os.write(fd,b"\x03")
            else:
                os.write(fd,b"\r")
                time.sleep(.2)
                os.write(fd,b"q")
            deadline=time.monotonic()+8
            while time.monotonic()<deadline:
                child,status=os.waitpid(pid, os.WNOHANG)
                if child:
                    pid=0
                    break
                time.sleep(.03)
            assert not pid, "terminal did not exit"
            assert os.waitstatus_to_exitcode(status) == 0
            assert termios.tcgetattr(fd) == before
            assert all(p.read_text() == "intact" for p in files)
        finally:
            if pid:
                try: os.kill(pid,signal.SIGKILL)
                except ProcessLookupError: pass
                os.waitpid(pid,0)
            os.close(fd)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("binary", type=Path)
    parser.add_argument("--reference",type=Path)
    args=parser.parse_args()
    check(args.binary.resolve())
    print("PASS Slay details and search interactions")
    if args.reference:
        check(args.reference.resolve(), True)
        print("PASS pinned npkill details return and search")
