# T014 exact-current controlled filesystem mount-cold replication

**Observed on 31 December 2026:** the preregistered same-workload study
passed on one dedicated GitHub-hosted Ubuntu Linux VM with the exact
optimized SLAY executable previously accepted in the 720ff8f distribution
rehearsal. This is a fresh read-only mounted ext4 **workload namespace**
comparison, not a physically cold storage-device or release verdict.

**Primary, fixed before data:** 64 disposable projects, full stats,
fresh attachment, 20 matched pairs: median SLAY **25.96 ms**, npkill
**270.68 ms**. Median paired difference (npkill minus SLAY) **243.96 ms**
(95% within-run order-stratified bootstrap interval 240.17–247.06);
median paired ratio **10.33** (9.73–11.12). Median first valid result
2.66 vs 227.82 ms; GNU time peak RSS medians 3,226 vs 188,312 KiB.
Completion IQRs 24.21–29.25 vs 269.08–272.00 ms; p95s 81.31 vs
288.87 ms. GNU time is not aggregate simultaneous process-tree memory.

## Exact acceptance and independent raw verification

- All 320 predeclared timed CLI invocations and 51,200 candidate
  observations matched the independent generated path/allocated-size/
  timestamp/risk oracle. All 80 scheduled tool pairs retained their
  predeclared order, with ten pairs per tool order in each of four strata.
- Both image calibration witnesses had 0 resident bytes initially,
  262,144 after reading, and 0 after full unmount/detach and fresh
  attach; each caused 512 logical sectors read. The timed **160 cold**
  invocations caused 520–9,888 loop read sectors; **all 160 warm**
  repeats caused zero. Both tools matched median read-sector counts
  in every same-fixture/mode/cache stratum. All counter snapshots
  passed quiescence, nonreset, no-write/no-discard thresholds, and
  image SHA-256 was verified unchanged before final verdict.
- Independent read-only parsing rechecked the original artifact SHA,
  exact binary, Node/reference CLI/lockfile hashes, checkout/tree and
  allowed change paths, both calibration manifests, all individual
  normalized output hashes/counter deltas, order/row counts and
  all 16 paired bootstrap intervals plus median/IQR/p95/RSS/first-result
  descriptives from raw data. No failing measured or tail trial was
  omitted; every stratum below is reported.

## All prespecified conditions

Medians in milliseconds (RSS KiB), each row comprises 20 matched pairs.
The p95 estimates are descriptive with n=20; intervals are within-run
paired uncertainty, not uncertainty across machines.

| Fixture / mode / state | SLAY ms | npkill ms | Paired difference ms [95% interval] | Median read sectors (SLAY / npkill) | Peak RSS KiB (SLAY / npkill) |
| --- | ---: | ---: | ---: | ---: | ---: |
| medium-flat/discovery/mount-cold | 15.19 | 245.44 | 229.64 [227.43, 232.08] | 528 / 528 | 3192 / 185370 |
| medium-flat/discovery/warm-repeat | 4.14 | 241.65 | 237.09 [235.30, 238.43] | 0 / 0 | 3208 / 184606 |
| medium-flat/full/mount-cold | 25.96 | 270.68 | 243.96 [240.17, 247.06] | 1040 / 1040 | 3226 / 188312 |
| medium-flat/full/warm-repeat | 5.75 | 266.35 | 260.10 [257.04, 262.66] | 0 / 0 | 3224 / 188014 |
| monorepo/discovery/mount-cold | 145.61 | 282.03 | 137.69 [132.79, 142.59] | 7840 / 7840 | 3212 / 194262 |
| monorepo/discovery/warm-repeat | 15.60 | 263.42 | 247.09 [245.14, 249.11] | 0 / 0 | 3194 / 197232 |
| monorepo/full/mount-cold | 213.01 | 388.87 | 179.60 [171.19, 184.27] | 9888 / 9888 | 3216 / 203208 |
| monorepo/full/warm-repeat | 29.73 | 366.38 | 335.11 [331.13, 337.41] | 0 / 0 | 3200 / 203928 |

