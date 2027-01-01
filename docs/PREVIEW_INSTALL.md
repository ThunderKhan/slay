# Single-paste source preview (not a released binary)

Slay is under compatibility and release verification. The native preview at
`720ff8f9668ac4c7c8050a9ef7b3e59a90721311` is the exact source used by this
bootstrap. It is **not** an official release. No GitHub Release, registry package,
public binary URL or signed-off cross-platform removal is implied.

## What the command does

On Linux x86-64 and macOS arm64 (**Bash or zsh**), or Windows x86-64
(**Windows PowerShell 5.1+**), the short pasted command buffers the small
reviewable launcher (`i.sh` or `i.ps1`) from the public Slay GitHub repository.
The POSIX process substitution emits script text only after the whole HTTPS
download succeeds and is nonempty; otherwise it emits a failing `return 1`.
PowerShell buffers a complete successful, nonempty response before creating
its script block. Both refuse redirects. The launcher executes in the caller
shell/process so it can activate a verified current-session PATH. This is
execution of downloaded code: only copy the reviewed pinned command below.

The initial compact launcher is authenticated by HTTPS and the reviewed
public Git commit reference, **not** a user-side inline launcher digest.
The 16-character prefix in the short URL resolves to the full reviewed Git
commit, and native CI compares actual public response bytes with that exact
commit before executing the paste. The generator below reports the full commit,
SHA-256 and launcher URL for independent review. If you require first-stage
checksum verification on your own machine, use the longer direct Python
bootstrap command in the following section. Neither method streams an
unverified mutable remote script directly into a shell.

Inside the reviewed launcher, the existing Python bootstrap is downloaded from
its fixed full commit and independently compared against the pinned SHA-256
`4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5`
before execution. No administrator or sudo access is needed.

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

Do not use a moving branch URL or a draft that has not passed native acceptance.
From a checkout of the exact reviewed launcher commit run:

    python tests/distribution/short_preview_commands.py --ref <full-reviewed-launcher-commit> --print-commands

This emits the short POSIX and PowerShell launch commands, their full Git
reference, launcher URLs and exact SHA-256 values. Read the corresponding
`i.sh` or `i.ps1` source at the full commit before trusting the initial HTTPS
launcher. Native acceptance verifies the short public GitHub URLs match exact
commit bytes directly, downloads fail closed, empty/partial response cannot
execute, internal wrapper checksum is enforced, actual same-shell Slay
resolution works, a colliding command is preserved, retry cannot overwrite,
and guarded uninstall refuses changed owned files. No preview release asset or
mutable URL is used.

### Explicit first-stage checksum and matching uninstall

The previous independently checksum-verifying Python bootstrap remains at
`89542cf5135508de3d549ef7f9f05c87b7416a5e`. To generate the longer command
that explicitly verifies its SHA-256 before executing, and the matching
ownership-checked uninstall command:

    python tests/distribution/preview_commands.py --ref 89542cf5135508de3d549ef7f9f05c87b7416a5e --print-commands

The longer install uses no abbreviated launcher ref. It and the uninstall
path were independently verified on three native platforms. Native release
gates remain separate.

No preview artifacts are uploaded as installable binaries. Previous Actions
artifacts contain test receipts/measurements with retention expiry, not
stable public downloads.
