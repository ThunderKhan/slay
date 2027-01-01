"""Check checked-in completion data and exercise each shell; no Slay scan is allowed."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FILES = ROOT / "completions"


def inventory():
    public = set(re.findall(r'=> "(--[\w-]+)"', (ROOT / "options.blood").read_text(encoding="utf-8")))
    expected = public - {"--delete-all"}
    for p in FILES.iterdir():
        source = p.read_text(encoding="utf-8")
        flags = set(re.findall(r'(?<!-)(--[a-z][a-z-]+)', source))
        if p.suffix == ".fish":
            flags |= {"--" + v for v in re.findall(r' -l ([\w-]+)', source)}
        assert flags == expected, (p.name, flags ^ expected)
        assert not re.search(r'(?<![\w-])-(?:D|y)\b', source), p
    print(f"PASS option inventory: {len(expected)} public long options; no bulk removal or confirmation bypass")


def run(shell, args, env, cwd):
    p = subprocess.run([shell, *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=25)
    assert p.returncode == 0, (p.stdout, p.stderr)
    return p.stdout


def zsh_pty(shell, env, cwd):
    # Check the real line editor and completion engine, not just the grammar.
    import pty
    import select
    import time

    master, slave = pty.openpty()
    p = subprocess.Popen([shell, "-dfi"], cwd=cwd, env=dict(env, TERM="dumb", PROMPT="> "),
                         stdin=slave, stdout=slave, stderr=slave, start_new_session=True)
    os.close(slave)

    def send(data):
        os.write(master, data.encode())

    def until(token):
        data = b""
        end = time.monotonic() + 12
        while token not in data:
            left = end - time.monotonic()
            assert left > 0, (token, data[-1600:])
            ready, _, _ = select.select([master], [], [], left)
            if ready:
                data += os.read(master, 32768)
        return data

    try:
        send('autoload -Uz compinit; compinit -i -D; source "$SLAY_COMPLETIONS/slay.zsh"; '
             'showbuf() { print -r -- "$marker$BUFFER$marker"; BUFFER=""; zle reset-prompt; }; '
             'zle -N showbuf; bindkey "^G" showbuf; marker=@@; print ready-$marker\n')
        until(b"ready-@@")
        for before, after in [("slay --dry-r", "slay --dry-run"), ("slay -s p", "slay -s path"),
                              ("slay --size-unit g", "slay --size-unit gb"),
                              ("slay -d exa", r"slay -d example\ tree/")]:
            send(before + "\t\x07")
            frame = until(b"@@slay")
            if b"@@" not in frame.split(b"@@slay", 1)[1]:
                frame += until(b"@@")
            buffer = re.search(rb"@@(slay[^@]+)@@", frame).group(1).decode().rstrip()
            assert buffer == after, (before, repr(buffer), after, frame)
    finally:
        p.terminate()
        os.close(master)
        try:
            p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()


def exercise(name, exe, base, env):
    if name == "zsh":
        zsh_pty(exe, env, base)
    elif name == "bash":
        check = r"""
            set -eu
            source "$SLAY_COMPLETIONS/slay.bash"
            complete -p slay >/dev/null
            try() {
                local want="$1"; shift
                COMP_WORDS=("$@"); COMP_CWORD=$(("${#COMP_WORDS[@]}" - 1))
                _slay_complete
                [[ ${#COMPREPLY[@]} == 1 && ${COMPREPLY[0]} == "$want" ]]
            }
            try --dry-run slay --dry-r
            try "example tree" slay --directory exa
            try path slay -s p
            try gb slay --size-unit g
            try size slay --sort = si
            try --sort=size slay --sort=si
            COMP_WORDS=(slay --delete-a); COMP_CWORD=1; _slay_complete
            [[ ${#COMPREPLY[@]} == 0 ]]
        """
        run(exe, ["--norc", "--noprofile", "-c", check], env, base)
    elif name == "fish":
        check = r"""
            source "$SLAY_COMPLETIONS/slay.fish"; or exit 1
            for pair in 'slay --dry-r|--dry-run' 'slay -s p|path' 'slay --size-unit g|gb'
                set -l parts (string split '|' $pair)
                set -l candidates (complete -C "$parts[1]" | string replace -r '\t.*$' '')
                contains -- "$parts[2]" $candidates; or exit 1
            end
            not string match -q '*delete-all*' (complete -C 'slay --delete-a')
        """
        run(exe, ["--no-config", "-c", check], env, base)
    elif name in {"pwsh", "powershell"}:
        check = r"""
            $ErrorActionPreference='Stop'
            . (Join-Path $env:SLAY_COMPLETIONS 'slay.ps1')
            foreach ($pair in @(
              @('slay --dry-r','--dry-run'), @('slay -s p','path'),
              @('slay --size-unit g','gb'), @('slay --sort=si','--sort=size'),
              @('slay.exe --dry-r','--dry-run')
            )) {
              $found = (TabExpansion2 $pair[0] $pair[0].Length).CompletionMatches.CompletionText
              if ($found -cnotcontains $pair[1]) { throw "$($pair[0]): $found" }
            }
            $cmd = 'slay --delete-a'
            if ((TabExpansion2 $cmd $cmd.Length).CompletionMatches.CompletionText -contains '--delete-all') {
              throw 'Deletion must not be suggested'
            }
        """
        run(exe, ["-NoProfile", "-NonInteractive", "-Command", check], env, base)
    print(f"PASS {name}: registered native completions, actual options and values")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shell", choices=["inventory", "bash", "zsh", "fish", "powershell", "pwsh"], nargs="+")
    args = parser.parse_args()
    inventory()
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / "example tree").mkdir()
        marker = base / "slay-was-called"
        for fn in ["slay", "slay.exe"]:
            shim = base / fn
            shim.write_text('#!/bin/sh\ntouch "$SLAY_CALL_MARKER"\nexit 99\n')
            shim.chmod(0o755)
        env = dict(os.environ, HOME=tmp, ZDOTDIR=tmp, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_DATA_HOME=tmp,
                   POWERSHELL_TELEMETRY_OPTOUT='1', POWERSHELL_UPDATECHECK='Off',
                   PATH=tmp+os.pathsep+os.environ["PATH"], SLAY_COMPLETIONS=str(FILES),
                   SLAY_CALL_MARKER=str(marker))
        for name in args.shell:
            if name == "inventory":
                continue
            exe = shutil.which(name)
            assert exe, f"Missing shell: {name}"
            exercise(name, exe, base, env)
            assert not marker.exists(), "Completion started Slay"
