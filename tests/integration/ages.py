"""Pinned project-age/unknown/filter comparisons; all filesystem work is isolated."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


def populate(root, now):
    day = 86400
    ages = {"archive": now-40*day, "recent": now-day, "empty": None, "epoch": None}
    for project, stamp in ages.items():
        base = root / project
        (base / "node_modules").mkdir(parents=True)
        for skip in ("node_modules", ".git", "cOvErAgE", "DIST"):
            ignored = base / skip / "ignore.js"
            ignored.parent.mkdir(exist_ok=True)
            ignored.touch()
            os.utime(ignored, (now, now))
        if stamp is not None:
            for name, when in (("index.js", stamp-day), ("src/deep/app.js", stamp)):
                path = base / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
                os.utime(path, (when, when))
        if project == "epoch":
            marker = base / "zero"
            marker.touch()
            os.utime(marker, (0, 0))
    expected = {name: None if seconds is None else seconds*1000 for name, seconds in ages.items()}
    # Upstream stats.mtime is a JavaScript Date, rounded rather than truncated.
    # Distinct fractional inputs, including a value just below an IEEE-754 tie.
    for suffix, nanos, rounded in (("below", 499000, 0), ("half", 500000, 1),
                                   ("above", 899000, 1), ("float-tie", 499999, 1)):
        name = "fraction-" + suffix
        base = root / name
        (base / "node_modules").mkdir(parents=True)
        path = base / "source"
        path.touch()
        ns = 1700000000 * 10**9 + nanos
        os.utime(path, ns=(ns, ns))
        expected[name] = 1700000000000 + rounded
    return expected


def capture(command, mode, options, now):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        root = base / "work"
        expected = populate(root, now)
        outside = base / "outside.js"
        outside.write_text("do not traverse")
        for project in expected:
            (root / project / "outside-link.js").symlink_to(outside)
        if "--older-than" in options:
            expected = {key: value for key, value in expected.items() if value is not None and value < (now - 7*86400)*1000}
        elif "--no-stats" in options:
            expected = dict.fromkeys(expected)
        p = subprocess.run([*command, mode, *options], cwd=root,
                           env=dict(os.environ, HOME=str(base), USERPROFILE=str(base)),
                           check=True, text=True, capture_output=True, timeout=30)
        assert not p.stderr, (mode, options, p.stderr)
        if mode == "--json":
            payload = json.loads(p.stdout)
            assert payload["version"] == 1 and payload["meta"]["resultsCount"] == len(expected)
            assert payload["meta"].pop("runDuration") >= 0
            rows = payload["results"]
        else:
            events = [json.loads(line) for line in p.stdout.splitlines()]
            assert all(set(e) == {"version", "result"} and e["version"] == 1 for e in events)
            rows = [e["result"] for e in events]
        assert len(rows) == len(expected), (mode, options, rows)
        by_project = {}
        for row in rows:
            path = Path(row["path"]).relative_to(root)
            assert len(path.parts) == 2 and path.name == "node_modules"
            name = path.parts[0]
            assert row["projectModificationTime"] == expected[name], (mode, options, row, expected)
            assert row["size"] is None and row["riskAnalysis"] == {"isSensitive": False}
            row["path"] = path.as_posix()
            by_project[name] = row
        assert set(by_project) == set(expected) and outside.read_text() == "do not traverse"
        return by_project


def main(binary, ref):
    now = int(time.time())
    for mode in ("--json", "--json-stream"):
        for options in (["--no-size"], ["--no-size", "--older-than", "7"], ["--no-stats"]):
            oracle = capture(["node", ref / "lib/cli.js"], mode, options, now)
            assert capture([binary], mode, options, now) == oracle, (mode, options)
            print("PASS project ages", mode, options)
