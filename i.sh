#!/bin/sh
# SLAY source preview launcher. No public binary release.
# Run by the documented immutable, buffered one-paste command.
# It executes in the caller's shell only to append a verified user install
# directory to this shell's PATH. All download/build work is a subshell.
if command -v __slay_preview_install >/dev/null 2>&1; then
  printf '%s\n' 'SLAY preview: reserved launcher function already exists; no change made.' >&2
  false
else
  __slay_preview_install() {
    local slay_dir old_path
    slay_dir=$(
      p=$(mktemp "${TMPDIR:-/tmp}/slay-bootstrap.XXXXXXXXXX") || exit 1
      trap 'rm -f "$p"' EXIT
      curl --fail --silent --show-error --location --proto "=https" --proto-redir "=https" \
        --max-time 60 --max-filesize 1048576 \
        "https://raw.githubusercontent.com/ThunderKhan/slay/89542cf5135508de3d549ef7f9f05c87b7416a5e/tools/preview_install.py" -o "$p" &&
      python3 -I -c 'import hashlib,sys;sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "Bootstrap checksum mismatch")' \
        "$p" "4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5" &&
      python3 -I "$p" install
    ) || return 1

    if [ -z "$slay_dir" ]; then
      printf '%s\n' 'SLAY preview: no verified install directory; PATH unchanged.' >&2
      return 1
    fi
    if command -v slay >/dev/null 2>&1; then
      printf 'Installed at %s; existing slay left unchanged.\n' "$slay_dir"
      return 0
    fi
    old_path=${PATH-}
    export PATH="${PATH:+$PATH:}$slay_dir"
    if [ "$(command -v slay)" != "$slay_dir/slay" ] || ! slay --version; then
      export PATH="$old_path"
      printf '%s\n' 'Could not verify installed slay; PATH unchanged.' >&2
      return 1
    fi
  }
  if __slay_preview_install; then
    unset -f __slay_preview_install
    true
  else
    unset -f __slay_preview_install
    false
  fi
fi
