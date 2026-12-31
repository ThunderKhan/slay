"""Compare the installed Slay TUI's live filtered rows to the frozen npkill filter.

POSIX PTY (including POSIX-only filename characters), no cleanup keys. Only
directory enumeration on private fixture data; the app is run in dry-run mode.
"""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import termios
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "terminal"))
from theme import SGR, last_frame, read_until, start


PIN = "ca908483869c51ccf81dcde05a717c165b053785"
# x..y delimit a filename component, so another digit in the root/ID cannot match.
CHARS = ["3", "٣", "７", " ", "\t", "\u000b", "\u00a0", "\u0085",
         "\u1680", "\u2001", "\u2028", "\u2029", "\u202f", "\u205f",
         "\u3000", "\ufeff", "s", "\\s", ".", "😀", "a", "_", "\U000f0000", "\U000f0400", "😁",
         "&", "~", "[", "]", "b", "-", "*", "+", "a]", "c", "9", "\r", "\n",
         "K", "k", "K", "S", "ſ", "É", "é", "Σ", "σ", "ς",
         "İ", "ı", "ß", "ẞ", "Ж", "ж", "\u0301", "中",
         "𐐀", "𐐨", "\x08", "B", "b", "e\u0301"]
PATTERNS = [r"x\dy", r"x\Dy", r"x[\d_]y", r"x[^\D]y", r"x[\D_]y",
            r"x\sy", r"x\Sy", r"x[\s_]y", r"x[^\S]y", r"x[\S_]y",
            r"x\\sy", r"x[.]y", r"x(?:\d|\s)y", r"x[\d\s]y",
            r"x[^\d\s]y", r"x[", r"x..y", "x😀y", "x😀+y", r"x\uD83D\uDE00y",
            r"x[\uD800-\uDBFF][\uDC00-\uDFFF]y", r"x\uD83D.y",
            "x" + "\U000f0000" + "y", "x" + "\U000f0400" + "y",
            r"x.y", r"x[&&]y", r"x[a&&b]y", r"x[~~]y", r"x[a~~b]y",
            r"x[[]y", r"x[\[]y", r"x[\]]y", r"x]y", r"x[[:alpha:]]y",
            r"x[--a]y", r"x[---]y", r"x[a--b]y", r"x[\--a]y",
            r"x[]y", r"x[]*ay", r"x[^]y", r"x[^]]y",
            r"x(?s:.)y", r"x(?s:(?-s:.))y", r"x(?s:.).y",
            r"x\wy", r"x\Wy", r"x[\w&]y", r"x[^\W]y", r"x[\W_]y",
            r"x\b.y", r"x\B.y", r"x.\by", r"x.\By",
            r"x\b..y", r"x..\by", r"x[\b]y", r"x[\B]y",
            r"xky", r"xsy", r"x[a-z]y", r"x[^a-z]y", "xKy", "xſy",
            "xÉy", "xéy", "xσy", "xςy", "xİy", "xıy", "xßy", "xẞy",
            "xжy", "xЖy", "x𐐀y", "x𐐨y", r"x\u03A3y", r"x[\u0041-\u005A]y",
            r"x(?-i:[a-z])y", r"x(?-i:é)y"]

ORACLE = """
import {pathToFileURL} from 'node:url';
import {readFileSync} from 'node:fs';
const {ResultsUi} = await import(pathToFileURL(process.argv[1]).href);
const {patterns,paths} = JSON.parse(readFileSync(0,'utf8'));
const data = patterns.map(searchText => {
  const receiver = {searchText, resultsService:{results:paths.map(path => ({path}))}};
  ResultsUi.prototype.filterResults.call(receiver);
  return receiver.filteredResults.map(({path})=>paths.indexOf(path));
});
process.stdout.write(JSON.stringify(data));
"""


def main(binary, reference):
    revision = subprocess.check_output(["git", "-C", reference, "rev-parse", "HEAD"], text=True).strip()
    assert revision == PIN, f"expected pinned npkill, got {revision}"
    with tempfile.TemporaryDirectory(prefix="slay-regex-") as temp:
        root = Path(temp) / "projects"
        paths = [root / f"case{i:02}~x{char}y" / "node_modules" for i, char in enumerate(CHARS)]
        for path in paths:
            path.mkdir(parents=True)
            (path / "marker").write_bytes(b"intact")
        oracle = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", ORACLE, reference / "lib/cli/ui/components/results.ui.js"],
            input=json.dumps({"patterns": PATTERNS, "paths": list(map(str, paths))}), text=True))
        pid, fd, previous = start(root, binary, ["--dry-run", "--no-stats", "-s", "path"],
                                  "no-color", size=(100, 175))
        differences = []
        try:
            read_until(fd, f"{len(paths)} matches".encode())
            for pattern, expected in zip(PATTERNS, oracle, strict=True):
                os.write(fd, b"/" + pattern.encode() + b"\r")
                data = read_until(fd, b"Filter:")
                frame = SGR.sub(b"", last_frame(data))
                actual = sorted(int(i) for i in re.findall(rb"case([0-9]{2})~", frame))
                if actual != expected:
                    differences.append((pattern, expected, actual))
                os.write(fd, b"/\x1b")
                read_until(fd, f"{len(paths)} matches".encode())
            os.write(fd, b"q")
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                child, status = os.waitpid(pid, os.WNOHANG)
                if child:
                    pid = 0
                    assert os.waitstatus_to_exitcode(status) == 0
                    break
                time.sleep(.02)
            assert not pid, "terminal did not exit"
            assert termios.tcgetattr(fd) == previous
            assert all((p / "marker").read_bytes() == b"intact" for p in paths)
            print(f"{len(PATTERNS)-len(differences)}/{len(PATTERNS)} filter expressions matched pinned npkill across {len(paths)} paths")
            for pattern, expected, actual in differences:
                print(f"{pattern}: expected {expected}; got {actual}")
            if differences:
                raise SystemExit(1)
        finally:
            if pid:
                try: os.kill(pid, signal.SIGKILL)
                except ProcessLookupError: pass
                os.waitpid(pid, 0)
            os.close(fd)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
