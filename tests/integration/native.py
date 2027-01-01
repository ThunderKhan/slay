"""Read-only CLI checks for neutral and sensitive disposable project roots."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()


def scan(root, mode, *flags):
    result = subprocess.run(
        [binary, mode, "--no-stats", *flags], cwd=root,
        env=dict(os.environ, HOME=str(root), USERPROFILE=str(root)),
        check=True, capture_output=True, encoding="utf-8", timeout=15,
    )
    if mode == "--json":
        return json.loads(result.stdout)["results"]
    return [json.loads(line)["result"] for line in result.stdout.splitlines()]


# On Windows the default Python temp root can itself be inside AppData/Local,
# which Slay intentionally hides. CI supplies its neutral job scratch directory.
with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP") or Path.cwd()) as tmp:
    base = Path(tmp).resolve()
    for root, sensitive in [(base / "workspace", False),
                            (base / "AppData" / "Local" / "workspace", True)]:
        target = root / "project" / "node_modules"
        target.mkdir(parents=True)
        marker = target / "marker"
        marker.write_text("preserve")
        for mode in ("--json", "--json-stream"):
            rows = scan(root, mode)
            if sensitive:
                assert rows == [], (root, mode, rows)
                rows = scan(root, mode, "--include-sensitive")
            assert [Path(r["path"]).resolve() for r in rows] == [target], (root, mode, rows)
            assert rows[0]["riskAnalysis"]["isSensitive"] is sensitive, rows
            if sensitive:
                assert "AppData Local" in rows[0]["riskAnalysis"]["reason"], rows
            assert marker.read_text() == "preserve"

from native_guard import verify as verify_guards

with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP") or Path.cwd()) as tmp:
    verify_guards(binary, Path(tmp).resolve())

# Exercise host-native stat semantics using the same probe as Linux CI.
subprocess.run([sys.executable, Path(__file__).parents[1] / "metrics/allocated.py",
                str(binary)], check=True, timeout=60)

if sys.platform == "darwin":
    from native_pty import verify as verify_pty
    with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP") or Path.cwd()) as tmp:
        verify_pty(binary, Path(tmp).resolve())
    print("PASS macOS PTY navigation, terminal restoration and nonmutation")
