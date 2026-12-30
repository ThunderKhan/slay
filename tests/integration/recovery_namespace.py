"""Exercise read-only scan isolation and guarded refusal using only synthetic data."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
stage_name = ".slay-0123456789abcdef0123456789abcdef"


def snapshot(base):
    return {p.relative_to(base).as_posix(): None if p.is_dir() else p.read_bytes()
            for p in base.rglob("*")}


with tempfile.TemporaryDirectory(prefix="slay-recovery-", dir=os.getenv("RUNNER_TEMP") or None) as scratch:
    base = Path(scratch).resolve()
    workspace = base / "work"
    home = base / "home"
    home.mkdir()
    ordinary = workspace / "ordinary" / "node_modules"
    near_miss = workspace / ".slay-working" / "node_modules"
    stage = workspace / stage_name
    staged = stage / "item" / "node_modules"
    # An otherwise valid candidate with a nested recovery namespace must
    # remain intact, including all unrelated bytes and its original pathname.
    parent = workspace / "parent" / "cache"
    nested = parent / "more" / stage_name
    for i, directory in enumerate((ordinary, near_miss, staged, nested)):
        directory.mkdir(parents=True)
        (directory / "marker").write_bytes(bytes([i, 0, 255]))
    (stage / "pending").write_bytes(b"pending")
    (parent / "keep").write_bytes(b"other child")
    (base / "outside").write_bytes(b"outside")
    before = snapshot(base)

    def run(args, expected_code=0):
        p = subprocess.run([str(binary), *map(str, args)], cwd=home,
                           env=dict(os.environ, HOME=str(home), USERPROFILE=str(home)),
                           capture_output=True, encoding="utf-8", timeout=15)
        assert p.returncode == expected_code, (args, p.returncode, p.stdout, p.stderr)
        assert snapshot(base) == before, ("fixture changed", args)
        return p

    def scan(root, target, flags=()):
        p = run(["--json", "--no-stats", "-d", root, "-t", target, *flags])
        return {Path(r["path"]) for r in json.loads(p.stdout)["results"]}

    for flags in ((), ("--no-ignore-default", "--include-sensitive")):
        assert scan(workspace, "node_modules", flags) == {ordinary, near_miss}
        assert not scan(workspace, stage_name, flags)
        assert not scan(stage / "item", "node_modules", flags)
    if sys.platform.startswith("linux"):
        # Preview is sufficient to exercise manifest refusal, without approving
        # ancestor cleanup. The direct bridge must reject the private namespace
        # even for explicit requests (including an absent leaf under the stage).
        preview = run(["--json", "--no-stats", "-d", parent.parent, "-t", "cache",
                       "-D", "-y", "--dry-run"], expected_code=1)
        rows = json.loads(preview.stdout)["results"]
        assert len(rows) == 1 and rows[0]["deletion"]["success"] is False, rows
        for path in (stage, staged, stage / "pending", stage / "missing"):
            p = run(["--internal-v1", "remove", path])
            assert json.loads(p.stdout) is False, (path, p.stdout)
print("PASS discovery, explicit-target and recovery-namespace preservation")
