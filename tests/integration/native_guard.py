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
        # A normal candidate now passes the path-based preflight, but neither
        # JSON mode may mutate its tree in dry-run. Explicit live success and
        # failure cases are covered by the platform removal suites separately.
        # A raw root with a link ancestor has an ordinary final component.
        # Read-only discovery still accepts this alias; the practical removal
        # path must refuse *before* resolving the alias to its physical target.
        alias_target = outside.parent / "nested" / "node_modules"
        alias_target.mkdir(parents=True)
        alias_marker = alias_target / "marker"
        alias_marker.write_bytes(b"keep aliased fixture")
        alias_root = link / "nested"
        for mode in ("--json", "--json-stream"):
            for directory in dict.fromkeys((str(root), root.as_posix(), root.name)):
                row = sole_row(run(directory, mode, "-D", "-y", "--dry-run"), mode, 0)
                assert row["deletion"]["success"] is True, row
                assert "error" not in row["deletion"], row
                assert list(target.parent.iterdir()) == [target], target.parent
                assert (target / "marker").read_bytes() == b"preserve"
            # No dry-run deletion may follow even a final root link.
            denied = run(str(link), mode, "-D", "-y", "--dry-run")
            assert denied.returncode != 0 and not denied.stdout.strip(), denied
            assert json.loads(denied.stderr)["error"] is True, denied
            alias_scan = run(str(alias_root), mode)
            assert alias_scan.returncode == 0, alias_scan
            alias_rows = (json.loads(alias_scan.stdout)["results"] if mode == "--json"
                          else [json.loads(line)["result"] for line in alias_scan.stdout.splitlines()])
            assert len(alias_rows) == 1 and Path(alias_rows[0]["path"]).samefile(alias_target), alias_rows
            assert "deletion" not in alias_rows[0], alias_rows
            # An explicit -y is not approval of a normalized alias or dot
            # spelling. Negative live cases can only affect generated files.
            for unsafe in (str(alias_root), str(root) + os.sep + "."):
                for extra in (("--dry-run",), ()):
                    denied = run(unsafe, mode, "-D", "-y", *extra)
                    assert denied.returncode == 1 and not denied.stdout.strip(), denied
                    error = json.loads(denied.stderr)
                    assert error["error"] is True and "unverified scan root" in error["message"], error
                    assert alias_marker.read_bytes() == b"keep aliased fixture"
                    assert (target / "marker").read_bytes() == b"preserve"

        # The hidden single-path API is an explicit authorization, not a
        # route around raw path validation or protected roots. Everything it
        # could affect here is inside the disposable fixture, even if the
        # implementation regresses. Never use the real user's HOME or drive.
        home_marker = home / "marker"
        home_marker.write_bytes(b"keep home")
        for raw in (str(link / "node_modules"),
                    str(target.parent) + os.sep + "." + os.sep + target.name,
                    str(home)):
            denied = subprocess.run(
                [binary, "--internal-v1", "remove", raw], cwd=base, env=env,
                capture_output=True, encoding="utf-8", timeout=15,
            )
            assert denied.returncode == 0 and json.loads(denied.stdout) is False, (raw, denied)
            assert (target / "marker").read_bytes() == b"preserve"
            assert (outside / "marker").read_bytes() == b"preserve"
            assert home_marker.read_bytes() == b"keep home"
            assert link.is_dir(), link
    assert (outside / "marker").read_bytes() == b"preserve"


if __name__ == "__main__":
    executable = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP") or None) as temp:
        verify(executable, Path(temp).resolve())
