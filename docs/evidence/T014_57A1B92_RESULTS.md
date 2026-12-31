# Final exact practical native candidate 57a1b92 · scientific scan comparison and acceptance

**Scope: accepted under owner-approved revised practical native scope, not publication or complete upstream compatibility.** This independent review binds exact native installed products, the corrected Windows partial-outcome fixture, and read-only matched benchmark evidence to the final integrated runtime. No benchmark measures deletion performance; no personal files or workspace cleanups were used. No claim of physical storage/device-cold I/O, universal speed or recovery on practical hosts.

## 1. Warm / first-touch preregistered study

[Distribution run 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446) completed all 480 predeclared invocations (52,480 checked candidate observations), with **no failed or mismatching trial**. Primary condition: **Slay 4.48 ms vs npkill 231.49 ms**, 64-project full-stat warm repeat, median of 20 matched pairs. Median paired completion difference 227.10 [222.87, 231.06] ms and median paired ratio 51.98 [49.87, 54.01] (95% within-run paired bootstrap intervals). First valid row 1.62 vs 185.56 ms; median peak RSS 3,216 vs 187,976 KiB. Completion IQR 4.34–4.68 vs 226.60–236.53 ms; p95 4.97 vs 272.15 ms.

The [preregistered method](https://github.com/ThunderKhan/slay/blob/57a1b92db217defad6b85bb2efaf85bf829ea79a/docs/evidence/T014_STUDY.md) uses randomized order-balanced matched pairs (seed `20261231`, 20 pairs per size/mode/state, 5,000 order-stratified bootstrap resamples). Generated small-flat (8), medium-flat (64) and monorepo (256) candidate projects; full allocated sizes/timestamps or discovery only. Both tools scan identical independently derived fixture paths and expected allocations and times. Startup-inclusive first-touch is the first scan of a freshly generated tree, **not** cleared OS/storage caches; warm-repeat is a fresh process on that same tree. Same measurement wrapper and private homes, no deletion flags. Peak RSS is GNU time, not simultaneous aggregate process-tree RAM.

Independent review verified original artifact SHA-256, exact source tree, exact installed binary, all 480 ordered observations and counts/hashes; independently reconstructed the normalized oracle for all six shape/mode groups; reproduced all 12 strata, all 24 paired bootstrap intervals and per-tool quartile/median/p95 stats directly from raw JSONL. The ordinary eight-pair-per-mode run (64 additional invocations) separately matched; its original ZIP is retained, not pooled.

All predeclared conditions (median unless labeled p95, paired intervals conditional to this run):

| Fixture / mode / state | Completion ms Slay / npkill | Paired difference ms [95%] | Paired ratio [95%] | First row ms Slay / npkill | Completion p95 ms Slay / npkill | Peak RSS KiB Slay / npkill |
|---|---:|---:|---:|---:|---:|---:|
| small-flat/discovery/first-touch | 2.32 / 205.95 | 203.69 [200.61, 207.98] | 88.24 [86.29, 91.94] | 1.80 / 172.22 | 2.50 / 214.00 | 3,204 / 182,556 |
| small-flat/discovery/warm-repeat | 1.95 / 205.80 | 203.93 [201.13, 208.03] | 106.14 [103.60, 108.34] | 1.46 / 171.89 | 2.10 / 213.60 | 3,190 / 182,152 |
| small-flat/full/first-touch | 2.55 / 212.45 | 209.86 [207.11, 215.11] | 84.50 [82.87, 87.34] | 1.86 / 184.16 | 2.75 / 229.02 | 3,196 / 184,078 |
| small-flat/full/warm-repeat | 2.12 / 209.26 | 207.09 [205.51, 212.17] | 100.43 [98.44, 103.85] | 1.46 / 177.70 | 2.47 / 225.96 | 3,160 / 183,856 |
| medium-flat/discovery/first-touch | 3.70 / 212.07 | 208.33 [203.28, 211.69] | 57.57 [56.65, 58.87] | 1.91 / 174.04 | 4.05 / 219.27 | 3,208 / 184,632 |
| medium-flat/discovery/warm-repeat | 3.31 / 209.36 | 206.19 [202.99, 210.10] | 64.13 [62.75, 65.24] | 1.58 / 175.56 | 3.67 / 218.84 | 3,208 / 184,204 |
| medium-flat/full/first-touch | 4.92 / 230.12 | 224.94 [223.21, 227.22] | 46.64 [44.89, 47.69] | 1.92 / 189.08 | 5.61 / 267.23 | 3,192 / 188,294 |
| medium-flat/full/warm-repeat | 4.48 / 231.49 | 227.10 [222.87, 231.06] | 51.98 [49.87, 54.01] | 1.62 / 185.56 | 4.97 / 272.15 | 3,216 / 187,976 |
| monorepo/discovery/first-touch | 14.21 / 225.05 | 210.75 [207.46, 215.18] | 15.90 [15.68, 16.13] | 1.92 / 175.77 | 15.93 / 257.25 | 3,200 / 197,146 |
| monorepo/discovery/warm-repeat | 13.52 / 227.12 | 214.42 [211.34, 215.31] | 17.18 [15.92, 17.58] | 1.78 / 180.36 | 14.92 / 234.94 | 3,204 / 197,244 |
| monorepo/full/first-touch | 27.43 / 315.74 | 287.72 [283.81, 290.24] | 11.40 [11.25, 11.91] | 1.96 / 206.79 | 28.50 / 340.19 | 3,204 / 204,832 |
| monorepo/full/warm-repeat | 25.36 / 314.78 | 289.45 [282.41, 294.16] | 12.43 [12.00, 12.61] | 1.85 / 204.75 | 27.44 / 329.14 | 3,212 / 203,984 |


All raw quartiles, schedules, measurements and oracle hashes are retained in the original ZIP.

## 2. Separate exact-build mounted-filesystem cache replication

[Dedicated run 52972816553](https://github.com/ThunderKhan/slay/actions/runs/52972816553), research commit `1f70bfa9fccb57f13890d0c74cd693a76ca6c189` (exact core pin `57a1b92db217defad6b85bb2efaf85bf829ea79a`, additive research-only tree `495772c36687489384feced8486bb5da6ba1a0a6`, independent compiler rebuilt the **identical** optimized executable `37e20bcfdf29e445115b1a291ce1633fadce04ea4b7c586755a61344c6761bc1`). This was one authorized standard GitHub-hosted Linux VM job, separate from warm runner, with preregistered seed `2026123103`, 20 balanced pairs per shape/mode. All 320 predeclared invocations and 51,200 checked candidate rows passed; verdict `CONTROLLED_MOUNT_COLD_OBSERVED`. Original byte-verified artifact and independent recomputation retained; neither warm timings nor earlier revision observations are pooled.

- Host: AMD EPYC 9V74 80-Core Processor; CPU affinity [0,1,2,3]; kernel 7.0.0-1020-azure; Node v24.22.3; blood 0.0.26 (#9278c48e, store vintage #33f2e756); Ubuntu clang version 18.1.3 (1ubuntu1). Pinned reference/Node/lock hashes match warm study exactly. Fixture mounts used ext4 `ro,noload,nodev,nosuid,noexec,noatime` and `readonly verified direct I/O`. No global cache reset, host drive mount or cleanup operation was performed.
- Both calibration images verified zero resident witness bytes initially, 262,144 bytes after actual read, and zero after full unmount/detach/reattach. Each witness required 512 loop read sectors. Medium image SHA-256 `02344a3916618b8f8d5b830e74e3bbd219ea0dadbc9d309ebbcbbd5f48ae016b`; monorepo `fbe4ad8bd5f1ca21a29690479eb2d476079fb77b3ccb77054ed49f37934a38d3`. Immutable image hashes matched before/after all trials.
- All cold loop read deltas 528–9,888 sectors; all warm deltas 0, no counter reset, write/discard increment or unexpected volume mutation. Independent verification matched exact seeded order/pairs/normalized row hashes and recalculated all eight strata, 16 paired confidence intervals, and per-tool descriptive statistics. **No failed observation was excluded.**
- 64-project full mount-cold completion medians 24.41 vs 277.58 ms, paired ratio 11.41 [11.13, 11.54]; 256-project full mount-cold 178.25 vs 393.85 ms, paired ratio 2.19 [2.10, 2.23]. However the 256-project mount-cold full completion **p95 is worse for Slay** (615.62 vs 405.32 ms), so a median advantage is not uniformly lower latency. This is a finite synthetic host/run result; no cause for that tail or universal speed advantage is established.

| Fixture / mode / state | Completion ms Slay / npkill | Paired difference ms [95%] | Paired ratio [95%] | First row ms Slay / npkill | Completion p95 ms Slay / npkill | Peak RSS KiB Slay / npkill | Loop read sectors median Slay / npkill |
|---|---:|---:|---:|---:|---:|---:|---:|
| medium-flat/discovery/mount-cold | 14.86 / 249.58 | 234.07 [232.10, 236.94] | 16.73 [16.20, 17.45] | 2.53 / 209.36 | 16.59 / 256.44 | 3,196 / 185,076 | 528 / 528 |
| medium-flat/discovery/warm-repeat | 4.61 / 245.50 | 241.35 [237.16, 243.72] | 54.08 [49.53, 58.93] | 1.96 / 210.62 | 5.07 / 252.03 | 3,182 / 184,364 | 0 / 0 |
| medium-flat/full/mount-cold | 24.41 / 277.58 | 253.20 [247.40, 255.01] | 11.41 [11.13, 11.54] | 2.69 / 230.82 | 76.26 / 319.48 | 3,214 / 188,422 | 1,040 / 1,040 |
| medium-flat/full/warm-repeat | 5.56 / 270.44 | 264.49 [262.40, 265.94] | 48.42 [42.66, 49.22] | 1.98 / 226.00 | 7.70 / 289.03 | 3,224 / 188,200 | 0 / 0 |
| monorepo/discovery/mount-cold | 126.06 / 286.18 | 158.17 [154.55, 164.14] | 2.27 [2.18, 2.30] | 3.18 / 210.46 | 143.27 / 308.68 | 3,208 / 194,236 | 7,840 / 7,840 |
| monorepo/discovery/warm-repeat | 16.76 / 265.49 | 248.88 [246.20, 251.33] | 16.08 [14.05, 16.93] | 1.94 / 212.35 | 19.41 / 272.88 | 3,210 / 196,916 | 0 / 0 |
| monorepo/full/mount-cold | 178.25 / 393.85 | 214.14 [208.54, 218.47] | 2.19 [2.10, 2.23] | 3.76 / 268.29 | 615.62 / 405.32 | 3,218 / 203,312 | 9,888 / 9,888 |
| monorepo/full/warm-repeat | 30.48 / 372.61 | 341.99 [338.33, 343.08] | 12.17 [11.25, 12.47] | 2.02 / 247.90 | 33.90 / 387.75 | 3,184 / 204,550 | 0 / 0 |


These cold data substantiate three things specifically: a fresh mounted fixture namespace with repeatable observed cache state, identical normalized matched read-only results, and measured paired completion/first-output/RSS distributions. They do not establish device/controller/provider cache coldness, complete filesystem metadata coldness, physical I/O throughput, cold executable/Node startup state, arbitrary project performance or guaranteed deletion throughput. Mount startup itself reads filesystem root metadata, and each process includes runtime startup. Read-sector counters measure the observed private loop device, not all underlying hardware. See the [exact predeclared protocol](T014_COLD_CACHE_57A1B92.md).

## 3. Exact native distribution and revised acceptance

[SLAY CI 52972112526](https://github.com/ThunderKhan/slay/actions/runs/52972112526), [distribution 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446) and [shell completions 52972112449](https://github.com/ThunderKhan/slay/actions/runs/52972112449): all nine jobs passed. Actual PR checkout `3806676ff67c6e71bf0eb040d9a041c0c38585ca` has the exact same tree `d4c15c7282be281b0a3a56aeea636bd6653fadd9` as head `57a1b92db217defad6b85bb2efaf85bf829ea79a` (independent exact Git tree and empty-diff comparison). All three original receipt ZIPs independently verified to metadata SHA-256 and embedded JSON. Tests exercise native checksums, architecture, real install/uninstall/console, seven archive rejection conditions (wrong platform/version/CPU/header/member/duplicate/path escape), partial first-member and interrupted-uninstall retry, other-version and missing-record synthetic refusal, typed consumer and native platform policy-specific success with unrelated data preserved.

| Platform | Tested policy/outcome | Executable SHA-256 | Native package/archive SHA-256 |
|---|---|---|---|
| linux | required / guarded-removal-fixtures-passed | `37e20bcfdf29e445115b1a291ce1633fadce04ea4b7c586755a61344c6761bc1` | `129b600fb101eab85f6801fdd622e4fbc4b52e11712e6e5e0a554ec7513196e4` |
| macos | practical / practical-removal-fixtures-passed | `21302fa5e90227a25abdbfbf11547060f1fc4c62d3818bdfb6d1f913da04d8f8` | `b89474810b215f4e0bbfb0cde193cfd7c7d2877a3012768c0a18f11463b398e1` |
| windows | practical / practical-removal-fixtures-passed | `5494959a1a1dcaeaad6bf15ee4cde9e7b9d80ec115ca343a1edc7e0b9834ab6f` | `c127b19bc7ded5e47da0788fbb1f4f608b6cc3a5352b9d4613083520c222ce10` |

Linux generated FIFO obstruction refused before staging; stronger Linux guard/recovery tests are distinct. Windows and macOS installed practical successful removal and actual native obstruction/refusal; recovery is neither promised nor inferred. Windows controlled final-root error injection after actual child cleanup has an exact passing native CI record and is not kernel interruption. Darwin separately demonstrated actual partial failure after native rmdir permission denial. No releases/tags/registry publication or successful upgrade between published versions is claimed.


## Revised ADR 002 acceptance ledger

Scope: owner-approved trusted, idle local workspace permanent cleanup, Linux
staged guard unchanged; macOS arm64 and Windows x86-64 practical observable
safety rather than atomic expected-source staging/recovery. The tests below
use generated disposable roots only. A native fixture pass does not establish
a general defense against concurrent same-privilege mutation, shared or
active projects, guaranteed recovery, all filesystem types or complete
npkill compatibility. The release matrix exercises the same declared policy
on the normal PR as on strict acceptance (Linux `required`, macOS and Windows
`practical`); no refused fallback was used.

Source: exact final integration HEAD 57a1b92db217defad6b85bb2efaf85bf829ea79a,
checkout 3806676ff67c6e71bf0eb040d9a041c0c38585ca, tree
d4c15c7282be281b0a3a56aeea636bd6653fadd9. The previous all-green 88890ad9
candidate differs only by the Windows test-only controlled seam and the
CI-only relocation of that fixture into the pinned-compiler step; no production
source changes. Original Linux staged remover and adapter bodies were
independently compared byte-for-byte after wrapper name normalization.

| ADR case | Actual applicable evidence and acceptance boundary |
|---|---|
| PR.A1 | Native authorization and real TUI/console confirmation/cancel, missing `-y` on machine modes, invalid inputs, dry-run packet boundaries, alias-root browse-only, actual terminal restoration: [Linux CI](https://github.com/ThunderKhan/slay/actions/runs/52972112526/job/164010375816), [Darwin CI](https://github.com/ThunderKhan/slay/actions/runs/52972112526/job/164010375898), [Windows CI](https://github.com/ThunderKhan/slay/actions/runs/52972112526/job/164010375737), native installed receipts. |
| PR.A2 | Actual ordinary directory removal on each native host, successful text batch and JSON/NDJSON, explicit file/link/directory consumer, installed CLI selected confirmation, generated outside/non-target surviving. No mutation test against personal paths. |
| PR.A3 | Native dry-run positive and refusal cases, machine preview and human/TUI preview, typed Observable simulation never dispatching native remove, exact before/after fixture bytes and IDs; retained Linux `--dry-run=false` nonmutation rule. |
| PR.G1 | Root, unsafe dot/ambiguous paths, protected synthetic HOME/USERPROFILE or ancestor, unknown protection environment, reserved recovery roots and descendants, explicit exclusions; raw mutation root proof before canonicalization, ancestor alias negative in batch and TUI. |
| PR.G2 | Linux existing staged/injected swap fixture preserved; actual native Windows stale target, ancestor and root replacement after scan refused; Darwin captured stale target/swapped ancestor/detached parent refused. Tests cover observed identity changes before immediate recheck, not hostile race after check. |
| PR.G3 | Windows direct and nested hardlink, file/dir symlink, junction and dangling-link name-only removal; external alias identity and link count; genuine mounted volume root and SUBST alias refusal, exact UTF-16 census and tag policy. Darwin local filesystem SDK/flag and generated local probe, no-follow descendant/dangling symlinks, explicit links, hardlinks and outside aliases; UTF-8 raw cursor, device checks. Particular contingent creation gaps below; unsupported unknown structures not claimed as exhaustively exercised. |
| PR.G4 | Linux retained reserved staging/recovery namespace tests and FIFO refusal; macOS actual reserved recovery data, FIFO and immutable preflight refusal; Windows reserved descendant, locked/read-only preflight failures. Actual markers preserved. |
| PR.F1 | Darwin actual final rmdir permission denial after true child deletion, partial diagnostic and remaining target, outside intact. Windows actual locked/read-only obstruction refusal before mutation; separate controlled final-root error injection in isolated copied test executable after real child cleanup (synthetic code 5, not actual kernel error/timed interruption), false JSON, exit 1, path-specific possible-partial warning, preserved root/parent/companion/outside identity, no stage or retry. Linux existing stronger staged/interruption tests remain required; refusal before staging alone is not a rollback proof. |
| PR.F2 | Public native machine/text mixed success and failure, correct 1 succeeded/1 failed, both JSON v1 modes, exit failure, explicit authorization, nonmutating preview, excluded/unselected/outside preserved on each host. |
| PR.API | Real typed consumer and installed adapter, valid native file/link/dir/no-op, raw lexical invalid cases, explicit options and cold subscription, read-only/worker injection cannot authorize live removal, non-follow aliases and protected objects, errors visible. Pinned read/scan/profile fixtures separately pass. |
| PR.R | Exact optimized binaries from [Distribution run](https://github.com/ThunderKhan/slay/actions/runs/52972112446), three checksummed native archives and installed products, matching typed adapter local install/uninstall, wrong archive/platform/CPU/header/member refusal, protected unrelated/synthetic sibling/partial-install records, partial-uninstall retry. Installed native console actual confirmation/restoration. No previous published version upgrade is claimed from these fixture records. |

### Conditional native creation limitations and bounded compatibility

- Windows actual hosted fixed local NTFS fixture had no short 8.3 alias for its
  generated name. The specific native short-name/protected-HOME-alias case was
  **not exercised**; no setting or short name was changed to force creation.
  This contingent fixture is N/A on the observed generated volume, not a native
  8.3 pass or acceptance of alias input. Raw exact enumerated names are the
  supported mutation spelling; alias-specific guard intent is also supported by
  source and pure native-ID/census tests and actual SUBST/other alias refusals.
  No claim about arbitrary 8.3-enabled volumes or actual short-name behavior
  beyond tested paths.
- macOS actual test volume refused creation of malformed UTF-8 bytes (EILSEQ).
  The raw-invalid-name mutation fixture is **not exercised**, N/A on this
  observed APFS fixture; [Apple's APFS guide](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/APFS_Guide/FAQ/FAQ.html)
  documents valid UTF-8 file creation. Source explicitly decodes the raw cursor
  and refuses malformed names, not silently skipping them. No native test of
  malformed existing entries on a different local filesystem, or universal
  other-filesystem claim. The applicable ordinary name-only/device/identity
  native cases were exercised. Neither conditional case is silently called a
  pass, and a wider filesystem/8.3 support claim needs separate evidence.
- The scoped product deliberately does not guarantee full ECMAScript regex
  grammar or all extension hooks: [terminal filter contract](../../tests/terminal/search.md)
  documents bounded/linear matcher, refused active multiline anchors,
  lookarounds/backreferences, ambiguous grammar and expansion limits; [adapter service
  scope](T013-ADAPTER-SERVICES.md) documents no live injected remover, no foreign
  discovery worker pool, standalone status refusal and explicit ordering
  differences. Preserve these clear limitations rather than call the product a
  drop-in complete npkill parity implementation. Pinned-reference equality only
  describes the observed supported fixtures and deliberately tested refusals.
- Actual guard and performance verification is for the exact scoped release
  candidate, not a publication approval. Explicitly distinguish the original
  stronger Windows/macOS no-go research from the owner-approved practical
  contract. T014 benchmark coldness means an isolated mounted fixture OS cache
  condition; physical storage/device/controller caches are not proven.

### Historical red runs retained without reclassification

- e7306b00 [CI 52970173806](https://github.com/ThunderKhan/slay/actions/runs/52970173806)
  and [distribution 52970173862](https://github.com/ThunderKhan/slay/actions/runs/52970173862):
  Linux unresolved Windows FFI symbols stopped build/link; Mac alias PTY
  fixture consumed already-visible warning before a complete new frame;
  Windows read-reference test expected the previous lexical error also for
  the new Windows-specific error. Actual Mac/Windows ordinary practical
  distribution jobs passed on that earlier revision, not all-native acceptance.
- fa5f2281 [CI 52970690916](https://github.com/ThunderKhan/slay/actions/runs/52970690916):
  Linux product link fixed and actual Mac/Windows practical tests passed, but
  generated Linux test driver lacked effects for shared routing. The final
  test-only correction directly calls the unchanged Linux staged function in
  10 generated probe sites with every original assertion intact. Earlier
  [distribution 52970690963](https://github.com/ThunderKhan/slay/actions/runs/52970690963)
  passed but is not the final exact accepted evidence.
- 88890ad9 [CI 52971211352](https://github.com/ThunderKhan/slay/actions/runs/52971211352)
  and [distribution 52971211178](https://github.com/ThunderKhan/slay/actions/runs/52971211178):
  all earlier matrix checks green, but the explicit ADR PR.F1 Windows controlled
  post-start partial seam was not yet tested. a1cb0e95 is test-only follow-up.
  No intermediate warm numbers are pooled/cherry-picked into the final study.
- a1cb0e95 [CI 52971729217](https://github.com/ThunderKhan/slay/actions/runs/52971729217): the Windows partial seam was first added, but its standalone PowerShell step could not find the `blood` executable (WinError 2) before any injected mutation. 57a1b92 moves the exact same fixture into the existing pinned-toolchain Bash step, preserving the test and all runtime code.


## 4. Reproduction, raw archive, and provenance

- Warm exact executable `37e20bcfdf29e445115b1a291ce1633fadce04ea4b7c586755a61344c6761bc1` (1639072 bytes), Linux installed receipt internal JSON SHA-256 `5608413f2c70aaf5a2fa89fa0e5b09a15cec8a3f41f6108cb8e9336d17181d47`. Independently verified source and install receipts.
- Warm runner: AMD EPYC 9V45 96-Core Processor; CPU affinity [0,1,2,3]; Linux 7.0.0-1020-azure; filesystem ext2/ext3 per GNU stat; runner image ubuntu24/20261129.29.1; Python 3.12.16; blood 0.0.26 (#9278c48e, store vintage #33f2e756); Ubuntu clang version 18.1.3 (1ubuntu1); time (GNU Time) UNKNOWN.
- Frozen npkill `ca908483869c51ccf81dcde05a717c165b053785`, CLI SHA-256 `32686347e751061eed80a720f7c2adb5353d8074e666a1e613514c75ccf8addc`, lock SHA-256 `8b6876325e379ab06d61247f2661ccb8161a5b0cd9271f44cd575dfb5b07dd7b`; Node v24.22.3 SHA-256 `a7ec1b37e6ff9d187e4198c5b6df9a4eb1c74dd31804fb3bac55cc4ceca1ac01`.
- Warm harness [study.py and benchmark.py](https://github.com/ThunderKhan/slay/tree/57a1b92db217defad6b85bb2efaf85bf829ea79a/tests/distribution), [prior warm protocol](https://github.com/ThunderKhan/slay/blob/57a1b92db217defad6b85bb2efaf85bf829ea79a/docs/evidence/T014_STUDY.md). Dedicated mount-cold [separate preregistration](T014_COLD_CACHE_57A1B92.md) pinned at `1f70bfa9fccb57f13890d0c74cd693a76ca6c189`, tree `495772c36687489384feced8486bb5da6ba1a0a6`.
- [Original warm raw ZIP](T014_57A1B92_WARM_RAW.zip), [artifact 18333021706](https://github.com/ThunderKhan/slay/actions/runs/52972112446/artifacts/18333021706), SHA-256 `8e33781ddc8d49d645f44d51d4f7df174baee2537678e13e813ebc6196280e42`.
- [Original normal raw ZIP](T014_57A1B92_NORMAL_RAW.zip), [artifact 18331834310](https://github.com/ThunderKhan/slay/actions/runs/52972112446/artifacts/18331834310), SHA-256 `4b569e4ed0296508038e59a2bc0f66fa0fabe52da17905f00a790838df860c04`.
- [Original linux receipt ZIP](T014_57A1B92_LINUX_RECEIPT.zip), [artifact 18333067490](https://github.com/ThunderKhan/slay/actions/runs/52972112446/artifacts/18333067490), SHA-256 `e2ceea0c3cd06fa9b96ae002d444c5987eac6d839a4e5e986ceff17fdd2b2ffa`, embedded receipt JSON SHA-256 `5608413f2c70aaf5a2fa89fa0e5b09a15cec8a3f41f6108cb8e9336d17181d47`.
- [Original macos receipt ZIP](T014_57A1B92_MACOS_RECEIPT.zip), [artifact 18331493915](https://github.com/ThunderKhan/slay/actions/runs/52972112446/artifacts/18331493915), SHA-256 `7979d7451e2738546085540abb9f5a853e5d2e99c1e29dd9aae085da00bf1a97`, embedded receipt JSON SHA-256 `b1478643d9a7d214f73d3615deca770997adb814305906501c9beb210b45dbba`.
- [Original windows receipt ZIP](T014_57A1B92_WINDOWS_RECEIPT.zip), [artifact 18332092942](https://github.com/ThunderKhan/slay/actions/runs/52972112446/artifacts/18332092942), SHA-256 `75bdc681a429b6c6b4721eeb57dbd1058291308ab03349c23087615dadb4c85f`, embedded receipt JSON SHA-256 `7001de32138fa744d441aa2e678f86ffa017422f6d75708d5227bd212985be21`.
- [Original mounted-cache raw ZIP](T014_57A1B92_COLD_RAW.zip), [artifact 18331529657](https://github.com/ThunderKhan/slay/actions/runs/52972816553/artifacts/18331529657), SHA-256 `edde10117f1dde2f8350c031a78f6f045c4f25047cba513bcec8dc97d3784917`.

Preserve previous distinct results: [335d463 warm and mounted-fixture report](https://github.com/ThunderKhan/slay/blob/259ac62861f2a2004af17d464658c7147f7509c4/docs/evidence/T014_335D463_RESULTS.md), [720ff8f warm](https://github.com/ThunderKhan/slay/blob/33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md), [720ff8f mount-cold](https://github.com/ThunderKhan/slay/blob/46a704c99c3e9342a2198fff7c20d3850612a0ed/docs/evidence/T014_COLD_CACHE_CURRENT_RESULTS.md), [f31fe51 mount-cold](https://github.com/ThunderKhan/slay/blob/6123771e3677e78d5fe4b64f6df23565b45125c3/docs/evidence/T014_COLD_CACHE_RESULTS.md). Separate hosts, snapshots and executable hashes; no pooling or causal interpretation.

**Interpretation:** these matched, repeated, correctness-gated process timings compare the pinned native SLAY CLI with a frozen npkill/Node CLI. Node startup and library implementation differences contribute. Intervals describe order-stratified within-run paired variability, not a population of machines, future versions, real projects or deletion performance. No physical-device-cold claim. The scoped verified product still has documented regex/adapter/path/host boundaries. Actual publication remains a separate owner decision.
