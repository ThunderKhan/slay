"""Compare every pinned built-in rule through the public read-only CLI."""
import json
import os
from pathlib import Path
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


def capture(program, mode, profile, root, expected):
    proc = subprocess.run(
        [*program, mode, "--no-stats", "--profiles", profile], cwd=root,
        env=dict(os.environ, HOME=str(root), USERPROFILE=str(root)),
        check=True, text=True, capture_output=True, timeout=30,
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
    for relative in expected:
        assert (root / relative / "keep.txt").read_text() == "unchanged"
    return data


def main(binary, ref):
    manifest = json.loads((Path(__file__).parents[1] / "foundation/reference.json").read_text())
    pin = subprocess.check_output(["git", "-C", ref, "rev-parse", "HEAD"], text=True).strip()
    assert pin == manifest["pin"], pin
    groups = {}
    for key, rule in manifest["cases"].items():
        if key.startswith("T003."):
            groups.setdefault(key.split(".")[1], []).append((key, rule))
    assert len(groups) == 20, sorted(groups)
    for profile, cases in groups.items():
        for mode in ("--json", "--json-stream"):
            captures = []
            for program in (["node", ref / "lib/cli.js"], [binary]):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp).resolve()
                    expected = populate(root, cases)
                    captures.append(capture(program, mode, profile, root, expected))
            assert captures[0] == captures[1], (profile, mode, captures)
            print("PASS", profile, mode, len(cases), "positive/near-miss pairs")


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
