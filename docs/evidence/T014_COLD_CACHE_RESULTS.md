# Controlled filesystem mount-cold study: exact integrated candidate

**Observed result, 31 December 2026:** the preregistered mount-cold
protocol passed on one dedicated GitHub-hosted Ubuntu Linux VM.
The exact same optimized executable, Node runtime and pinned npkill
bytes used in the integrated-candidate [comparison](https://github.com/ThunderKhan/slay/blob/1ac3ad12e51cd686d436b60c7e9c1498ebb7f07d/docs/evidence/T014_STUDY_INTEGRATED.md)
were verified here. No system-wide cache eviction, live customer data or
physical-device cache controls were involved.

**Primary comparison:** 64 generated projects, full stats, fresh
ext4 attachment, median of 20 paired runs: **Slay 31.10 ms; npkill
353.58 ms**. Median paired difference 322.39 ms (95% within-run
bootstrap interval 319.45–324.10); median paired ratio 11.42
(10.64–11.84). Median first result 2.99 vs 300.95 ms; median GNU
time peak RSS 3,046 vs 188,078 KiB. Slay's completion IQR
29.96–33.87 ms (p95 43.27); npkill's 350.09–357.75 ms
(p95 376.63). Both returned the same expected results.

## Observed calibration and exact acceptance

- All 320 measured CLI runs and 51,200 candidate observations matched.
- All 160 cold invocations caused actual reads of the private loop device,
  528 to 9,888 logical 512-byte sectors per invocation. All 160 warm
  repeats caused **zero loop read sectors**. Both tools' median read-sector
  counts match exactly for every same-fixture/mode/coldness condition.
- Both image calibrations had 0 resident data bytes, then 262,144 after
  reading the owned witness, then 0 on a fresh attachment after full
  unmount/detach. The witness caused 512 sectors read for each image.
- All counter snapshots met the quiescence, nonreset, no-write/no-discard
  criteria. Attached images had verified backing identity, read-only
  direct-I/O loop state, and read-only/noexec/nodev/nosuid/noatime mounts.
  Full detach/cleanup and unchanged final image digests were required;
  the exact hosted job completed successfully.
- We independently verified all per-trial row counts, schedules, matching
  digests, raw counter deltas, summary statistics and all 16 paired
  bootstrap intervals from the original artifact. No failing measured
  trials were dropped. The earlier capability-only abort is separately
  preserved below.

## All prespecified conditions

Medians on a single AMD EPYC 7763-hosted Linux VM with four CPUs in process
affinity. Each row represents 20 matched pairs. Peak RSS is not
simultaneous memory of an entire process tree.

| Fixture / mode / cache condition | Slay median ms | npkill median ms | Paired npkill minus Slay ms [95% interval] | Median read sectors (Slay / npkill) | Peak RSS KiB (Slay / npkill) |
|---|---:|---:|---:|---:|---:|
| medium-flat/discovery/mount-cold | 17.42 | 317.16 | 300.13 [297.77, 301.42] | 528 / 528 | 3040 / 184874 |
| medium-flat/discovery/warm-repeat | 4.61 | 312.20 | 306.94 [303.23, 310.76] | 0 / 0 | 3068 / 184938 |
| medium-flat/full/mount-cold | 31.10 | 353.58 | 322.39 [319.45, 324.10] | 1040 / 1040 | 3046 / 188078 |
| medium-flat/full/warm-repeat | 6.25 | 348.58 | 341.75 [338.28, 344.75] | 0 / 0 | 3084 / 187748 |
| monorepo/discovery/mount-cold | 165.11 | 365.42 | 201.10 [195.83, 204.58] | 7840 / 7840 | 3062 / 193832 |
| monorepo/discovery/warm-repeat | 18.11 | 341.19 | 321.01 [317.33, 324.30] | 0 / 0 | 3076 / 197060 |
| monorepo/full/mount-cold | 236.74 | 512.44 | 275.82 [271.65, 284.00] | 9888 / 9888 | 3034 / 202544 |
| monorepo/full/warm-repeat | 33.99 | 487.81 | 450.85 [447.61, 455.72] | 0 / 0 | 3034 / 203814 |

The larger 256-project same-workload full-stat mount-cold results are
236.74 versus 512.44 ms, a paired median ratio of just 2.16 (95%
interval 2.14–2.22), not the 64-project ratio of 11.42. That scaling
difference is important: the cold-namespace advantage depends on the
workload and the provider's I/O latency. The warm-repeat measurements
also differ from the previous Linux runner. Do not compare independent
machines to isolate a code regression or claim a universal speedup.

## Provenance and files

- [Preregistered protocol and documented capability correction](https://github.com/ThunderKhan/slay/blob/d51cf2d0ab783782326bda3542deb1783f8d197f/docs/evidence/T014_COLD_CACHE.md).
  The original plan predates execution at [9ecc456](https://github.com/ThunderKhan/slay/blob/9ecc456f1ed7e405286648fee6726a2b4c98b670/docs/evidence/T014_COLD_CACHE.md).
- [Passing hosted run 52910635250](https://github.com/ThunderKhan/slay/actions/runs/52910635250),
  [original artifact 18307627844](https://github.com/ThunderKhan/slay/actions/runs/52910635250/artifacts/18307627844);
  [complete archived raw data](T014_COLD_CACHE_RAW.zip),
  SHA-256 `8a55c857746eff58a79ef8f7fe8195e2f3a4fbd4ae3d915628d4b309c8e53204`.
  Contains all trial rows/counters, environment, both calibration records and
  fixture oracles, statistics and the verdict. No executable is archived.
- [Unavailable first attempt 52910407045](https://github.com/ThunderKhan/slay/actions/runs/52910407045)
  stopped before a privileged operation, calibration or timing because
  `fincore` was not preinstalled. Retained [original verdict archive](T014_COLD_CACHE_UNAVAILABLE.zip),
  SHA-256 `74f2b0af007286842ad7e2c9cc20d994a5f3963d083b7f2bace643f5d98ecd21`.
  Replaced only that unavailable residency utility with the equivalent
  owner-controlled read-only Linux mincore mapping; all thresholds, inputs,
  sample counts and hypotheses were unchanged and no measured result was
  known before the correction.
- Tested checkout `d51cf2d0ab783782326bda3542deb1783f8d197f`,
  tree `98e1ab4ad21e13d19a8e079085380d3acfa8cbe9`;
  exact core base `f31fe510510005433c55981ce224745cbd90d8db`.
  Binary SHA-256 `c7e0aad2d0e3eb8bcc798943fc799875c596a86ea7df3dd8623087dfe100f345`,
  npkill `ca908483869c51ccf81dcde05a717c165b053785`,
  Node v24.22.3 (exact executable hash matched), Blood 0.0.26
  (#9278c48e), available Clang 18.1.3, Linux 7.0.0-1020-azure,
  AMD EPYC 7763 CPU affinity [0,1,2,3]. Exact reference and image
  hashes and all schedule rows are in the ZIP.

## Conclusion and limits

This supplies reproducible evidence of a cold **freshly mounted ext4
workload namespace**, with read-only immutable data, independent witness
calibration, block-I/O counter contrast and a verified exact executable.
The two image mount-cold workloads are stronger evidence than first-touch
alone. The mount itself necessarily reads superblock/root metadata;
underlying provider/device caches, executable/runtime startup pages and
other host caches are not reset. The scan mostly uses metadata, so this
cannot imply that every file payload was cold. This does not establish
physical disk cold-cache timing, performance on other machines, energy
consumption or safety of production deletion. Keeping those limits
separate, the mounted-filesystem cache evidence meets its own predeclared
conditions. T013/T014 platform/release safety and any device-cold claim
remain independent gates.
