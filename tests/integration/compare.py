"""Run read-only and explicit dry-run comparisons against the T000 oracle."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from ages import main as compare_ages
from profile_matrix import main as compare_profiles

PIN = "ca908483869c51ccf81dcde05a717c165b053785"
NODE = ["app/.next", "app/node_modules"]
CASES = [
    ([], NODE),
    (["-p", "rust"], ["backend/target"]),
    (["-p", "python,node"], [*NODE, "lib/__pycache__"]),
    (["-E", "app"], []),
    (["-t", "target"], ["backend/target", "unused/target"]),
    (["-t", "node_modules", "-D", "-y", "--dry-run"], ["app/node_modules"]),
]


def snapshot(base):
    return {p.relative_to(base).as_posix(): p.read_bytes() if p.is_file() else None
            for p in base.rglob("*")}


def capture(cmd, options, expected):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        root = base / "work"
        for name in ["app/node_modules", "app/.next", "backend/target",
                     "unused/target", "lib/__pycache__"]:
            path = root / name
            path.mkdir(parents=True)
            (path / "keep").write_text("marker")
        (root / "app/package.json").write_text("{}")
        (root / "backend/Cargo.toml").touch()
        (base / "outside").write_text("unchanged")
        before = snapshot(base)
        p = subprocess.run(
            [*cmd, "--json", "--no-stats", *options], cwd=root,
            env=dict(os.environ, HOME=str(base), USERPROFILE=str(base)),
            text=True, capture_output=True, timeout=30, check=True,
        )
        assert snapshot(base) == before, (options, "unexpected file changes")
        assert not p.stderr, p.stderr
        result = json.loads(p.stdout)
        assert result["meta"].pop("runDuration") >= 0
        rows = result["results"]
        for row in rows:
            row["path"] = Path(row["path"]).relative_to(root).as_posix()
        rows.sort(key=lambda row: row["path"])  # unordered discovery only
        assert [row["path"] for row in rows] == expected, (options, rows)
        return result


def main(binary, ref):
    assert subprocess.check_output(["git", "-C", ref, "rev-parse", "HEAD"],
                                   text=True).strip() == PIN
    for options, expected in CASES:
        reference = capture(["node", ref / "lib/cli.js"], options, expected)
        # Identical inputs in independently recreated trees must reproduce results.
        for _ in range(2):
            assert capture([binary], options, expected) == reference, options
        print("PASS", options)
    compare_ages(binary, ref)
    compare_profiles(binary, ref)
    subprocess.run(["node", Path(__file__).with_name("api_file_reads.mjs"), binary, ref],
                   check=True, timeout=60)
    subprocess.run(["node", Path(__file__).with_name("adapter_services.mjs"), binary, ref],
                   check=True, timeout=60)


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
