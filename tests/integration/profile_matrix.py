"""Compare every pinned built-in rule through the public read-only CLI."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile


def populate(root, cases):
    expected = []
    for case_id, rule in cases:
        parent = root / case_id
        target = rule if isinstance(rule, str) else rule["target"]
        matched = parent / "match" / target
        matched.mkdir(parents=True)
        (matched / "keep.txt").write_text("unchanged")
        expected.append(matched.relative_to(root).as_posix())
        if isinstance(rule, str):
            (parent / "miss" / (target + "-old")).mkdir(parents=True)
        else:
            (parent / "miss" / target).mkdir(parents=True)
            for base, field in [(matched.parent, "nextTo"), (matched, "contains")]:
                for name in rule.get(field, []):
                    node = base / name
                    if name in {"Assets", "ProjectSettings", "Content", "Config",
                                ".storybook", "cache", "deps"}:
                        node.mkdir()
                    else:
                        node.touch()
    return sorted(expected)


def snapshot(base):
    """Compare names, entry kinds and bytes, including the out-of-root marker."""
    entries = {}
    for path in base.rglob("*"):
        key = path.relative_to(base).as_posix()
        kind = path.lstat().st_mode
        if stat.S_ISDIR(kind):
            entries[key] = ("dir",)
        elif stat.S_ISREG(kind):
            entries[key] = ("file", path.read_bytes())
        else:
            raise AssertionError(f"unexpected fixture entry: {key}")
    return entries


def capture(program, mode, profile, root, home, expected):
    proc = subprocess.run(
        [*program, mode, "--no-stats", "--profiles", profile], cwd=root,
        env=dict(os.environ, HOME=str(home), USERPROFILE=str(home)),
        check=True, encoding="utf-8", capture_output=True, timeout=30,
    )
    assert not proc.stderr, (profile, mode, proc.stderr)
    if mode == "--json":
        data = json.loads(proc.stdout)
        assert data["version"] == 1 and data["meta"]["resultsCount"] == len(expected), data
        assert data["meta"].pop("runDuration") >= 0
        rows = data["results"]
    else:
        events = [json.loads(line) for line in proc.stdout.splitlines()]
        assert all(set(event) == {"version", "result"} and event["version"] == 1
                   for event in events), events
        rows = [event["result"] for event in events]
        data = {"events": rows}
    for row in rows:
        row["path"] = Path(row["path"]).relative_to(root).as_posix()
    rows.sort(key=lambda row: row["path"])  # discovery order unspecified
    assert [row["path"] for row in rows] == expected, (profile, mode, rows, expected)
    return data


def main(binary, ref):
    manifest = json.loads((Path(__file__).parents[1] / "foundation/reference.json").read_text())
    pin = subprocess.check_output(["git", "-C", ref, "rev-parse", "HEAD"], text=True).strip()
    assert pin == manifest["pin"], pin
    groups = {}
    for key, rule in manifest["cases"].items():
        if key.startswith("T003."):
            groups.setdefault(key.split(".")[1], []).append((key, rule))
    assert len(groups) == 20 and sum(map(len, groups.values())) == 69, sorted(groups)
    for profile, cases in groups.items():
        for mode in ("--json", "--json-stream"):
            captures = []
            for program in (["node", ref / "lib/cli.js"], [binary], [binary]):
                # Default Windows temp may be under AppData/Local, a correctly
                # suppressed scope. Runner temp is neutral (as for native.py).
                with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP") or None) as tmp:
                    base = Path(tmp).resolve()
                    root, home = base / "workspace", base / "home"
                    home.mkdir()
                    (base / "outside.txt").write_bytes(b"outside scan scope")
                    expected = populate(root, cases)
                    before = snapshot(base)
                    result = capture(program, mode, profile, root, home, expected)
                    assert snapshot(base) == before, (profile, mode, "unexpected fixture change")
                    # Python equates True with 1. Compare encoded JSON to keep
                    # machine-protocol booleans distinct from numbers.
                    captures.append(json.dumps(result, sort_keys=True, allow_nan=False))
            assert captures[0] == captures[1] == captures[2], (profile, mode, captures)
            print("PASS", profile, mode, len(cases), "positive/near-miss pairs")


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
