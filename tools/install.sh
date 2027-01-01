#!/bin/sh
# Trusted, version-pinned installer. Run this checked-out script, never curl | sh.
set -eu
umask 077
export LC_ALL=C
version=0.1.0
fail() { printf 'slay install: %s\n' "$*" >&2; exit 1; }
case "$(uname -s):$(uname -m)" in
  Linux:x86_64) target=linux-x86_64 ;;
  Darwin:arm64) target=macos-arm64 ;;
  *) fail 'unsupported native OS/architecture' ;;
esac
name="slay-$version-$target.zip"
folder="slay-$version-$target"
record=.slay-native-install
members='BLOOD-LICENSE BLOOD-THIRD-PARTY-NOTICES.md BLOOD-UNICODE-LICENSE.txt LICENSE NOTICE.md USAGE.md slay'
sha() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum < "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 < "$1" | awk '{print $1}'
  else fail 'SHA-256 utility required'; fi
}
digest() {
  [ "${#1}" -eq 64 ] || fail 'provide an independently trusted 64-character SHA-256'
  case "$1" in *[!0123456789abcdefABCDEF]*) fail 'invalid SHA-256' ;; esac
  printf '%s' "$1" | tr 'A-F' 'a-f'
}
canonical_dir() { (cd -P "$1" && pwd -P); }
plain_dir() { [ -d "$1" ] && [ ! -L "$1" ] || fail "not an ordinary directory: $1"; }
plain_file() { [ -f "$1" ] && [ ! -L "$1" ] || fail "not an ordinary file: $1"; }
# New default parents are inside the current user's home only. Do not follow
# a symlink for an installer-owned parent or create unrelated parent paths.
dest_path() {
  requested=$1
  action=$2
  if [ -z "$requested" ]; then
    plain_dir "$HOME"
    parent=$(canonical_dir "$HOME")
    for part in .local bin; do
      parent="$parent/$part"
      if [ ! -e "$parent" ] && [ ! -L "$parent" ] && [ "$action" = install ]; then mkdir "$parent"; fi
      plain_dir "$parent"
    done
    requested="$parent/$folder"
  fi
  case "$requested" in /*) ;; *) requested="$PWD/$requested" ;; esac
  base=$(basename "$requested")
  case "$base" in ''|.|..) fail 'invalid installation directory' ;; esac
  parent=$(dirname "$requested")
  plain_dir "$parent"
  destination="$(canonical_dir "$parent")/$base"
  # The record is line-oriented; refuse newline/CR in the destination.
  case "$destination" in *"
"*|*"$(printf '\r')"*) fail 'invalid installation directory' ;; esac
}
cleanup_temp() {
  # Remove only our own explicitly named temporary entries, never a tree.
  if [ -n "${work:-}" ]; then
    for file in $members "$name"; do rm -f "$work/$file"; done
    rmdir "$work" 2>/dev/null || :
  fi
}
install() {
  [ "$#" -eq 2 ] || [ "$#" -eq 3 ] || fail 'usage: install.sh install ARCHIVE_OR_APPROVED_URL SHA256 [NEW_DIRECTORY]'
  source=$1
  expected=$(digest "$2")
  command -v unzip >/dev/null 2>&1 || fail 'unzip is required'
  work=$(mktemp -d "${TMPDIR:-/tmp}/slay-install.XXXXXXXX")
  trap cleanup_temp EXIT
  trap 'exit 1' HUP INT TERM
  case "$source" in
    "https://github.com/ThunderKhan/slay/releases/download/v$version/$name")
      command -v curl >/dev/null 2>&1 || fail 'curl is required to download the approved release'
      curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 268435456 "$source" -o "$work/$name" ;;
    *://*) fail 'not the exact official pinned release URL' ;;
    *) case "$source" in /*) ;; *) source="$PWD/$source" ;; esac
       [ "$(basename "$source")" = "$name" ] || fail 'wrong archive platform or version'
       plain_file "$source"
       [ "$(wc -c < "$source")" -le 268435456 ] || fail 'archive exceeds size limit'
       cp "$source" "$work/$name" ;;
  esac
  archive="$work/$name"
  [ "$(wc -c < "$archive")" -le 268435456 ] || fail 'archive exceeds size limit'
  [ "$(sha "$archive")" = "$expected" ] || fail 'archive checksum mismatch'
  actual=$(unzip -Z -1 "$archive" | sort)
  wanted=$(printf '%s\n' $members | sort)
  [ "$actual" = "$wanted" ] || fail 'unexpected, missing or duplicate ZIP entries'
  # Info-ZIP reports Unix entry type, expanded byte size and exact name.
  # The release packer always emits seven regular Unix-mode entries.
  listing=$(unzip -Z -l "$archive") || fail 'invalid ZIP archive'
  printf '%s\n' "$listing" | awk '$1 ~ /^-/ && $3=="unx" && $4~/^[0-9]+$/ && $4<=134217728 { count++; bytes+=$4 } END {exit !(count==7 && bytes<=268435456)}' || fail 'non-regular or oversized ZIP entries'
  # Explicit exact names streamed to new ordinary temp files, no bulk extract.
  for file in $members; do unzip -p "$archive" "$file" > "$work/$file" || fail "cannot verify ZIP member: $file"; done
  hex=$(od -An -v -tx1 -N20 "$work/slay" | tr -d ' \n')
  case "$target:$hex" in
    linux-x86_64:7f454c460201????????????????????????3e00)
      [ "$(wc -c < "$work/slay")" -ge 64 ] || fail 'truncated executable header' ;;
    macos-arm64:cffaedfe0c000001*)
      [ "$(wc -c < "$work/slay")" -ge 32 ] || fail 'truncated executable header' ;;
    *) fail 'executable CPU/format mismatch' ;;
  esac
  dest_path "${3:-}" install
  [ ! -e "$destination" ] && [ ! -L "$destination" ] || fail 'installation destination already exists'
  mkdir "$destination" || fail 'cannot create new installation directory'
  plain_dir "$destination"
  for file in $members; do (set -C; cat "$work/$file" > "$destination/$file") || fail 'incomplete install; inspect the new directory'; done
  chmod u+x "$destination/slay"
  (
    set -C
    {
      printf 'slay-native-install-v1\n%s\n%s\n%s\n%s\n' "$version" "$target" "$destination" "$expected"
      for file in $members; do printf '%s  %s\n' "$(sha "$destination/$file")" "$file"; done
    } > "$destination/$record"
  )
  printf 'Installed: %s/slay\nNo PATH or system settings changed. To use the bare slay command, see docs/INSTALL_AGENT.md#run-slay-from-any-directory.\n' "$destination"
}
check_install() {
  purpose=$1
  shift
  [ "$#" -le 1 ] || fail 'expected at most one installed directory'
  dest_path "${1:-}" "$purpose"
  plain_dir "$destination"
  manifest="$destination/$record"
  plain_file "$manifest"
  [ "$(wc -c < "$manifest")" -le 16384 ] || fail 'installation record too large'
  # Validate all known members before beginning, including record location.
  {
    IFS= read -r header; IFS= read -r got_version; IFS= read -r got_target; IFS= read -r got_dir; IFS= read -r archive_hash
    [ "$header" = slay-native-install-v1 ] && [ "$got_version" = "$version" ] && [ "$got_target" = "$target" ] && [ "$got_dir" = "$destination" ] || fail 'record does not match this location and version'
    [ "$(digest "$archive_hash")" = "$archive_hash" ] || fail 'invalid archive digest in install record'
    for file in $members; do
      IFS= read -r row
      expected=${row%%  *}
      [ "$row" = "$(digest "$expected")  $file" ] || fail 'unexpected installed member record'
      if [ -e "$destination/$file" ] || [ -L "$destination/$file" ]; then
        plain_file "$destination/$file"
        [ "$(wc -c < "$destination/$file")" -le 134217728 ] || fail 'altered file exceeds limit'
        [ "$(sha "$destination/$file")" = "$expected" ] || fail "changed installed member: $file"
      elif [ "$purpose" = bin-dir ]; then fail "missing installed member: $file"
      fi
    done
    if IFS= read -r extra || [ -n "$extra" ]; then fail 'extra installation record entry'; fi
  } < "$manifest"
}
bin_dir() {
  check_install bin-dir "$@"
  case "$destination" in *:*) fail 'directory contains the PATH separator' ;; esac
  [ -x "$destination/slay" ] || fail 'installed slay is not executable'
  # Do not recommend placing other, unrecorded programs on PATH. All seven
  # owned members and the manifest above must exist; count hidden entries too.
  count=0
  for entry in "$destination"/* "$destination"/.[!.]* "$destination"/..?*; do
    if [ -e "$entry" ] || [ -L "$entry" ]; then count=$((count + 1)); fi
  done
  [ "$count" -eq 8 ] || fail 'install directory contains unrecorded entries; use the absolute executable path instead'
  printf '%s\n' "$destination"
}
uninstall() {
  check_install uninstall "$@"
  # Binary first; preserve unverifiable or unrelated files. Never recurse.
  for file in slay BLOOD-LICENSE BLOOD-THIRD-PARTY-NOTICES.md BLOOD-UNICODE-LICENSE.txt LICENSE NOTICE.md USAGE.md; do
    if [ -e "$destination/$file" ] || [ -L "$destination/$file" ]; then plain_file "$destination/$file"; rm "$destination/$file"; fi
  done
  rm "$manifest"
  if ! rmdir "$destination" 2>/dev/null; then printf 'Unrelated files remain in: %s\n' "$destination"; fi
  printf 'Removed verified Slay files from: %s\n' "$destination"
}
[ "$#" -ge 1 ] || fail 'usage: install.sh install|bin-dir|uninstall ...'
action=$1; shift
case "$action" in install) install "$@" ;; bin-dir) bin_dir "$@" ;; uninstall) uninstall "$@" ;; *) fail 'unknown action' ;; esac
