# Exact-candidate paired CLI benchmark: 720ff8f

**Observed on 31 December 2026:** the latest integrated candidate
completed all 480 prespecified CLI invocations and 52,480 validated
candidate observations. For the primary 64-project full-stat
warm-repeat condition, Slay completed in **2.56 ms** and npkill in
**213.54 ms** (medians of 20 matched pairs). Paired median difference
210.94 ms, 95% within-run bootstrap interval 210.53–212.60 ms;
median paired ratio 83.49 (81.48–85.52). Median first valid result
1.31 versus 182.37 ms. Peak RSS medians 3,152 versus 188,014 KiB
(GNU time, not summed process-tree memory). Completion IQRs were
2.52–2.59 versus 212.39–216.15 ms; p95s 2.71 versus 217.65 ms.

Both tools matched the same generated path, allocated size, timestamp,
and risk oracle for each invocation. The reference CLI and lockfile
hashes, Node executable hash, reference pin, modes, fixtures, balanced
seeded schedule and sampling plan were independently rechecked against
the prior integrated run. All 24 paired bootstrap intervals and
per-tool descriptive statistics were independently reproduced from
the raw observations. The source and executable matched their installed
Linux acceptance receipt and the receipt digest recorded by the study.

## Distinguish the candidates and cache conditions

| Warm full-stat condition | Prior linked build on AMD EPYC 9V45 | Current build on Intel Xeon 6975P-C |
|---|---:|---:|
| 64 projects, Slay | 4.51 ms | 2.56 ms |
| 64 projects, npkill | 227.43 ms | 213.54 ms |
| 256 projects, Slay | 26.73 ms | 11.02 ms |
| 256 projects, npkill | 318.96 ms | 293.76 ms |

New compatibility work includes Unicode terminal search, trailing
exclusion-separator handling, and scan-only removal refusal UX. The
binary and host differ, so these observations do not isolate a
causal code-performance difference. Previous [two-run baseline](T014_STUDY_RESULTS.md)
and [integrated-candidate comparison](https://github.com/ThunderKhan/slay/blob/1ac3ad12e51cd686d436b60c7e9c1498ebb7f07d/docs/evidence/T014_STUDY_INTEGRATED.md)
remain unchanged. The earlier [controlled mount-cold study](https://github.com/ThunderKhan/slay/blob/6123771e3677e78d5fe4b64f6df23565b45125c3/docs/evidence/T014_COLD_CACHE_RESULTS.md)
used a different, older executable (c7e0aad2…). This rerun does **not**
extend that cold-filesystem result to the new executable or establish
device-cold timings. First-touch means fresh prepared trees, not
cold OS/device caches. Warm repeats are fresh processes on the
same tree. Do not pool different hosts/builds to claim universal speed.

## All prespecified conditions on the current runner

Medians in milliseconds (RSS KiB). Every row comprises
20 matched pairs; the intervals quantify within-run variation.

| Fixture / mode / state | Slay ms | npkill ms | Paired difference ms [95% interval] | Peak RSS KiB (Slay / npkill) |
|---|---:|---:|---:|---:|
| small-flat/discovery/first-touch | 1.75 | 191.46 | 189.77 [185.73, 190.97] | 3148 / 182300 |
| small-flat/discovery/warm-repeat | 1.57 | 192.24 | 190.67 [187.34, 192.15] | 3152 / 182586 |
| small-flat/full/first-touch | 1.78 | 194.63 | 192.92 [191.34, 194.69] | 3150 / 183822 |
| small-flat/full/warm-repeat | 1.65 | 195.32 | 193.68 [191.66, 196.13] | 3148 / 183748 |
| medium-flat/discovery/first-touch | 2.32 | 195.67 | 193.20 [191.87, 193.98] | 3150 / 184724 |
| medium-flat/discovery/warm-repeat | 2.09 | 194.15 | 192.08 [191.52, 193.83] | 3146 / 184540 |
| medium-flat/full/first-touch | 2.86 | 214.82 | 211.96 [209.39, 215.54] | 3168 / 187872 |
| medium-flat/full/warm-repeat | 2.56 | 213.54 | 210.94 [210.53, 212.60] | 3152 / 188014 |
| monorepo/discovery/first-touch | 6.79 | 210.55 | 203.60 [202.43, 206.75] | 3168 / 196308 |
| monorepo/discovery/warm-repeat | 5.84 | 211.05 | 205.28 [201.76, 206.87] | 3150 / 197406 |
| monorepo/full/first-touch | 12.07 | 296.03 | 283.77 [280.37, 287.36] | 3148 / 204082 |
| monorepo/full/warm-repeat | 11.02 | 293.76 | 282.40 [279.68, 285.88] | 3152 / 204518 |

## Reproducible evidence

- [Distribution rehearsal 52910930284](https://github.com/ThunderKhan/slay/actions/runs/52910930284)
  [original paired artifact 18307013493](https://github.com/ThunderKhan/slay/actions/runs/52910930284/artifacts/18307013493);
  [complete raw archive](T014_STUDY_CURRENT_RAW.zip), SHA-256
  `31b365d640170901ba2074b0ebc50783a71f1351df9ff4f7b32c047915fa5c03`.
- [Archived installed-product receipt](T014_STUDY_CURRENT_RECEIPT.json)
  from [original artifact 18306704490](https://github.com/ThunderKhan/slay/actions/runs/52910930284/artifacts/18306704490),
  SHA-256 `36b4f8d8cc68e1616d45012dc59c967250814381c10c2dc87e4bb1ef82262e28`.
- PR head `720ff8f9668ac4c7c8050a9ef7b3e59a90721311`, tested checkout
  `be614f99e800f6ea7d4681b41c8635c978947405`, tree
  `475846b555da7d5fb37ae2939c1cb9b814ddd7bb`; optimized binary SHA-256
  `b34b003ba02a75b6d27d8a14be12136f8a10e150f5fd3ee50ba3545b9f598858`.
- npkill `ca908483869c51ccf81dcde05a717c165b053785`, Node v24.22.3,
  Blood 0.0.26 (#9278c48e), available Clang 18.1.3, Intel Xeon 6975P-C
  with CPU affinity [0,1,2,3], Linux 7.0.0-1018-aws, filesystem
  ext2/ext3 as reported by GNU stat. See environment.json for exact
  hashes, the full plan, and compiler/runtime/runner identifiers.

This supports matched, startup-inclusive CLI scan performance for
these synthetic fixtures on this host. It measures neither production
deletion nor device-cold behavior and does not approve a release.
