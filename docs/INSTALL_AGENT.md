# Install Slay with an assistant

**Release gate:** Slay is still under native compatibility and safety review. The
current source package version is `0.1.0`, but that is not a published release.
There is no official public Slay binary download or registry package to point
an installation assistant at yet. Do not invent a release URL or install an
unreviewed draft. Once a release is approved, provide its official repository
release location, exact version/source revision, native archive and an expected
SHA-256 obtained from a trusted release channel.

## One local install command

The OS-native installer runs from a **trusted matching source checkout** after
the verified release ZIP is available locally. No Python, Blood, administrator
rights or registry package is required. These are filename examples from the
local packer, not downloadable releases today. Once an approved official release
actually exists, the same script accepts its exact pinned asset HTTPS URL.

Windows (PowerShell 5.1+):

```powershell
.\tools\install.ps1 install -Archive .\slay-0.1.0-windows-x86_64.zip -Sha256 '<TRUSTED_SHA256>'
```

Linux (or substitute the approved macOS arm64 ZIP):

```sh
sh tools/install.sh install ./slay-0.1.0-linux-x86_64.zip '<TRUSTED_SHA256>'
```

Use the approved release's matching source and replace the placeholder with its
independently trusted SHA-256. The script verifies the ZIP and installs into a
new versioned directory in user-local bin (`~/.local/bin/` or
`%LOCALAPPDATA%\Slay\bin\`). It prints the absolute executable path and
refuses overwrite, incompatible CPU/OS or checksum mismatch. No PATH changes
are performed automatically. Verify version and a read-only disposable scan
before adding the exact directory to user PATH, only if explicitly approved.
To uninstall: `sh tools/install.sh uninstall` (POSIX) or
`.\tools\install.ps1 uninstall` (Windows), with the same source and any custom
location. See [the complete installer and release boundary](DISTRIBUTION.md).

## Future clean-computer single command

These templates are deliberately **not live install commands**. They need a
verified approved source commit, version, platform, installer SHA-256 and archive
SHA-256. The installer and archive are both authenticated independently by their
trusted expected hashes; the installer is never piped into a shell. Substitute
all placeholders from an approved release; do not use today's draft or guessed
values. Keep the same pinned installer for later uninstall, or re-fetch and
re-verify it with the same trusted digest.

POSIX (Linux x86-64 shown; select the approved macOS arm64 asset on that host):

```sh
( set -eu; p=$(mktemp); trap 'rm -f "$p"' EXIT; curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 60 'https://raw.githubusercontent.com/ThunderKhan/slay/<APPROVED_COMMIT>/tools/install.sh' -o "$p"; if command -v sha256sum >/dev/null; then h=$(sha256sum < "$p" | awk '{print $1}'); else h=$(shasum -a 256 < "$p" | awk '{print $1}'); fi; [ "$h" = '<TRUSTED_INSTALLER_SHA256>' ]; sh "$p" install 'https://github.com/ThunderKhan/slay/releases/download/v<APPROVED_VERSION>/slay-<APPROVED_VERSION>-linux-x86_64.zip' '<TRUSTED_ARCHIVE_SHA256>' )
```

Windows PowerShell:

```powershell
& { $ErrorActionPreference='Stop'; $p=Join-Path ([IO.Path]::GetTempPath()) ('slay-install-'+[Guid]::NewGuid()+'.ps1'); try { curl.exe --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 60 'https://raw.githubusercontent.com/ThunderKhan/slay/<APPROVED_COMMIT>/tools/install.ps1' -o $p; if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash -ne '<TRUSTED_INSTALLER_SHA256>') { throw 'Installer checksum/download refused' }; & $p install -Archive 'https://github.com/ThunderKhan/slay/releases/download/v<APPROVED_VERSION>/slay-<APPROVED_VERSION>-windows-x86_64.zip' -Sha256 '<TRUSTED_ARCHIVE_SHA256>'; if ($LASTEXITCODE -ne 0) { throw 'Slay installation failed' } } finally { if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p } } }
```

Do not bypass PowerShell execution policy if it refuses the verified script.
Until release approval, the complete native install path is rehearsed only with
local fixture archives and matching source; these network commands remain
conditional publication templates, not network-tested release instructions.

## Copyable agent prompt (use after release approval)

> Install **Slay** on this computer only. Use the official pinned release I
> provide: **[approved version / source commit]**, **[official trusted release
> location]**, **[trusted native archive SHA-256]**. Confirm the release exists
> and matches these values; if they are missing, unverified, or the release is
> not yet approved, stop and report that rather than invent a URL or use a draft.
>
> Detect the actual OS, CPU architecture and approved platform support before
> selecting its native archive. Use only the official matching release
> OS-native shell/PowerShell installer source and archive; no Python prerequisite. Compare the archive's SHA-256 with the
> independently trusted expected digest; refuse mismatches, unsupported
> platforms, existing destinations, or corrupt archives. Do not use `curl | sh`,
> pipe a fetched script to a shell, bypass checksum verification, or substitute
> an npm adapter for the full native Slay CLI. Do not use sudo or administrator
> rights by default. Install into the dedicated new current-user directory;
> change the user's PATH only with my explicit approval, and never alter global
> settings or overwrite another installation.
>
> After installing, use the actual absolute executable path to verify
> `slay --version` against the approved version. Create a disposable test project
> containing a sample `node_modules` folder and run only a read-only JSON scan
> of that specific fixture. Check that its marker file is still intact. Do not
> enable, request or perform cleanup or deletion, including on real projects;
> do not use `-D`, `--delete-all`, delete confirmations or destructive APIs. If
> verification fails, stop and tell me what happened; don't retry with elevated
> access. Report the installed path, version, detected platform, checksum
> result, read-only smoke result and the matching uninstall command. Preserve
> existing installations and user files.
