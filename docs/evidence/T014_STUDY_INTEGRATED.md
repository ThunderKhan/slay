# Third run: exact integrated candidate, 31 December 2026

This is an addendum to the [preregistered study](T014_STUDY.md) and
[original two-run report](T014_STUDY_RESULTS.md). Those results remain
unchanged. This run measures the **later integrated CLI build**, not the
earlier binary and not a released artifact.

## Result

All 480 command invocations and 52,480 candidate observations matched
their expected results. The predefined 64-project full-stat warm-repeat
comparison found median wall times of **4.51 ms for Slay versus 227.43 ms
for npkill** across 20 matched pairs. The paired median difference was
222.82 ms (95% order-stratified within-run bootstrap interval:
221.69–230.07 ms). The median of paired ratios was 51.57 (50.50–52.89).

Median time to first valid JSON result was 1.53 versus 186.30 ms.
Median peak resident memory was 3,202 versus 187,732 KiB (GNU time;
not summed process-tree memory). Median wall-time IQR was 4.25–4.61
versus 225.88–235.21 ms; p95 was 4.85 versus 244.16 ms. Reference
and Slay outputs matched expected results before timing comparisons.

## Compare with the earlier build

| 64-project full-stat, warm-repeat | Earlier Intel 6973P-C | Earlier Intel 6975P-C | This AMD EPYC 9V45 |
|---|---:|---:|---:|
| Slay completion median, ms | 2.81 | 2.75 | 4.51 |
| npkill completion median, ms | 237.02 | 227.12 | 227.43 |
| Slay peak RSS median, KiB | 3,220 | 3,234 | 3,202 |
| npkill peak RSS median, KiB | 188,126 | 188,038 | 187,732 |

For the deeper 256-project warm full-stat workload, Slay's median
increased from 14.59 and 13.39 ms in the previous runs to 26.73 ms in
this run; npkill's corresponding new median is 318.96 ms (previously
329.10 and 306.22 ms). Both CPU/runner and Slay executable changed, so
this comparison cannot isolate a code-level performance change.
The run used the same reference pin, reference CLI and lockfile hashes,
Node binary hash, workload shapes, options, seeded balanced schedule
and bootstrap protocol. The combined changes included install and
shell ergonomics and Unicode terminal search parity; discovery, stat
and JSON serialization source files were unchanged relative to the
earlier runtime. Use this run's results when describing the integrated
candidate, not the earlier, faster medians.

Across all three runs there are 1,440 measured invocations and 157,440
matched candidate observations. These are repeated synthetic input
observations, not 157,440 independent user projects. Do not pool host
results as though they were identically distributed trials.

## All conditions on this runner

Medians in milliseconds and KiB; every row represents 20 matched pairs.
Reported intervals describe variability within this run.

| Fixture / mode / state | Slay ms | npkill ms | Paired difference ms [95% interval] | Peak RSS KiB (Slay / npkill) |
|---|---:|---:|---:|---:|
| small-flat/discovery/first-touch | 2.29 | 206.52 | 204.31 [200.54, 205.71] | 3196 / 182070 |
| small-flat/discovery/warm-repeat | 1.96 | 208.63 | 206.66 [203.79, 209.22] | 3176 / 182328 |
| small-flat/full/first-touch | 2.46 | 207.07 | 204.79 [200.82, 212.46] | 3202 / 184064 |
| small-flat/full/warm-repeat | 2.06 | 209.16 | 207.19 [203.02, 212.53] | 3206 / 183846 |
| medium-flat/discovery/first-touch | 3.69 | 207.05 | 203.39 [201.04, 207.66] | 3174 / 185024 |
| medium-flat/discovery/warm-repeat | 3.19 | 209.84 | 206.33 [203.70, 210.97] | 3200 / 184438 |
| medium-flat/full/first-touch | 5.07 | 230.29 | 225.07 [221.06, 229.28] | 3204 / 187598 |
| medium-flat/full/warm-repeat | 4.51 | 227.43 | 222.82 [221.69, 230.07] | 3202 / 187732 |
| monorepo/discovery/first-touch | 14.89 | 225.25 | 210.31 [206.91, 220.69] | 3196 / 198112 |
| monorepo/discovery/warm-repeat | 13.33 | 225.07 | 211.34 [205.35, 217.34] | 3178 / 196016 |
| monorepo/full/first-touch | 28.11 | 316.84 | 288.32 [282.73, 292.30] | 3202 / 204988 |
| monorepo/full/warm-repeat | 26.73 | 318.96 | 291.51 [282.54, 293.62] | 3164 / 204400 |

## Exact evidence

- [Distribution rehearsal 52909147259](https://github.com/ThunderKhan/slay/actions/runs/52909147259),
  [original study artifact 18307625249](https://github.com/ThunderKhan/slay/actions/runs/52909147259/artifacts/18307625249),
  and [original Linux installed-product receipt artifact 18307197076](https://github.com/ThunderKhan/slay/actions/runs/52909147259/artifacts/18307197076).
- [Archived complete study ZIP](T014_STUDY_INTEGRATED_RAW.zip)
  SHA-256: `54896363f600fe3d686d81664f426dbe026244f9ee77fe09113c32a3635070e6`.
  Includes environment, all per-trial JSONL rows, full summary, report, and
  MATCHED verdict; it is not an executable.
- [Archived Linux installed-product receipt](T014_STUDY_INTEGRATED_RECEIPT.json)
  SHA-256: `0a15877eb2670a3ef514b676fc4ee6b1437f51bba671e3cd7f0bbfd15d617f12`. Independently validated
  against the recorded study digest, source checkout, tree and binary hash.
- Integrated branch PR head `f31fe510510005433c55981ce224745cbd90d8db`;
  tested merge checkout `24341ad9f00db7f7a537a3a0560481b0bf6f60c2`;
  tree `cff6abf560781bddbc16ea4a0487b07bae1639fd`.
  Optimized binary SHA-256
  `c7e0aad2d0e3eb8bcc798943fc799875c596a86ea7df3dd8623087dfe100f345`.
- npkill `ca908483869c51ccf81dcde05a717c165b053785`, Node v24.22.3,
  Blood 0.0.26 (#9278c48e), Clang 18.1.3 available on PATH, AMD EPYC
  9V45 processor with CPU affinity 0–3, Linux 7.0.0-1020-azure;
  filesystem reported ext2/ext3 by GNU stat. Exact versions, pinned
  hashes and schedule are in the archive's environment JSON.
- Independent inspection reproduced all 12 strata's summary statistics
  and all 24 paired percentile bootstrap intervals using the raw
  480 JSONL rows. The receipt bytes and reference build identities were
  checked separately. No real customer files were scanned.

## Applicability

This is startup-inclusive, standalone Linux CLI scanning of generated
workloads. First-touch is not cold operating-system or storage cache.
A run on a shared hosted worker cannot prove dedicated-machine cache
behavior, universal latency, energy use, full-process-tree memory, deletion
speed or native Windows/macOS removal readiness. T013/T014 safety and
release gates remain separate. Rerun after another executable change.
