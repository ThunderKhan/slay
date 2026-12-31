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
         "𐐀", "𐐨", "\x08", "B", "b", "e\u0301",
         "e", "h", "p", "p{L}", "pp", "u", "U", "z", "Z",
         "xG", "uZZZZ", "xx", "uu", "u{G}", "\\c1", "\\c", "\\",
         "\x01", "\x07", "\x11", "\x1f", "\x0c", "8", "ÿ", " 0",
         "<", ">", "!", "#", "a{Q}", "a}", "a{", "a{2", "xQ", "u12",
         "aa", "a8"]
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
            r"x(?-i:[a-z])y", r"x(?-i:é)y",
            r"x\ay", r"x\Ay", r"x\ey", r"x\hy", r"x\py", r"x\p{L}y",
            r"x\p{2}y", r"x\zy", r"x\Zy", r"x\Uy", r"x\ky",
            r"x\xGy", r"x\uZZZZy", r"x\x{2}y", r"x\u{2}y", r"x\u{G}y",
            r"x\x61y", r"x\u0061y", r"x\xQy", r"x\u12y",
            r"x\c1y", r"x\cAy", r"x\cay", r"x[\c1]y", r"x[\c_]y",
            r"x[\c]y", r"x\c(?:)y",
            r"x\8y", r"x\9y", r"x\1y", r"x\11y", r"x\12y",
            r"x\123y", r"x\377y", r"x\400y", r"x[\11]y", r"x[\8]y",
            r"x[\7]y", r"x[\141]y", r"x[^\141]y", r"x[\41-\43]y",
            r"x(?:[\141])y", r"x\<y", r"x\>y", r"x\éy", r"x\😀y",
            r"xa{Q}y", r"xa}y", r"xa{y", r"xa{2y", r"xa{2}y"]

# These reference expressions do have matches, but the bounded Slay engine
# intentionally refuses unsupported lookarounds/backreferences and remains
# conservative about decimal escapes when any group may capture. These
# checks do not count towards the equality claim.
UNSUPPORTED = [r"x(a)\1y", r"x(?<one>a)\k<one>y", r"x(?=a)ay",
               r"x(?<=x)ay", r"x(?:a)\8y"]


# Separate range/anchor fixture: all path strings are valid UTF-8; individual
# surrogate code units exist only in the regex or the matcher's internal form.
RANGE_CHARS = ["\ud7fe", "\ud7ff", "\ue000", "\ue001", "\uffff",
               "\U00010000", "\U000103ff", "\U00010400", "\U0010ffff",
               "😀", "a", "A", "A\n", "A\r", "A\u2028", "A\u2029",
               "A\r\n", "\nA", "\rA", "\u2028A", "\u2029A", "\r\nA",
               "^", "$", "-", "3", "\U000f0000", "\U000f0400"]
RANGE_PATTERNS = [r"x[\uD7FF-\uD800].?y",
                  r"x.?[\uDFFF-\uE000]y",
                  r"x[\uD800-\uE000].?y",
                  r"x[\uD7FF-\uE000].?y",
                  r"x[^\uD7FF-\uD800].?y",
                  r"x[\uE000-\uDFFF].?y",
                  r"x[\uD800-\uDBFF][\uDC00-\uDFFF]y",
                  r"x[\uD7FF-\uE000]y",
                  r"x[\uD7FF-\uD800][\uDC00-\uDFFF]y",
                  "x[\ud7ff-\\uD800].?y",
                  "x[\ud7ff-𐀀].?y", "x[𐏿-\\uE000].?y",
                  r"x[\uD7FF-\uD800-\uE000].?y",
                  r"x[\uD800-\uD800].?y", r"x[\uE000-\uE000]y",
                  r"x[\x61-\uD800].?y",
                  r"/node_modules$", r"^.*?/node_modules$",
                  r"(?m:x[\^$]y)", r"(?m:x\^y)",
                  r"(?m:(?-m:/node_modules$))",
                  r"(?m:x.?y)/node_modules$",
                  r"(?m)Ay", r"(?Rm:^Ay)", r"(?mm:^Ay)"]

# Active multiline anchors cannot be represented by the native assertions
# without losing the Unicode/CRLF distinctions. Class-set range endpoints do
# not identify one UTF-16 unit. These cases must fail closed, not silently
# return the wrong subset or widen a negated filter.
RANGE_UNSUPPORTED = [r"(?m:^Ay)", r"(?m:xA$)",
                     r"(?m:xA$\r^$\ny)",
                     r"x[\w-\uD800]y", r"x[\uD800-\w]y",
                     r"x[^\w-\uD800]y",
                     r"(?m:(?-m:^xAy)|^Ay)"]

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


def exercise(binary, reference, chars, patterns, unsupported):
    revision = subprocess.check_output(["git", "-C", reference, "rev-parse", "HEAD"], text=True).strip()
    assert revision == PIN, f"expected pinned npkill, got {revision}"
    with tempfile.TemporaryDirectory(prefix="slay-regex-") as temp:
        root = Path(temp) / "projects"
        paths = [root / f"case{i:02}~x{char}y" / "node_modules" for i, char in enumerate(chars)]
        for path in paths:
            path.mkdir(parents=True)
            (path / "marker").write_bytes(b"intact")
        oracle = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", ORACLE, reference / "lib/cli/ui/components/results.ui.js"],
            input=json.dumps({"patterns": patterns + unsupported, "paths": list(map(str, paths))}), text=True))
        assert all(oracle[len(patterns):]), "unsupported cases must demonstrably match the frozen reference"
        assert len(paths) < 100, "fixture ID extraction assumes two decimal digits"
        pid, fd, previous = start(root, binary, ["--dry-run", "--no-stats", "-s", "path"],
                                  "no-color", size=(160, 175))
        differences = []
        try:
            read_until(fd, f"{len(paths)} matches".encode())
            for pattern, expected in zip(patterns + unsupported, oracle[:len(patterns)] + [[] for _ in unsupported], strict=True):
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
            equal_differences = [item for item in differences if item[0] in patterns]
            refusal_differences = [item for item in differences if item[0] in unsupported]
            print(f"{len(patterns)-len(equal_differences)}/{len(patterns)} filter expressions matched pinned npkill across {len(paths)} paths")
            print(f"{len(unsupported)-len(refusal_differences)}/{len(unsupported)} deliberately unsupported expressions refused")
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


def main(binary, reference):
    exercise(binary, reference, CHARS, PATTERNS, UNSUPPORTED)
    exercise(binary, reference, RANGE_CHARS, RANGE_PATTERNS, RANGE_UNSUPPORTED)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
