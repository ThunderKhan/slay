"""Generate and rehearse the short immutable SLAY preview commands on native CI.

The initial launcher is reviewed public source fetched by pinned Git commit
prefix and HTTPS. This script compares the real public short URL bytes with
the exact full Git commit's canonical bytes before executing the user string.
The launchers then independently authenticate the existing Python wrapper.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib import request

from preview_commands import commands as long_commands

ROOT = Path(__file__).resolve().parents[2]
VERSION = "0.1.0"
PREFIX = 16
WRAPPER_REF = "89542cf5135508de3d549ef7f9f05c87b7416a5e"
WRAPPER_SHA = "4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5"
LAUNCHERS = {"posix": "i.sh", "powershell": "i.ps1"}


def short_url(ref, name):
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("Expected full reviewed launcher commit")
    return f"https://raw.githubusercontent.com/ThunderKhan/slay/{ref[:PREFIX]}/{name}"


def short_commands(ref):
    posix = short_url(ref, LAUNCHERS["posix"])
    windows = short_url(ref, LAUNCHERS["powershell"])
    # Buffer the COMPLETE successful curl response in the process-substitution
    # subshell before sourcing. Never stream partial response bytes into a shell.
    # Explicit 'return 1' makes curl failure/empty content fail the caller's source.
    sh = f""". <(s=$(curl -fsSL --max-redirs 0 -m60 {posix})&&[ -n "$s" ]&&printf '%s\\n' "$s"||echo 'return 1')"""
    # Scope the temporary response and reject redirects, empty or failed fetches.
    ps = f"&{{$s=irm {windows} -EA Stop -MaximumRedirection 0;if(!$s){{throw 'Empty'}};&([scriptblock]::Create($s))}}"
    return {"posix": sh, "powershell": ps}


def canonical(ref, name):
    return subprocess.check_output(["git", "-C", ROOT, "show", ref + ":" + name])


def verify_public(ref):
    # Resolve prefix against the checkout, then compare the actual public raw
    # URL to exact Git blob bytes; a redirect or different body is not accepted.
    actual = subprocess.check_output(["git", "-C", ROOT, "rev-parse", ref[:PREFIX]], text=True).strip()
    if actual != ref:
        raise RuntimeError("Launcher commit prefix is ambiguous or wrong")
    result = {}
    for key, name in LAUNCHERS.items():
        expected = canonical(ref, name)
        url = short_url(ref, name)
        with request.urlopen(request.Request(url, headers={"User-Agent": "SLAY-preview-acceptance"}), timeout=60) as response:
            if response.status != 200 or response.geturl() != url:
                raise RuntimeError("Public immutable launcher must return directly with HTTP 200")
            received = response.read(1 << 20)
        if received != expected:
            raise RuntimeError("Public short launcher bytes differ from full Git commit")
        result[key] = {"url": url, "full_ref": ref, "sha256": hashlib.sha256(expected).hexdigest(), "bytes": len(expected)}
    return result


def run_checks(ref):
    win = sys.platform == "win32"
    platform_key = "powershell" if win else "posix"
    target = "windows-x86_64" if win else "macos-arm64" if sys.platform == "darwin" else "linux-x86_64"
    shell = ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command"] if win else ["/bin/zsh" if sys.platform == "darwin" else "/bin/bash", "-c"]
    verified = verify_public(ref)
    print("PUBLIC LAUNCHER BYTES", json.dumps(verified), flush=True)
    good = short_commands(ref)[platform_key]
    print("EXACT SHORT PREVIEW INSTALL", platform_key, len(good), good, flush=True)
    assert len(good) <= 180
    removal = long_commands(WRAPPER_REF, WRAPPER_SHA, "uninstall")[platform_key]
    with tempfile.TemporaryDirectory(prefix="slay-short-paste-", dir=os.environ.get("RUNNER_TEMP")) as temp:
        base = Path(temp).resolve()
        working = base / "different working directory"
        working.mkdir()

        def fixture(name):
            home = base / (name + " user home with spaces")
            home.mkdir()
            local = home / "Local"
            local.mkdir()
            scratch = base / (name + " temporary")
            scratch.mkdir()
            destination = (local / "Slay" / "bin" if win else home / ".local" / "bin") / f"slay-{VERSION}-{target}"
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local),
                       TEMP=str(scratch), TMP=str(scratch), TMPDIR=str(scratch), XDG_CONFIG_HOME=str(home),
                       SLAY_EXPECTED=str(destination))
            marker = home / "unrelated.txt"
            marker.write_text("untouched fixture")
            return env, destination, scratch, marker

        env, dest, scratch, marker = fixture("primary")

        def run(script, success=True, custom_env=None):
            result = subprocess.run([*shell, script], cwd=working, env=custom_env or env,
                                    capture_output=True, encoding="utf-8", errors="replace", timeout=1000)
            print("command result", result.returncode, result.stdout, result.stderr[-4500:], flush=True)
            assert (result.returncode == 0) == success, result
            return result

        def clean(scratch):
            assert not list(scratch.glob("slay-bootstrap*")), "Launcher left an owned temporary bootstrap"
            assert not list(scratch.glob("slay-preview-*")), "Bootstrap left an owned temporary directory"

        # First-stage 404 (same paste structure, immutable nonexistent path).
        missing = good.replace("/" + LAUNCHERS[platform_key], "/no-such-slay-launcher")
        run(missing, False)
        assert not dest.exists()
        clean(scratch)
        # Deliberately simulate an empty successful response and partial failed
        # response. No real external service/script, no file installation.
        if win:
            empty = "Remove-Item Alias:irm -Force -ErrorAction SilentlyContinue; function irm { '' }; " + good
            partial = "Remove-Item Alias:irm -Force -ErrorAction SilentlyContinue; function irm { throw 'simulated failed response' }; " + good
        else:
            empty = "curl() { return 0; }; " + good
            partial = "curl() { printf '%s' 'touch SHOULD_NOT_EXIST'; return 56; }; " + good
        run(empty, False)
        run(partial, False)
        assert not dest.exists() and not (working / "SHOULD_NOT_EXIST").exists()
        clean(scratch)

        # Corrupt only the expected internal Python-wrapper checksum in an owned
        # local copy of the trusted launcher; actual pinned wrapper download must
        # refuse, proving the short first stage did not drop the old integrity gate.
        original = canonical(ref, LAUNCHERS[platform_key])
        assert original.count(WRAPPER_SHA.encode()) == 1
        corrupt = base / LAUNCHERS[platform_key]
        corrupt.write_bytes(original.replace(WRAPPER_SHA.encode(), b"0" * 64))
        bad_env = dict(env, SLAY_TEST_LAUNCHER=str(corrupt))
        bad = '&([scriptblock]::Create((Get-Content -LiteralPath $env:SLAY_TEST_LAUNCHER -Raw)))' if win else '. "$SLAY_TEST_LAUNCHER"'
        failure = run(bad, False, bad_env)
        assert "Bootstrap checksum" in failure.stdout + failure.stderr, failure
        assert not dest.exists()
        clean(scratch)

        # Actual same-shell resolution of the installed standalone binary.
        if win:
            extra = ('; if ((Get-Command slay -CommandType Application).Source -ine (Join-Path $env:SLAY_EXPECTED "slay.exe")) {throw "Wrong resolved command"}; '
                     'if ((slay --version) -ne "v0.1.0") {throw "Wrong version"}')
        else:
            extra = ' && test "$(command -v slay)" = "$SLAY_EXPECTED/slay" && test "$(slay --version)" = "v0.1.0" && ! command -v __slay_preview_install >/dev/null 2>&1'
        run(good + extra)
        exe = dest / ("slay.exe" if win else "slay")
        assert exe.is_file()
        clean(scratch)
        names = {p.name: p.read_bytes() for p in dest.iterdir()}
        run(good, False)
        assert {p.name: p.read_bytes() for p in dest.iterdir()} == names
        clean(scratch)

        # Explicit colliding-command scope: real install to separate disposable
        # user, existing shell function must not be executed or replaced.
        other_env, other_dest, other_scratch, other_marker = fixture("collision")
        if win:
            collision = "$saved=$env:Path; function slay { throw 'Existing slay executed' }; " + good + "; if ($env:Path -cne $saved -or (Get-Command slay).CommandType -ne 'Function') {throw 'Existing command or PATH changed'}"
        else:
            # A function may not be represented by an executable path; this
            # checks both caller PATH and command identity, not a synthetic alias.
            collision = 'saved=$PATH; slay() { return 97; }; ' + good + ' && test "$PATH" = "$saved" && test "$(command -v slay)" = slay'
        result = run(collision, True, other_env)
        assert "existing slay left unchanged" in result.stdout
        assert (other_dest / ("slay.exe" if win else "slay")).is_file()
        clean(other_scratch)

        # Previous ownership-checked matching uninstall remains available.
        usage = dest / "USAGE.md"
        usage.write_bytes(names["USAGE.md"] + b"changed by disposable fixture")
        before = {p.name: p.read_bytes() for p in dest.iterdir()}
        run(removal, False)
        assert {p.name: p.read_bytes() for p in dest.iterdir()} == before
        usage.write_bytes(names["USAGE.md"])
        unrelated = dest / "keep.txt"
        unrelated.write_bytes(b"unrelated fixture")
        run(removal)
        assert list(dest.iterdir()) == [unrelated] and unrelated.read_bytes() == b"unrelated fixture"
        clean(scratch)
        run(removal, True, other_env)
        assert other_marker.read_text() == "untouched fixture" and marker.read_text() == "untouched fixture"
        clean(other_scratch)
        assert not (working / "SHOULD_NOT_EXIST").exists()
        print("PASS short immutable preview: complete nonempty fetch, no partial execution, internal wrapper SHA, native install/PATH, collision, retry and guarded uninstall", target, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="Full reviewed Git launcher commit")
    parser.add_argument("--print-commands", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.ref):
        parser.error("--ref must be a full immutable commit")
    if args.print_commands:
        print(json.dumps({"ref": args.ref, "install": short_commands(args.ref),
                          "launchers": {k: {"sha256": hashlib.sha256(canonical(args.ref, n)).hexdigest(),
                                            "url": short_url(args.ref, n)} for k,n in LAUNCHERS.items()}}, indent=2))
    else:
        run_checks(args.ref)
