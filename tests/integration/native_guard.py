"""Native path discovery and fail-closed checks. Only use disposable fixtures."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def verify(binary, base):
    home = base / "home"
    home.mkdir()
    root = base / "workspace with spaces"
    target = root / "café app" / "node_modules"
    outside = base / "other" / "node_modules"
    for folder in (target, outside):
        folder.mkdir(parents=True)
        (folder / "marker").write_bytes(b"preserve")
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    link = root / "shortcut"
    if os.name == "nt":
        # An ordinary directory junction does not need developer-mode symlinks.
        # Pass data through environment variables, not as shell syntax.
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "$ErrorActionPreference='Stop'; "
             "New-Item -ItemType Junction -Path $env:SLAY_LINK "
             "-Target $env:SLAY_DEST | Out-Null"],
            env=dict(env, SLAY_LINK=str(link), SLAY_DEST=str(outside.parent)),
            check=True, timeout=20,
        )
    else:
        link.symlink_to(outside.parent, target_is_directory=True)

    def run(directory, mode="--json", *flags):
        return subprocess.run(
            [binary, "-d", directory, mode, "--no-stats", "--include-sensitive",
             "-t", "node_modules", *flags], cwd=base, env=env,
            capture_output=True, encoding="utf-8", timeout=15,
        )

    def sole_row(result, mode, expected_code):
        assert result.returncode == expected_code, result
        if mode == "--json-stream":
            rows = [json.loads(line)["result"] for line in result.stdout.splitlines()]
        else:
            rows = json.loads(result.stdout)["results"]
        assert len(rows) == 1, rows
        assert Path(rows[0]["path"]).samefile(target), rows
        return rows[0]

    # Native drive spelling as well as forward-slash spelling on Windows.
    # A junction/symlink in the scanned tree is not another candidate.
    for directory in dict.fromkeys((str(root), root.as_posix())):
        for mode in ("--json", "--json-stream"):
            row = sole_row(run(directory, mode), mode, 0)
            assert "deletion" not in row, row

    # A link used *as* the root must be rejected, not followed.
    rejected = run(str(link))
    assert rejected.returncode != 0 and not rejected.stdout.strip(), rejected
    assert json.loads(rejected.stderr)["error"] is True, rejected

    if os.name == "nt" or sys.platform == "darwin":
        # Until a native guarded remover exists these targets must be reported,
        # not silently skipped or marked deleted (including in dry-run mode).
        for mode in ("--json", "--json-stream"):
            for extra in (("--dry-run",), ()):
                row = sole_row(run(str(root), mode, "-D", "-y", *extra), mode, 1)
                assert row["deletion"]["success"] is False, row
                assert row["deletion"]["error"], row
                assert list(target.parent.iterdir()) == [target], target.parent
                assert (target / "marker").read_bytes() == b"preserve"
    assert (outside / "marker").read_bytes() == b"preserve"


if __name__ == "__main__":
    executable = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP") or None) as temp:
        verify(executable, Path(temp).resolve())
