"""T004: read-only trailing-separator exclusions against independent fixtures.

Run the installed product without a reference to check against hand-labeled
paths. Supply the pinned npkill checkout to compare both CLIs on the same OS.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PIN = "ca908483869c51ccf81dcde05a717c165b053785"
TARGET = "node_modules"
ALL = [f"{parent}/{TARGET}" for parent in ("alpha","alpha-near","beta","beta/alpha")]
BOTH = ["alpha-near/node_modules","beta/node_modules"]
CASES = [
    ("name-single", lambda root: "alpha/", BOTH),
    ("name-repeated", lambda root: "alpha///", BOTH),
    ("rooted-repeated", lambda root: "./alpha///", [p for p in ALL if not p.startswith("alpha/")]),
    ("nested-repeated", lambda root: "beta/alpha///", [p for p in ALL if not p.startswith("beta/alpha/")]),
    ("anywhere-repeated", lambda root: "**/alpha///", BOTH),
    ("absolute-repeated", lambda root: str(root/"alpha")+os.sep*3, [p for p in ALL if not p.startswith("alpha/")]),
]
if os.name == "nt":
    CASES.append(("native-separators", lambda root: "beta\\alpha"+"\\\\" ,
                  [p for p in ALL if not p.startswith("beta/alpha/")]))


def snapshot(base):
    return {p.relative_to(base).as_posix(): p.read_bytes() if p.is_file() else None
            for p in base.rglob("*")}


def capture(program, base_env, mode, pattern, expected):
    # Native runner scratch is neutral (default Windows temp can itself be a
    # sensitive AppData directory). Resolve before comparing path prefixes.
    with tempfile.TemporaryDirectory(dir=base_env.get("RUNNER_TEMP") or None) as tmp:
        base = Path(tmp).resolve()
        root, home = base/"workspace with spaces", base/"empty home"
        home.mkdir()
        for path in ALL:
            folder = root/path
            folder.mkdir(parents=True)
            (folder/"keep.bin").write_bytes(b"unchanged dependency")
        (base/"outside.txt").write_bytes(b"outside scan scope")
        before = snapshot(base)
        env = dict(base_env, HOME=str(home), USERPROFILE=str(home), XDG_CONFIG_HOME=str(home), NO_COLOR="1")
        run = subprocess.run([*program, "-d", root, "-t", TARGET, "--no-stats", mode, "-E", pattern(root)],
                             cwd=root, env=env, capture_output=True, encoding="utf-8", check=True, timeout=25)
        assert not run.stderr, (mode, run.stderr)
        assert snapshot(base) == before, "read-only fixture mutated"
        if mode == "--json":
            doc = json.loads(run.stdout)
            assert doc["version"] == 1 and doc["meta"]["resultsCount"] == len(expected), doc
            assert doc["meta"].pop("runDuration") >= 0
            rows = doc["results"]
        else:
            events = [json.loads(line) for line in run.stdout.splitlines()]
            assert all(set(x) == {"version","result"} and x["version"] == 1 for x in events), events
            rows = [x["result"] for x in events]
            doc = {"events": rows}
        for row in rows:
            row["path"] = Path(row["path"]).relative_to(root).as_posix()
            assert row["size"] is None and row["projectModificationTime"] is None, row
            assert set(row) == {"path","size","projectModificationTime","riskAnalysis"}, row
            assert row["riskAnalysis"] == {"isSensitive": False}, row
        rows.sort(key=lambda row: row["path"])
        assert [row["path"] for row in rows] == sorted(expected), (mode, pattern(root), rows, expected)
        return json.dumps(doc, sort_keys=True, allow_nan=False)


def verify(binary, base_env, ref=None):
    if ref is not None:
        rev = subprocess.check_output(["git","-C",ref,"rev-parse","HEAD"], text=True).strip()
        assert rev == PIN, rev
    count = 0
    for label, pattern, expected in CASES:
        for mode in ("--json","--json-stream"):
            first = capture([binary], base_env, mode, pattern, expected)
            assert first == capture([binary], base_env, mode, pattern, expected), (label, mode, "repeat mismatch")
            if ref:
                assert first == capture(["node", ref/"lib/cli.js"], base_env, mode, pattern, expected), (label, mode, "reference mismatch")
            count += 1
            print("PASS T004 trailing-separator", label, mode, flush=True)
    return count


if __name__ == "__main__":
    binary = Path(sys.argv[1]).resolve(strict=True)
    reference = Path(sys.argv[2]).resolve(strict=True) if len(sys.argv) > 2 else None
    verify(binary, os.environ, reference)
