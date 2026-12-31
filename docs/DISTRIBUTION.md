# Local distribution rehearsal

There is no published release implied by these instructions. Use trusted source and an
exact verified revision. The CLI is a native Blood executable, not an npm wrapper.
Build natively for Linux x86-64, macOS arm64 or Windows x86-64. Removal is supported
only where the integration tests verify containment; macOS and Windows currently refuse it.

## Stage and verify a binary

Build with the pinned Blood toolchain and use an empty output directory:

    blood pkg fetch
    git diff --exit-code -- package.lock
    blood build --frozen --release -o slay
    python tools/distribution.py pack ./slay artifacts --toolchain <extracted-blood-0.0.26>

On Windows, build and package `slay.exe` instead. Pass the directory in the verified compiler extraction containing `LICENSE`, `THIRD-PARTY-NOTICES.md`, and `UNICODE-LICENSE.txt`, not necessarily its executable directory. The frozen build uses the committed dependency lock. This writes a platform-tagged ZIP
and SHA-256 checksum. Obtain the expected digest from the trusted builder; a checksum
downloaded beside an untrusted archive does not authenticate its source.

### Install in one command (native OS installer)

Once a trusted builder has supplied the approved archive, its independently
trusted digest, and the matching **trusted installer source**, use one command.
No Python installation is required for this end-user entry point or at runtime.
The POSIX shell installer uses standard `unzip`, `sha256sum` or `shasum`, and
`curl` only for an approved online release. Windows uses PowerShell 5.1+ and its
built-in .NET ZIP and SHA-256 APIs (Windows `curl.exe` only for an online release).

Linux (for macOS arm64 substitute its native ZIP):

```sh
sh tools/install.sh install ./slay-0.1.0-linux-x86_64.zip '<TRUSTED_SHA256>'
```

Windows PowerShell:

```powershell
.\tools\install.ps1 install -Archive .\slay-0.1.0-windows-x86_64.zip -Sha256 '<TRUSTED_SHA256>'
```

These filenames are the local packer format, **not published release URLs**.
Each script also accepts the exact official GitHub release asset URL pinned to
its version and platform *once that release actually exists and is approved*.
No unversioned/latest URL, arbitrary download host, automatic upgrade, blind
network script execution, or registry/package publication. Obtain or inspect the
installer from the same approved source revision before invoking it. `0.1.0` is
an unreleased source version today; do not use an invented URL or digest.

