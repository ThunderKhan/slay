# Single-paste source preview (not a released binary)

Slay is under compatibility and release verification. The native preview at
`720ff8f9668ac4c7c8050a9ef7b3e59a90721311` is the exact source used by this
bootstrap. It is **not** an official release. No GitHub Release, registry package,
public binary URL or signed-off cross-platform removal is implied.

## What the command does

On Linux x86-64 and macOS arm64 (sh, Bash, zsh), or Windows x86-64
(Windows PowerShell 5.1+), the single pasted shell command downloads the
small Python bootstrap at an immutable Slay commit, compares its SHA-256
with the digest in the command, then executes it. No remote code is piped to
a shell. No administrator or sudo access is needed.

The command requires **Python 3.12+, Git, curl and Clang 16+** (POSIX also
requires unzip and sha256sum or shasum). The bootstrap downloads the
independently checksum-pinned Blood 0.0.26 compiler kit (roughly 128–145 MB),
fetches the exact reviewed source commit, builds the frozen dependency lock
locally, packages the native executable and invokes the matching native
installer. The finished executable is standalone; it needs none of those
build prerequisites to run. This is source-build time, not instant binary
download.

By default it installs only into a new versioned current-user directory:
`~/.local/bin/slay-0.1.0-<target>` or
`%LOCALAPPDATA%\Slay\bin\slay-0.1.0-windows-x86_64`. It refuses an existing
destination or checksum/CPU mismatch. An actual installed version and a
read-only scan of a generated temporary fixture must pass. The caller then
appends only the verified install directory to the **current shell** PATH
if no command with the name Slay already exists. It never changes profiles,
the registry, global settings, other installs or permanent PATH. Reopen the
terminal to undo the session PATH adjustment; see
[the existing install directory guide](INSTALL_AGENT.md#run-slay-from-any-directory)
for optional persistent user PATH setup and removal.

Use the exact matching uninstall command to fetch the pinned source and
invoke its ownership-checked native uninstaller; no compiler download or
build is needed for uninstall. This never removes unrelated files or
modifies PATH. Linux supports guarded cleanup; macOS and Windows remain
scan-only and refuse native removal during the preview.

## Obtain the exact reviewed paste strings

Do not invent a checksum, use a moving branch URL or use a draft that has
not passed native acceptance. From a checkout of the exact reviewed wrapper
commit run:

    python tests/distribution/preview_commands.py --ref <full-reviewed-wrapper-commit> --print-commands

This emits the independently computed wrapper SHA-256, and the complete
POSIX and PowerShell install and uninstall command strings. The repository's
`Single-paste preview installer` workflow runs these exact strings inside
disposable native runner homes, checks actual command resolution in the
same shell, wrong wrapper digest refusal, colliding command preservation,
retry refusal without overwrite, and recovery from a refused changed-file
uninstall. Native release gates remain separate.

No preview artifacts are uploaded as installable binaries. Previous Actions
artifacts contain test receipts/measurements with retention expiry, not
stable public downloads.
