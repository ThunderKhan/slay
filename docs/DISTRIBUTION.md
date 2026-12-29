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

    python tools/distribution.py install <platform-ZIP> <64-character-SHA256> <new-install-directory>

Use the installer from the **same source revision** as the binary. It refuses existing
directories, unexpected archive entries, version/target filenames, and incompatible executable
formats. The installed binary needs neither Python nor Blood. Use its absolute path
or add its dedicated directory to PATH. Run `slay --version`, then try
`slay --json --no-stats -d <disposable-projects-folder>`. Scans are read-only; a
match is not permission to remove data. Never try deletion on your home or a real
checkout to verify installation.

**Upgrade:** install into a fresh versioned directory, check its version and a read-only scan,
then switch PATH (and SLAY_BIN if applicable). Keep the old directory for rollback.
**Uninstall:** remove PATH/SLAY_BIN references and only the executable, LICENSE, NOTICE.md
and USAGE.md plus the three BLOOD license/notice files inside that dedicated install directory; remove the directory once empty.
No global symlink, services or shell startup files are created.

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

Run `python tests/distribution/check.py <release-binary> <extracted-blood-0.0.26>` on
each native OS. With dependencies installed in `adapter/`, run
`python tests/distribution/adapter.py <release-binary> <extracted-blood-0.0.26>` to exercise npm tarball install,
an actual public API scan through a freshly installed native bundle, package declaration typecheck, and uninstall in a temporary consumer project.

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

## Continuous integration and release boundary

The Distribution rehearsal workflow builds from the actual checkout, runs a fresh native
install and consumer tarball install on each supported host, and retains Linux JSON timing
evidence as a temporary Actions artifact (not a downloadable product release). MacOS and
Windows checks must verify unsupported removal fails closed on a disposable fixture.
The workflow deliberately has no registry or GitHub Releases permissions. T013 parity
including unavailable platform removal behavior, true cold-cache measurements (on a
dedicated machine), and independent evidence review remain release gates. A green
distribution job alone does not authorize publication or claim complete npkill parity.