| Fixture / mode / state | First result medians (SLAY / npkill), ms | Completion p95 (SLAY / npkill), ms | Median paired ratio [95% interval] |
| --- | ---: | ---: | ---: |
| medium-flat/discovery/mount-cold | 2.46 / 208.15 | 24.51 / 249.23 | 16.03 [15.00, 16.70] |
| medium-flat/discovery/warm-repeat | 1.95 / 206.43 | 5.01 / 245.54 | 57.62 [49.40, 58.37] |
| medium-flat/full/mount-cold | 2.66 / 227.82 | 81.31 / 288.87 | 10.33 [9.73, 11.12] |
| medium-flat/full/warm-repeat | 1.96 / 220.76 | 6.97 / 288.55 | 45.58 [42.27, 48.22] |
| monorepo/discovery/mount-cold | 3.24 / 209.36 | 169.41 / 290.96 | 1.94 [1.88, 2.04] |
| monorepo/discovery/warm-repeat | 1.96 / 210.80 | 19.00 / 268.42 | 16.80 [16.65, 17.07] |
| monorepo/full/mount-cold | 3.77 / 265.91 | 410.54 / 412.01 | 1.83 [1.78, 1.89] |
| monorepo/full/warm-repeat | 2.02 / 241.79 | 33.10 / 371.36 | 12.20 [11.79, 12.39] |

The larger 256-project full-stat cold namespace has a much smaller
median paired ratio (**1.83**, not the 64-project 10.33). Its
completion IQRs were 203.67–222.83 vs 386.39–398.19 ms, but p95s
of 410.54 and 412.01 ms are nearly identical. Retaining those
tail observations prevents a median-only speed claim from concealing
variability. The aggregate scan mostly uses filesystem metadata;
the mount and provider storage latency matter, and both CLIs pay
process startup/output serialization costs.

## Provenance and reproducibility

