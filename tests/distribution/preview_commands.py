"""Generate and rehearse exact copy/paste preview install commands on native CI."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT/"tools"/"preview_install.py"
VERSION = "0.1.0"
VERIFY = 'import hashlib,sys;sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "Bootstrap checksum mismatch")'


def posix_activate():
    return ('if command -v slay >/dev/null 2>&1; then printf "Installed at %s; existing slay left unchanged.\\n" "$slay_dir"; '
            'else old_path=${PATH-}; export PATH="${PATH:+$PATH:}$slay_dir"; '
            'if [ "$(command -v slay)" = "$slay_dir/slay" ]; then slay --version; '
            'else export PATH="$old_path"; printf "Could not resolve installed slay; PATH unchanged.\\n" >&2; false; fi; fi')


def windows_activate():
    return ("if (Get-Command slay -ErrorAction SilentlyContinue) { Write-Output ('Installed at '+$dir+'; existing slay left unchanged.') } "
            "else { $oldPath=$env:Path; $env:Path=if ($env:Path) {$env:Path+';'+$dir} else {$dir}; "
            "$resolved=Get-Command slay -CommandType Application -ErrorAction SilentlyContinue; "
            "if (-not $resolved -or $resolved.Source -ine (Join-Path $dir 'slay.exe')) { $env:Path=$oldPath; throw 'Could not resolve installed slay; PATH unchanged' }; "
            "slay --version; if ($LASTEXITCODE -ne 0) {throw 'Installed slay version check failed'} }")


def commands(ref, checksum, action="install"):
    if not re.fullmatch("[0-9a-f]{40}",ref) or not re.fullmatch("[0-9a-f]{64}",checksum):
        raise ValueError("Expected full pinned commit and SHA-256")
    if action not in {"install","uninstall"}:
        raise ValueError("Unsupported bootstrap action")
    url = f"https://raw.githubusercontent.com/ThunderKhan/slay/{ref}/tools/preview_install.py"
    curl = 'curl --fail --silent --show-error --location --proto "=https" --proto-redir "=https" --max-time 60 --max-filesize 1048576'
    pre = (f'p=$(mktemp) && trap \'rm -f "$p"\' EXIT && {curl} "{url}" -o "$p" '
           f'&& python3 -I -c \'{VERIFY}\' "$p" "{checksum}" && python3 -I "$p" {action}')
    posix = f'slay_dir=$({pre}) && {posix_activate()}' if action=="install" else f'({pre})'
    pwsh = ("& { $p=Join-Path ([IO.Path]::GetTempPath()) ('slay-bootstrap-'+[Guid]::NewGuid()+'.py'); "
            "[IO.File]::Open($p,[IO.FileMode]::CreateNew).Dispose(); try { "
            f'curl.exe --fail --silent --show-error --location --proto "=https" --proto-redir "=https" --max-time 60 --max-filesize 1048576 "{url}" -o $p; '
            f"if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $p -Algorithm SHA256 -ErrorAction Stop).Hash -ine '{checksum}') "
            "{throw 'Bootstrap checksum/download mismatch'}; ")
    if action=="install":
        pwsh += ("$encoded=& python -I $p install --base64; if ($LASTEXITCODE -ne 0 -or -not $encoded) {throw 'SLAY preview installation failed'}; "
                 "$dir=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([string]$encoded)); "+windows_activate())
    else:
        pwsh += "& python -I $p uninstall; if ($LASTEXITCODE -ne 0) {throw 'SLAY preview uninstall failed'}"
    pwsh += " } finally { Remove-Item -LiteralPath $p -ErrorAction Stop } }"
    return {"posix":posix,"powershell":pwsh}


def check(ref,checksum):
    win=sys.platform=="win32"
    target=("windows-x86_64" if win else "macos-arm64" if sys.platform=="darwin" else "linux-x86_64")
    platform_key="powershell" if win else "posix"
    expected=commands(ref,checksum)
    wrong=commands(ref,"0"*64)
    removal=commands(ref,checksum,"uninstall")
    # The exact published strings are emitted as reviewable non-secret output.
    print("EXACT PREVIEW INSTALL COMMAND",platform_key,expected[platform_key],flush=True)
    print("EXACT PREVIEW UNINSTALL COMMAND",platform_key,removal[platform_key],flush=True)
    with tempfile.TemporaryDirectory(prefix="slay-paste-",dir=os.environ.get("RUNNER_TEMP")) as tmp:
        base=Path(tmp).resolve()
        home=base/"user home with spaces";home.mkdir()
        scratch=base/"temporary";scratch.mkdir()
        working=base/"different working directory";working.mkdir()
        local=home/"Local";local.mkdir()
        env=dict(os.environ,HOME=str(home),USERPROFILE=str(home),LOCALAPPDATA=str(local),
                 TEMP=str(scratch),TMP=str(scratch),TMPDIR=str(scratch),XDG_CONFIG_HOME=str(home),
                 SLAY_EXPECTED=str((local/"Slay"/"bin" if win else home/".local"/"bin")/f"slay-{VERSION}-{target}"))
        dest=Path(env["SLAY_EXPECTED"])
        shell=["powershell.exe","-NoProfile","-NonInteractive","-Command"] if win else ["/bin/sh","-c"]

        def run(script,success=True):
            result=subprocess.run([*shell,script],cwd=working,env=env,capture_output=True,
                                  encoding="utf-8",errors="replace",timeout=1000)
            print("command result",result.returncode,result.stdout,result.stderr[-5000:],flush=True)
            assert (result.returncode==0)==success,result
            return result

        # Missing tools must fail before any source fetch or native install.
        empty_path=base/"empty-path"
        empty_path.mkdir()
        missing=subprocess.run([sys.executable,"-I",SCRIPT,"install"],cwd=working,
                               env=dict(env,PATH=str(empty_path)),capture_output=True,
                               encoding="utf-8",errors="replace",timeout=30)
        assert missing.returncode!=0 and "git is required" in missing.stderr,missing
        assert not dest.exists(),"Missing prerequisite created an install"
        print("PASS missing Git fails clearly before any install",flush=True)
        # Exercise Clang's distinct prerequisite branch without rewriting or
        # impersonating any system executables on the native runner.
        import importlib.util
        from unittest.mock import patch
        spec=importlib.util.spec_from_file_location("preview_prereq",SCRIPT)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.dict(os.environ,{"ProgramFiles":str(base/"no-llvm"),"PATH":str(empty_path)}), patch.object(module.shutil,"which",side_effect=lambda name,path=None: str(base/"mock-curl") if name in ("curl","curl.exe") else None):
            try:
                module.build_prerequisites()
            except RuntimeError as error:
                assert "clang is required" in str(error),error
            else:
                raise AssertionError("Missing Clang was not refused")
        print("PASS mocked missing Clang requires the prerequisite",flush=True)

        run(wrong[platform_key],False)
        assert not dest.exists(),"Rejected bootstrap created an install"
        good=expected[platform_key]
        # Append assertions in the SAME shell after the exact user-paste string
        # so inherited PATH resolution is genuinely exercised.
        if win:
            extra = ('; if ((Get-Command slay -CommandType Application).Source -ine (Join-Path $env:SLAY_EXPECTED "slay.exe")) {throw "Wrong resolved command"}; '
                     'if ((slay --version) -ne "v0.1.0") {throw "Wrong version"}')
        else:
            extra = ' && test "$(command -v slay)" = "$SLAY_EXPECTED/slay" && test "$(slay --version)" = "v0.1.0"'
        run(good+extra)
        exe=dest/("slay.exe" if win else "slay")
        assert exe.is_file()
        # Test same activation logic with a caller's existing shell command.
        # It must neither replace PATH nor execute that command.
        if win:
            collision=("$dir=$env:SLAY_EXPECTED; $saved=$env:Path; function slay {throw 'Existing slay executed'}; "
                       +windows_activate()+"; if ($env:Path -cne $saved) {throw 'PATH changed despite collision'}")
        else:
            collision=('slay_dir=$SLAY_EXPECTED; saved=$PATH; slay() { return 97; }; '
                       +posix_activate()+'; test "$PATH" = "$saved"')
        assert "existing slay left unchanged" in run(collision).stdout
        names={p.name:p.read_bytes() for p in dest.iterdir()}
        run(good,False)
        assert {p.name:p.read_bytes() for p in dest.iterdir()}==names,"Retry overwrote install"
        # Refused altered-file uninstall must not change any remaining member.
        usage=dest/"USAGE.md"
        usage.write_bytes(names["USAGE.md"]+b"changed by local disposable fixture")
        before={p.name:p.read_bytes() for p in dest.iterdir()}
        run(removal[platform_key],False)
        assert {p.name:p.read_bytes() for p in dest.iterdir()}==before
        usage.write_bytes(names["USAGE.md"])
        unrelated=dest/"keep.txt"
        unrelated.write_bytes(b"unrelated fixture")
        run(removal[platform_key])
        assert list(dest.iterdir())==[unrelated] and unrelated.read_bytes()==b"unrelated fixture"
        print("PASS exact source preview paste: bad bootstrap hash, pinned install + bare slay, collision, retry, guarded uninstall",target,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ref",required=True)
    p.add_argument("--print-commands",action="store_true")
    args=p.parse_args()
    # Hash exact committed Git bytes, not platform checkout line endings.
    if not re.fullmatch("[0-9a-f]{40}",args.ref):
        p.error("--ref must be a full immutable commit")
    canonical=subprocess.check_output(["git","-C",ROOT,"show",args.ref+":tools/preview_install.py"])
    checksum=hashlib.sha256(canonical).hexdigest()
    if args.print_commands:
        print(json.dumps({"sha256":checksum,"install":commands(args.ref,checksum),
                          "uninstall":commands(args.ref,checksum,"uninstall")},indent=2))
    else:
        check(args.ref,checksum)
