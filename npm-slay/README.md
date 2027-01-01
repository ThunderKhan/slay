# Native source preview via npm

This is a development candidate, not a registry package, release binary, or supported default-branch command. To test this branch with an already configured **user-owned** global npm prefix on PATH:

```sh
npm i -g github:ThunderKhan/slay#edith/short-installer-internal
slay --version
npm uninstall -g @thunderkhan/slay
```

At review time replace the branch after # with the full reviewed commit for reproducibility. No package publication is needed. The shorter default-branch spelling does **not** work until the candidate is integrated there. Do not use sudo or --force, and do not install over an existing slay command. The npm prefix must be on PATH; this package never rewrites profiles. A globally installed package is managed by npm; uninstall with the same npm prefix. No separate home-directory copy is left behind.

This installs from source, not a universal precompiled download. Node 22.15+, npm, Python 3.12+, Git, curl and Clang 16+ and its platform linker/SDK are required. POSIX also needs unzip plus sha256sum or shasum. Supported hosts: Linux x64, macOS arm64 and Windows x64 (PowerShell 5.1+). Compiler download and dependencies need network access during installation. Install scripts must be allowed for this trusted package. If disabled, the launcher fails without executing/fetching a fallback. No network access is needed when launching the installed program.

The build pins reviewed SLAY source commit 57a1b92db217defad6b85bb2efaf85bf829ea79a and Blood 0.0.26 with per-platform compiler archive SHA-256. It builds using the frozen lockfile, runs the native package validator/installer inside npm's private package directory, then verifies the runtime version and a read-only synthetic scan. The local binary digest protects against accidental modification; it is not a reproducible-build or publisher signature. A compromised local account or mutable branch is not a trust boundary. Startup includes Node and an integrity check, so native benchmark timings do not describe this extra launcher overhead.