- [Predeclared replication protocol](T014_COLD_CACHE_CURRENT.md)
  at commit `ea25b9aa399600444f4608fbb3bca13692f8b109` (before the
  only current run). [Hosted run 52957347545](https://github.com/ThunderKhan/slay/actions/runs/52957347545)
  [artifact 18326167470](https://github.com/ThunderKhan/slay/actions/runs/52957347545/artifacts/18326167470),
  [complete original raw ZIP](T014_COLD_CACHE_CURRENT_RAW.zip), 22,394 bytes,
  SHA-256 `e27bd8c034d4e26a4e7f8186b8e3904a6c158fa9bebe090a936a1d2cb8f45216`.
  Includes raw rows, both calibration/manifest records, runtime/hardware
  identity, schedule, all statistics and verdict, not executable binaries.
- Research checkout `ea25b9aa399600444f4608fbb3bca13692f8b109`, tree
  `8c92dc211f834fcd37ec4195b6554c49af2f9e65`; exact unchanged core
  `720ff8f9668ac4c7c8050a9ef7b3e59a90721311`, binary SHA-256
  `b34b003ba02a75b6d27d8a14be12136f8a10e150f5fd3ee50ba3545b9f598858`.
  Reference npkill `ca908483869c51ccf81dcde05a717c165b053785`,
  Node v24.22.3 exact hash, Blood 0.0.26 (#9278c48e),
  Ubuntu Clang 18.1.3, Linux 7.0.0-1020-azure, AMD EPYC 9V74 with
  CPU affinity [0,1,2,3]. Actual scope read-only direct-I/O loop,
  read-only/noexec/nodev/nosuid/noatime ext4.
- Earlier [mount-cold f31fe51 on AMD EPYC 7763](https://github.com/ThunderKhan/slay/blob/6123771e3677e78d5fe4b64f6df23565b45125c3/docs/evidence/T014_COLD_CACHE_RESULTS.md)
  and [exact-current 480-invocation warm/first-touch study](https://github.com/ThunderKhan/slay/blob/33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md)
  remain separate archived observations. The older mount-cold primary
  31.10 vs 353.58 ms and deeper 236.74 vs 512.44 ms used a different
  executable/host; the earlier exact-current warm 2.56 vs 213.54 ms
  was a different cache condition and host. Do not pool or infer a
  code-only speed delta. Earlier capability-only failed run and its
  pre-measurement correction remain preserved in the earlier archive.
  No current attempt was discarded or repeated.

## Exact distribution evidence and release boundary

The [native distribution rehearsal 52910930284](https://github.com/ThunderKhan/slay/actions/runs/52910930284)
tested checkout `be614f99e800f6ea7d4681b41c8635c978947405`, tree
`475846b555da7d5fb37ae2939c1cb9b814ddd7bb` (empty code diff from
720ff8f). Re-fetched all three original **installed-product receipt ZIPs**,
validated the byte SHA-256 against each Actions artifact digest, and
inspected the sole JSON member (not binaries). All native console,
checksum/architecture, one-command/native install and uninstall,
partial-uninstall retry, unrelated-files preservation, machine output,
read-only scan, human cancellation/confirmation/dry-run and T004
trailing-separator fixture checks passed under their preselected policies.
The three job logs also confirm adapter install/public API/declaration
typecheck/uninstall steps passed.

| OS / policy | Original evidence ZIP (artifact ID) | ZIP SHA-256 | JSON SHA-256 | Actual disposition |
| --- | --- | --- | --- | --- |
| Linux / required | [original receipt](T014_COLD_CACHE_CURRENT_LINUX_RECEIPT.zip) ([18306704490](https://github.com/ThunderKhan/slay/actions/runs/52910930284/artifacts/18306704490)) | `4d11df7768e2c2b68d0ffabf2ef11e58dd1b611aafaadf95987d498a124d961d` | `36b4f8d8cc68e1616d45012dc59c967250814381c10c2dc87e4bb1ef82262e28` | Guarded-removal fixtures passed; disposable FIFO refused before staging, not a recovered stage. |
| macOS / refused | [original receipt](T014_COLD_CACHE_CURRENT_MACOS_RECEIPT.zip) ([18307836214](https://github.com/ThunderKhan/slay/actions/runs/52910930284/artifacts/18307836214)) | `53debbfe1e5212f26b833f9eda4e2143179731145210522221d8b947198aba5b` | `6570950876d77c7475f9cd430aecfeb9a4d075a953be2ba0ca29b02a034566ec` | Unsupported-removal refused, no recovery claim. |
| Windows / refused | [original receipt](T014_COLD_CACHE_CURRENT_WINDOWS_RECEIPT.zip) ([18307353207](https://github.com/ThunderKhan/slay/actions/runs/52910930284/artifacts/18307353207)) | `6b7028d26a9346373ab674b193e6306be019a9b7788b2bfa6b2b5d0382f85969` | `78194d499fffb370050e2565daa24a730b4b70fc9ebb5b10bfd11d950c575c47` | Unsupported-removal refused, no recovery claim. |

This independent evidence review confirms the **ordinary** rehearsal
and scoped controlled mount-cold performance on the exact current
binary, not strict all-platform required removal. Mount startup reads
root/superblock metadata; underlying physical/provider/device caches,
executable/runtime cache, all files' payload residency, energy and
performance on user machines are not controlled or inferred. No
system-wide cache eviction or mount of a real drive was performed.
The preregistered mounted-filesystem cache gate passes on this dedicated
guest; physical-device coldness remains unverified. T013 must still
pass on the final exact release revision, native macOS/Windows guarded
removal safety and strict distribution acceptance remain blocked,
and independent final release review/approval remain necessary.
No package, tag, release, main merge or public binary is created by this
evidence branch.
