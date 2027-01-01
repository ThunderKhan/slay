# Install the native SLAY source preview with npx

From the current main branch:

```sh
npx ThunderKhan/slay install
```

The short command executes GitHub's current default branch. Review the installer first; for reproducibility, use `npx ThunderKhan/slay#4380406b390ef13fb4c8779e3956efb39077e9be install` to select the reviewed launcher commit. Both build the pinned native source described below. npm may ask whether to run the GitHub package; confirm only after reviewing the source. No registry package, release binary, or release endpoint is implied.

npx runs a temporary source installer with an explicit `install` argument. Merely installing the source launcher or running it without this argument does not build or fetch a native binary. Neither the source package nor the generated native package uses npm lifecycle scripts. After building from immutable inputs, the installer packs the validated executable and notices into a local package and asks npm to install that package offline into your existing user-owned global prefix. It refuses an occupied package or slay command, and will not modify shell profiles. Check for a shell alias or function named `slay` first; a child process cannot inspect those. The npm global bin directory must already be on PATH and its prefix must be inside your home. No sudo, elevated shell, forced overwrite or registry publication is needed.

```sh
slay --version
slay
npm uninstall -g @thunderkhan/slay
```

Uninstall using the same npm prefix. During installation, after npm returns, the installer compares every installed file with the verified staging package, checks that its permanent npm launcher points at that package, and executes `slay --version` from a clean directory before announcing success. Windows uses its installed CMD shim for this check. The runtime resides entirely in the npm-owned package; there is no second install to clean up. Normal npm download-cache behavior is unchanged. Do not store your own files in the npm package.

**Prerequisites:** Node 22.15+, npm/npx, Python 3.12+, Git, curl and Clang 16+ plus its platform linker/SDK. POSIX additionally needs unzip and sha256sum or shasum. Preview targets: Linux x64, macOS arm64, Windows x64 with PowerShell 5.1+. The compiler is a roughly 128–145 MB download; the source build needs network access. The installed program does not fetch anything on launch. The Blood 0.0.26 compiler is checksum-pinned per platform, native source is pinned to 57a1b92db217defad6b85bb2efaf85bf829ea79a, and dependencies use the frozen lockfile. This is **a local native build**, not a byte-equivalence or publisher signature claim. The source installer checks the installed version and a disposable read-only scan before creating the local package. A launch-time digest checks accidental modification, not hostile account changes. Node startup and digest work add overhead to published native-only benchmark timings.

On Windows, if PowerShell reports that its execution policy disallows npm’s `.ps1` shims, use `npx.cmd ThunderKhan/slay install` and `slay.cmd` instead. No policy or machine-wide setting needs changing.

See the [practical native cleanup contract](../docs/12_PRACTICAL_REMOVAL_CONTRACT.md) for scope: Linux uses guarded cleanup; macOS and Windows use only trusted idle local workspaces, Windows on fixed local NTFS. Deletion is permanent and may be partial. Start with a dry run. The [older immutable source preview](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md) remains scan-only on macOS and Windows.

[Native Linux, macOS and Windows installer acceptance](https://github.com/ThunderKhan/slay/actions/runs/53102320477) covers the native package installation from the tested source; the short default-branch GitHub command was independently exercised with npm's noninteractive confirmation on Linux. These are source-preview tests, not release-archive or registry publication evidence.

When invoked from PowerShell 7, the installer removes the inherited `PSModulePath` from its Windows PowerShell 5.1 child only so built-in checksum cmdlets resolve normally. It does not change the caller’s shell environment or machine configuration.
