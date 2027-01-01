# Slay vs npkill: Linux CLI benchmark, 31 December 2026

**Result:** on this runner, Slay finished the predefined 64-project warm
full-stat scan in **2.81 ms** (median; IQR 2.72–2.96), versus **237.02 ms**
for npkill (IQR 232.97–246.47). Across 20 matching pairs, npkill took
**234.04 ms longer** (95% within-run bootstrap interval: 230.30–242.87).
The first valid result arrived at median 1.36 vs 199.50 ms; median GNU time
peak RSS was 3,220 vs 188,126 KiB. Both tools returned the same expected
paths, allocated sizes, timestamps and flags. One short-lived process includes
startup costs; this is not an in-process traversal or deletion benchmark.

All 480 recorded executions completed without failure: 3 fixtures × 2 modes
× 20 pairs × 2 tools × 2 states. The 52,480 candidate observations include
repeat observations of the same synthetic cases, not independent real projects.

## Replication on a second Linux runner

The same schedule and executable digest were tested in a separate hosted
job on an **Intel Xeon 6975P-C / Linux 7.0.0-1018-aws**, with four visible
CPUs. It also passed 480/480 trials and 52,480 checked rows. Across the two
runs, that is 960 CLI executions and 104,960 matched candidate observations.
The two hosts are reported separately, not pooled.

| Warm full-stat scan | Slay median | npkill median | Paired npkill minus Slay [95% interval] |
|---|---:|---:|---:|
| 64 projects, first runner | 2.81 ms | 237.02 ms | 234.04 ms [230.30, 242.87] |
| 64 projects, second runner | 2.75 ms | 227.12 ms | 224.22 ms [221.24, 227.29] |
| 256 projects, first runner | 14.59 ms | 329.10 ms | 314.38 ms [309.97, 318.81] |
| 256 projects, second runner | 13.39 ms | 306.22 ms | 292.40 ms [291.71, 294.12] |

On the second runner, median peak RSS in the primary comparison was
3,234 vs 188,038 KiB. The direction replicated; the absolute difference
did **not** stay constant between hosts. A narrow interval inside one run
does not describe the range of Linux machines.

[Replication workflow](https://github.com/ThunderKhan/slay/actions/runs/52908394192) ·
[archived replication report, schedule and raw per-trial data](T014_STUDY_REPLICATION_RAW.zip) ·
[original run artifact](https://github.com/ThunderKhan/slay/actions/runs/52908394192/artifacts/18306213899).

Replication PR head `912551c0bd08f97a85d031ff684afbee292fa54c`, checkout
`86ec1b44e55a22d5848b3cfc8f22336d9a942ff2`; archive SHA-256
`0728c8bfa70f45c21c56bfda75fd95594e6d76216ed125788f59f61669cca958`.
The runtime binary digest is identical to the first run, as are Node, Blood,
pinned npkill revision, generated workloads, seed and number of iterations.
All twelve descriptive condition rows on the second host are in its report.

## First run: conditions and provenance

- [Protocol frozen before sampling](https://github.com/ThunderKhan/slay/blob/828bc632c69df09c9fae8d766766494f970acf2e/docs/evidence/T014_STUDY.md),
  [GitHub Actions run](https://github.com/ThunderKhan/slay/actions/runs/52907995136),
  [original artifact](https://github.com/ThunderKhan/slay/actions/runs/52907995136/artifacts/18306945556)
  and [archived raw JSON/JSONL, including every trial](T014_STUDY_RAW.zip).
- Rehearsal PR head `828bc632c69df09c9fae8d766766494f970acf2e`,
  tested merge `d77965dd6e30dfbd378267b2ec9c9cc738c06340`,
  tree `6fa6240e7ff38c989ed9c500321c300ef031cb79`. Runtime is unchanged
  from integration base `8e350aba8bc1a9a54292bed0f0fc0f7336fa4dec`.
  The optimized executable was matched to the installed-product receipt:
  SHA-256 `21188e29afe23b8de9f64ff453f434151ba0b0be6b8647f1a95c6024514c9379`.
- Pinned [npkill reference](https://github.com/voidcosmos/npkill/tree/ca908483869c51ccf81dcde05a717c165b053785):
  Node v24.22.3; Blood 0.0.26; Intel Xeon 6973P-C with four CPUs in the
  process affinity set; Linux 7.0.0-1020-azure. The toolchain build, binary,
  source tree, filesystem, schedule and runtime version are in `environment.json`.
- Archive SHA-256: `11596a0562597141f8a458e7f59536d7acb89a428d4be10b939ba38c44e5e5db`.
  The raw schedule, sample counts, returned-row counts, tool equivalence and all
  per-tool medians/quartiles/p95s were independently recomputed from the JSONL
  before archiving. A simple byte digest can be checked with
  `sha256sum docs/evidence/T014_STUDY_RAW.zip`.

## First run: all prespecified conditions

Medians shown in milliseconds; RSS in KiB (not aggregate tree memory). Each
row's interval is descriptive except the prespecified medium/full/warm primary
comparison. **First-touch is not a cold filesystem or device.**

| Fixture / mode / state | Slay ms | npkill ms | Paired difference ms [95% interval] | Peak RSS KiB (Slay / npkill) |
|---|---:|---:|---:|---:|
| small-flat/discovery/first-touch | 1.97 | 208.01 | 206.01 [204.25, 210.81] | 3224 / 182326 |
| small-flat/discovery/warm-repeat | 1.62 | 207.84 | 206.33 [204.08, 208.65] | 3220 / 182298 |
| small-flat/full/first-touch | 2.07 | 212.81 | 210.75 [209.01, 215.40] | 3226 / 183820 |
| small-flat/full/warm-repeat | 1.67 | 211.99 | 210.35 [206.70, 215.55] | 3222 / 184324 |
| medium-flat/discovery/first-touch | 2.61 | 210.11 | 207.48 [205.87, 210.11] | 3224 / 184512 |
| medium-flat/discovery/warm-repeat | 2.27 | 209.39 | 206.99 [204.41, 212.41] | 3220 / 185074 |
| medium-flat/full/first-touch | 3.42 | 235.75 | 232.58 [229.54, 240.09] | 3224 / 188002 |
| medium-flat/full/warm-repeat | 2.81 | 237.02 | 234.04 [230.30, 242.87] | 3220 / 188126 |
| monorepo/discovery/first-touch | 9.84 | 229.51 | 219.80 [214.23, 222.93] | 3228 / 197462 |
| monorepo/discovery/warm-repeat | 8.78 | 227.83 | 219.10 [216.73, 221.65] | 3220 / 198608 |
| monorepo/full/first-touch | 15.94 | 333.47 | 316.11 [313.51, 321.26] | 3228 / 204686 |
| monorepo/full/warm-repeat | 14.59 | 329.10 | 314.38 [309.97, 318.81] | 3220 / 204848 |

## What the measurements mean

CLI startup contributes to the difference: on a warm scan of eight projects
without stats, Slay took 1.62 ms vs 207.84 ms. Increasing workload changed
the ratio; on 256 projects with full stats the warm medians were 14.59 and
329.10 ms. It would be misleading to turn any one ratio into a claim for
all scans. This runner uses generated data, not personal workspaces, and
shared-host scheduling can vary. Intervals do not describe cross-machine
variation. Cold-cache data on an isolated, suitable machine and the separate
platform safety gates still remain; no release or deletion capability is
implied. Rerun on the eventual release candidate instead of carrying these
numbers forward when its binary changes.
