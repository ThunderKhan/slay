# T014 combined 57a1b92 replication protocol: controlled mount-cold Linux namespace

**Status before execution: preregistered replication; no 57a1b92 mount-cold observations yet.** This tests coldness of
an isolated, mounted fixture filesystem under Linux, not the physical
storage device, underlying host caches or executable startup cache. It
is separate from the earlier [paired CLI comparison](T014_STUDY.md) and
[previous 720ff8f warm/first-touch report](https://github.com/ThunderKhan/slay/blob/33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md).
The earlier [mount-cold study at f31fe51](https://github.com/ThunderKhan/slay/blob/6123771e3677e78d5fe4b64f6df23565b45125c3/docs/evidence/T014_COLD_CACHE_RESULTS.md), [720ff8f mount-cold replication](https://github.com/ThunderKhan/slay/blob/46a704c99c3e9342a2198fff7c20d3850612a0ed/docs/evidence/T014_COLD_CACHE_CURRENT_RESULTS.md) and [335d463 warm and mount-cold report](https://github.com/ThunderKhan/slay/blob/259ac62861f2a2004af17d464658c7147f7509c4/docs/evidence/T014_335D463_RESULTS.md) passed on dedicated hosted VMs but used different executables. This replication changes only the core pin, exact executable digest, branch, protocol filename and provenance references. The frozen workload, schedule, calibration thresholds, measurements and analysis remain the same. Earlier observations remain separate; no causal or universal performance comparison is implied. The integrated [Distribution run 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446), [Slay CI run 52972112526](https://github.com/ThunderKhan/slay/actions/runs/52972112526) and [Completions run 52972112449](https://github.com/ThunderKhan/slay/actions/runs/52972112449) already passed all nine exact candidate jobs including the revised Windows/macOS practical-removal scope and controlled Windows partial-outcome fixture. HEAD `57a1b92db217defad6b85bb2efaf85bf829ea79a` and actual PR checkout `3806676ff67c6e71bf0eb040d9a041c0c38585ca` have identical tree `d4c15c7282be281b0a3a56aeea636bd6653fadd9`. The integrated warm/first-touch study has 480 validated invocations and 52,480 checked candidate observations. Independent review reproduced all 12 strata, 24 bootstrap intervals and six expected fixture digests from original raw artifact 18333021706 (ZIP SHA-256 `8e33781ddc8d49d645f44d51d4f7df174baee2537678e13e813ebc6196280e42`), bound to Linux installed-acceptance artifact 18333067490 (ZIP SHA-256 `e2ceea0c3cd06fa9b96ae002d444c5987eac6d839a4e5e986ceff17fdd2b2ffa`; receipt JSON SHA-256 `5608413f2c70aaf5a2fa89fa0e5b09a15cec8a3f41f6108cb8e9336d17181d47`). Independent installer review confirmed the exact Linux executable digest. That study's first-touch condition is not mount-cold. The new scoped run remains read-only; it does not exercise removal.

## Method and reason for the scope

GitHub documents [fresh VMs for standard hosted jobs](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) and [hosted versus self-hosted runner identity](https://docs.github.com/en/actions/reference/workflows-and-actions/variables).
Use a standard `ubuntu-24.04` GitHub-hosted job and refuse self-hosted jobs,
containers not supporting the required operations, other repository/branch origins and root
benchmark execution. Do not run this procedure on a developer or shared
machine. It needs a runner that supports local read-only loop mounts and
direct I/O. There is no system-wide cache eviction or mount of a real drive.

The [Linux superblock shutdown path](https://github.com/torvalds/linux/blob/v6.12/fs/super.c)
prunes directory-entry caches and evicts the filesystem's inodes on full
shutdown. Instead of changing system-wide cache state, use a regular, new
128 MiB ext4 image generated entirely under the job's temporary directory.
The unprivileged preparation step formats only that exclusive regular file;
a scoped privileged attach/mount makes it read-only, direct-I/O enabled,
noexec, nosuid and nodev. Direct I/O on the
[loop backing file](https://man7.org/linux/man-pages/man4/loop.4.html)
avoids relying on the VM's buffered page-cache reads of the image file.
This says nothing about physical or provider-managed storage caches.

For each pair and tool, fully **unmount**, verify teardown and detach the
loop device, then attach and mount the identical immutable image afresh.
This is not a remount of a still-active filesystem. Confirm the unique
backing path, loop read-only and direct-I/O flags, filesystem type and
mount flags. Refuse unknown identities, extra mounts or failed detach;
never force/lazy unmount or detach an unidentified device. All timed
invocations remain unprivileged, read-only and scoped to the generated
`scan/` subtree. Each receives a new empty temporary home; the warm repeat
gets that same home and mount after the first invocation. No writes,
cleanup/delete operations or production paths supplied to either product.

Mount startup necessarily reads superblock and root metadata. Therefore
"mount-cold" means a fresh mounted namespace, after mounting but before
any preparatory lookup, walk or scan of its workload subtree. It is not a
claim of a completely cold VM, dentry set or disk. The subprocess's cwd
resolution is part of the timing. No stat, find, manifest verification or
file residency inspection of the workload is performed on a timed mount
before the cold invocation.

## Calibration and predeclared acceptance

1. Separately calibrate an untimed mount of each image. A dedicated
   256 KiB data witness is outside `scan/`. Using [Linux mincore(2)](https://man7.org/linux/man-pages/man2/mincore.2.html)
   on a non-faulting read-only mapping as witness owner, require zero resident bytes initially, all 262144 bytes resident
   after a real read, and zero again on a fresh attachment after full
   unmount/detach. Verify the witness content and nonzero loop sectors read.
   Check allocated bytes and fixed times of the generated candidates on
   this **untimed** mount, producing the independent normalized oracle.
   Fully tear down these calibration mounts before starting trials.
2. For every timed invocation retain quiescent before/after snapshots of
   the private loop device's
   [kernel block-I/O statistics](https://docs.kernel.org/admin-guide/iostats.html).
   Require nonzero cold read-sector delta and warm delta no more than
   25% of cold. Require no write/discard increments and no counter
   reset. This is evidence of a substantially different cache condition
   on the mounted fixture; it is not direct measurement of each dentry's
   residency or underlying physical-device cache.
3. Every result must match the exact independently prepared fixture,
   including candidate count, path, allocated blocks, timestamps and
   sensitivity flags; hashes must match across all same-workload runs.
   The filesystem image must survive unchanged (SHA-256 before/after).
4. Any unavailable privilege, unsupported direct I/O/loop operation,
   failed calibration, invalid counter condition, non-equivalent output,
   changed image or incomplete run invalidates the study. Retain raw
   observations and explicit failure status; do not replace bad trials,
   loosen thresholds after observation, call unsupported conditions
   passing or extrapolate selected successful rows. If failure occurs
   during mounting/teardown, stop. Leave the isolated VM to dispose of any
   ambiguous attachment rather than force cleanup.

The witness tests payload file-page residency on **calibration mounts**,
while the workload predominantly traverses directories and reads
metadata. The benchmark's I/O deltas do not prove that every block of
every file was cold. Executable pages, Node startup, host filesystem
metadata and providers' block caches are not controlled. OS-cache
results are restricted to this mounted ext4 fixture.

## Frozen workload and metrics

Two shapes from the preceding study: medium-flat (64 candidates) and
monorepo (256 candidates, 8 payloads each), each in full stats and
discovery modes. Both products read exactly the same immutable ext4
image per shape. The independent fixture oracle uses allocated bytes
on that image, not on its host preparation filesystem. Keep the
same `--json-stream -t node_modules` CLI options. No deletion options.
Each stratum has 20 paired trials, 10 per tool order; shuffled using
seed 2026123103, with all four strata interleaved in twenty rounds.
That's 320 timed subprocess executions and 160 separate mounts,
plus four untimed calibration mounts.

Primary question: on medium-flat/full/mount-cold, is the median paired
completion-time difference (npkill minus Slay) positive? Report all
strata, both cache conditions, first result and completion time, peak RSS
(GNU time, not summed process-tree memory), loop sectors read, median,
IQR and p95. Reuse the predeclared order-stratified 5,000-resample paired
bootstrap for differences and ratios. No multiple-comparison claims from
exploratory strata; one host's variation is not population uncertainty.
Report every trial or reason for invalid/incomplete study.

Build the exact code from `57a1b92db217defad6b85bb2efaf85bf829ea79a`;
only this protocol, workflow, script and script tests may differ. The exact Linux installed-product receipt has SHA-256
`6475acf198f5ae79a268759c4311d2d417c2207427b4782d6d5d364368bb061c`;
its measured checkout `020f7e9841fa5544445ec4d4e9178fd8d42d4afd`
has an empty code diff against the pinned core and exact tree `535c3808f16e35d46cf2ee4ff3c230ac07901c59`. Its original ZIP artifact `18327903561` from the integrated distribution run has SHA-256 `b22be36064049e8355e0ed9f4161422c8a2e5c5c8d18acb62cb9819ca6b78eef`. The independently verified warm-study archive is artifact `18328532289`. Match
the optimized installed-product executable SHA-256
`37e20bcfdf29e445115b1a291ce1633fadce04ea4b7c586755a61344c6761bc1`.
Pin Blood archive v0.0.26 with the existing verified checksum, node
v24.22.3 and npkill
`ca908483869c51ccf81dcde05a717c165b053785`; verify byte hashes of Node,
reference CLI and package lock against the integrated benchmark run.
No mismatch may quietly substitute a rebuilt, different binary.
Record exact checkout and tree, compiler, package/runtime versions,
hardware, affinity, image hashes, all trial schedules and sector
snapshots in artifacts, not distributable binaries.

## Reproduction boundary

Only a push on the first-party `edith/slay-cold-cache-57a1b92`
research branch starts the additional hosted job. The workflow does
not run on main, PRs, other branches, downstream forks, or release
publication. Local Python tests exercise option gating, counter checks
and fail-closed detach decisions without root privileges. Do not invoke
the privileged path locally. Approval of these mechanics and a successful
hosted run are required before any numbers are accepted. If hosted
virtualization or permissions refuse the fixture attachment or direct-I/O,
maintain the cold-cache blocker; consider an isolated full guest and the
same witness protocol instead. This is not a release approval and cannot
prove device-cold storage performance.

The earlier method's capability-only failure (unavailable `fincore`) and
pre-measurement correction to owner-only `mincore` remain recorded in its
[original protocol](https://github.com/ThunderKhan/slay/blob/d51cf2d0ab783782326bda3542deb1783f8d197f/docs/evidence/T014_COLD_CACHE.md).
This replication starts directly with the previously verified mincore implementation.
Do not claim physical SSD/controller/provider-cache coldness: even the dedicated
GitHub-hosted VM cannot attest those physical cache states. T014 remains blocked
on exact T013 release safety, all native acceptance and independent review; this
experiment only supplies scoped mount-cold validation if every predeclared gate passes.