By default the installers create a new dedicated versioned directory under
`~/.local/bin/` (Linux/macOS) or `%LOCALAPPDATA%\Slay\bin\` (Windows), then
print the absolute executable path. An explicit custom new directory is supported
as the last POSIX argument or Windows `-Destination <directory>`; its parent must
already exist. No sudo/admin, registry write, shell profile edit, global symlink,
PATH change, hidden service or overwrite. Only required user-local bin parents
may be created. Use the absolute executable path to run immediately; add the
printed directory to **user** PATH only with explicit user approval and remove
that reference separately if uninstalling. [Run `slay` from any directory](INSTALL_AGENT.md#run-slay-from-any-directory) shows the read-only `bin-dir` check, collision-safe session setup and optional per-user persistence. The installer verifies platform/version
archive name, exact expected regular members, archive size and declared expanded
member/total ZIP sizes, independent SHA-256 and executable CPU format (including
the minimum native header length) before creating the dedicated install directory.
These are consistency checks on an independently authenticated release artifact,
not adversarial archive-parser isolation or a substitute for a trusted digest.
Header checks do not authenticate an executable or prove that it can run;
the subsequent actual `--version` and read-only scan verification remain required.
A failed partial write leaves the new directory for inspection, never overwrites
existing data.

One-command uninstall, using the matching source and platform installer after
closing Slay:

```sh
sh tools/install.sh uninstall
```

```powershell
.\tools\install.ps1 uninstall
```

Append the same custom install location if one was used (`-Destination` on
Windows). Uninstall first verifies the record location, version, platform and
hashes of every remaining installed member; it removes only the recorded known
package files and installation record. Altered files, a copied record in an
unrelated location, non-regular entries and reparse points are refused. It never
recursively removes a directory; unrelated entries remain intact. Interrupted
uninstall may be retried; already-missing owned files are allowed. This follows
the trusted local account model, not protection from concurrent malicious
same-privilege code. Do not elevate permissions to work around refusal.

The Python `tools/distribution.py install|uninstall` commands remain internal
portable packaging/CI tooling; those records use a separate format. Do not mix
uninstallers or consider that internal route the end-user installation command.

[Copyable installation-agent instructions](INSTALL_AGENT.md)

## Node consumers

From the same source revision, run `npm ci --ignore-scripts` in `adapter/`, then from
the repo root run `python tools/distribution.py pack-adapter artifacts`. Install the
local `slay-npkill-adapter-0.1.0.tgz` only after checking the digest from the trusted
builder with `python tools/distribution.py verify-adapter <tgz> <expected-SHA256>`.
In a consumer project run `npm install --ignore-scripts <absolute-path-to-tgz>`. This may resolve RxJS from npm.
Set `SLAY_BIN` to the **absolute path** of the matching native executable.
Import `Npkill` from `slay-npkill-adapter`. Use `npm uninstall slay-npkill-adapter`
in that consumer workspace to remove it. No automatic downloads or package publication.

## Rehearsal and benchmarks

Run `python tests/distribution/check.py <release-binary> <extracted-blood-0.0.26> --removal-policy required|refused` on
each native OS; explicitly choose the promised policy, not a fallback based on observed failures. With dependencies installed in `adapter/`, run
`python tests/distribution/adapter.py <release-binary> <extracted-blood-0.0.26>` to exercise npm tarball install,
an actual public API scan through a freshly installed native bundle, package declaration typecheck, and uninstall in a temporary consumer project. The rehearsal builds a temporary consumer lockfile from the verified local tarball and the runtime entries of `adapter/package-lock.json`. It runs `npm ci --offline` against the same cache used by dependency preparation. No installed modules are copied and no registry metadata or network access is needed during the consumer install.

On Linux build the pinned npkill oracle as in [REFERENCE.md](REFERENCE.md). With GNU
time and Python 3.11+ run:

    python tests/distribution/benchmark.py <release-binary> <built-npkill-checkout> <new-result.json> --mode full
    python tests/distribution/benchmark.py <release-binary> <built-npkill-checkout> <new-result.json> --mode discovery

This read-only workload compares result paths, **allocated** bytes, exact project
timestamps and risk flags against independent fixture expectations before reporting any
timing. It alternates tool order, uses separately recreated identical trees, and keeps raw
first-result/completion times, peak RSS, sample counts, p95 and medians by group.
The full workload measures age and allocated size; discovery mode disables both.
`--mode allocation` measures size without age. Reported raw observations include the
source revision, binary digest, executable size, upstream revision, candidate count,
normalized output digest, CPU affinity, filesystem and options. GNU time measures the
command's maximum resident memory, not the simultaneous aggregate of its child processes.
First-touch of a freshly populated fixture is not a device cold-cache measurement.
Do not generalize from one fixture or claim a speedup when outputs differ. No release
has passed solely because a packaging or benchmarking script exists.

## Installed-product acceptance and release boundary

The Distribution rehearsal verifies the exact frozen release executable **after
checksummed archive extraction** into an isolated user-local install. It checks
all archive member bytes, package metadata, executable format, version, existing
destination rejection, a changed-file or unrelated-directory uninstall refusal,
and leaves unrelated data untouched during one-command uninstall. The actual OS
installer also refuses a wrong-platform or wrong-version ZIP name, an alternate
CPU header and truncated matching header, and unexpected, duplicate or
path-escaping ZIP members, without launching any malformed binary or creating an
install directory. A synthetic sibling-version record and an incomplete install
without a record remain untouched; this is not an upgrade between two released
versions. It exercises a custom path with spaces. With the first owned file
already missing, a modified remaining file blocks uninstall without any
additional changes; after restoration, retry removes only known files. These
are simulated on-disk partial-install and partial-uninstall states, not live
process-interruption or kernel-recovery tests. It uses no
network for the native install transaction; the earlier compiler and optional
adapter dependency preparation can use the network. Do not describe that as a
network-isolated operating-system audit.

A policy selected before the run discriminates supported removal from deliberate
unsupported-platform refusal:

| Platform | Current rehearsal expectation | Full release expectation |
| --- | --- | --- |
| Linux x86-64 | `required` (guarded fixtures) | `required` |
| macOS arm64 | `refused` (no mutation) | `required` only when safe native support is proven |
| Windows x86-64 | `refused` (no mutation) | `required` only when safe native support is proven |

`required` demands successful ordinary fixture removal, preserved non-target and
outside markers, real human confirmation/cancellation, dry-run nonmutation,
JSON and JSON-stream authorization/outcomes, and private-console selected-folder
confirmation plus mode restoration. `refused` demands non-success on a valid
candidate after actual confirmation, no staged or removed fixture bytes, and
clear failure output; it cannot count as supported deletion. Installed required
mode also requires a failure on an obstruction (disposable FIFO on POSIX; retained
no-delete-sharing and read-only marker on Windows). If the operation actually
quarantines data, the test checks that the real stage is identified in the
recovery diagnostic and the marker remains recoverable inside the generated
fixture. If the operation refuses before staging, it records that outcome, **not**
a successful staged-recovery proof. Separate adversarial and deterministically
interrupted guard tests on the exact native candidate are still required.

The normal PR/push matrix uses the current rehearsal policies above. A draft
branch named `release/acceptance-<revision>` triggers strict all-platform `required`
checks via its PR; a manual or reusable workflow call can set
`require_all_native_removal: true` (the default for those entry points). Strict
mode must fail rather than accept a still-disabled host. This is a reusable gate,
not a request to change product support solely to satisfy a test. Update ordinary
platform expectations only after native guard and independent acceptance evidence
justify the change. Native kernel/ancestry/identity/reparse/race and interrupted
recovery tests are separate gates; an ordinary fixture pass is not their replacement.

All three jobs retain per-host JSON evidence (actual source revision/tree, archive
and binary hashes, policy and observed cases), and Linux additionally retains
verified benchmark JSON. The workflow has read-only repository permissions and
no package/registry/release publication or executable artifact upload. A green
rehearsal while any required platform is refused is not a complete release. A
future strict pass also needs independent review, the exact T013/T014 parity gate,
actual cold-cache benchmark evidence on a suitable machine and explicit release
approval. Do not publish an incomplete user-downloadable preview.
