"""Real CLI authorization boundary tests. No live removal is ever approved."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="slay-approval-", dir=os.getenv("RUNNER_TEMP") or None) as tmp:
    base = Path(tmp).resolve()
    root, home = base / "workspace", base / "home"
    target = root / "app" / "node_modules"
    marker = target / "marker"
    outside = base / "untouched"
    target.mkdir(parents=True)
    home.mkdir()
    marker.write_bytes(b"safe marker")
    outside.write_bytes(b"outside")
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    flags = ["-d", str(root), "-t", "node_modules"]

    def run(*args, answer="", code=0):
        result = subprocess.run([binary, *args], cwd=base, env=env, input=answer,
                                encoding="utf-8", capture_output=True, timeout=12)
        assert result.returncode == code, (args, answer, result)
        assert marker.read_bytes() == b"safe marker"
        assert outside.read_bytes() == b"outside"
        assert set(target.parent.iterdir()) == {target}, list(target.parent.iterdir())
        return result

    config = base / "config.json"
    config.write_text(json.dumps({"rootDir": str(root), "defaultProfiles": ["node"]}), encoding="utf-8")

    for mode in ("--json", "--json-stream"):
        scan = run(*flags, mode, "--no-stats")
        rows = (json.loads(scan.stdout)["results"] if mode == "--json"
                else [json.loads(line)["result"] for line in scan.stdout.splitlines()])
        assert len(rows) == 1 and "deletion" not in rows[0], rows
        # Missing explicit target or yes, including an answer piped into a
        # machine command: those cannot grant destructive approval.
        for denied in [
            ["-d", str(root), mode, "-D", "-y"],
            [*flags, mode, "-D"],
            [*flags, mode, "-D", "-y=false"],
            [mode, "-D", "-t", "node_modules", "-y", "--config", str(config)],
        ]:
            result = run(*denied, answer="yes\n", code=1)
            assert result.stdout == "" and json.loads(result.stderr)["error"] is True
        # Preview must stay non-mutating even with --dry-run=false. The
        # ordinary disposable candidate is eligible under both Linux staging
        # and the practical Windows/macOS path-based policy.
        supported = sys.platform.startswith("linux") or sys.platform in ("win32", "darwin")
        preview = run(*flags, mode, "-D", "-y", "--dry-run=false", "--no-stats",
                      code=0 if supported else 1)
        results = (json.loads(preview.stdout)["results"] if mode == "--json"
                   else [json.loads(line)["result"] for line in preview.stdout.splitlines()])
        assert len(results) == 1 and results[0]["deletion"]["success"] is supported

    for answer in ("", "no\n", "yes no\n", "y\nn\n"):
        cancelled = run(*flags, "-D", "--no-stats", answer=answer)
        assert "Cancelled" in cancelled.stdout

    # The hidden bridge only authorizes an exact remove operation with an
    # explicit path and arity. Misformed, extra-argument and read-only requests
    # must not enter deletion. Exact size/newest operations remain usable.
    for invalid in (
        ("--internal-v1", "remove"),
        ("--internal-v1", "remove", str(target), "extra"),
        ("--internal-v1", "scan", str(target), str(config), "remove"),
        ("--internal-v1", "delete", str(target)),
    ):
        run(*invalid, code=1)
    size = run("--internal-v1", "size", str(marker))
    assert isinstance(json.loads(size.stdout), int)
    newest = run("--internal-v1", "newest", str(root / "app"))
    assert json.loads(newest.stdout) is None or isinstance(json.loads(newest.stdout), dict)

print("PASS authorization boundaries (no live approval)")
