# T014: a matched Linux command-line scan study

**Question, fixed before timing:** on the generated 64-project workspace, is
the median paired difference in warm full-stat command completion time
(npkill minus Slay) positive? A positive result concerns these two CLI builds,
the named workload and this host. The sign and interval are reported even if
the answer is negative or inconclusive. This does not benchmark deletion,
terminal rendering, an already-running Node service or all developer machines.

## Design

- Run an optimized native Blood CLI and the npm-lockfile build of
  `voidcosmos/npkill@ca908483869c51ccf81dcde05a717c165b053785`.
  Verify that Slay's source revision and binary digest match its installed
  product receipt. Run both as fresh processes from a generated directory,
  wrapped identically in GNU time. Include startup and output serialization.
- Generate three fixtures: 8 or 64 separate small projects with one payload
  per candidate, plus 256 projects under 16 groups with eight payload files
  per candidate, sparse files and noncandidate directories. Use fixed
  project modification times, explicit `node_modules` targets and JSON Lines.
  Each fixture runs with normal full stats and with `--no-stats`.
- Prepare a separate equivalent fixture and empty home for each tool. Its
  first scan is **first-touch**, not cold storage: fixture creation already
  touches blocks and metadata. Then run a different process on the same
  fixture/home for warm-repeat. Do not evict system caches or scan user data.
- Twenty pairs per fixture/mode, ten per tool order, seed 20261231. Each of
  twenty rounds runs all six fixture/mode combinations in randomized order.
  This yields 480 timed processes, not 480 independent hosts. Validate every
  candidate path, allocated size, project timestamp and sensitivity flag
  against the constructed fixture, compare normalized output hashes across
  both tools/replicates, and check the outside sentinel. Preserve trial
  failures; any mismatch invalidates the comparison rather than discarding
  bad trials or extrapolating timings.
- Primary endpoint: medium-flat/full/warm-repeat **paired difference in
  completion milliseconds**. Report median and an order-stratified percentile
  bootstrap interval (95%, 5,000 resamples of entire paired observations);
  also give the median of paired ratios (npkill/Slay), not a ratio of
  unmatched observations. Other fixtures, states and endpoints are
  descriptive, not multiple independent confirmatory hypotheses. Per tool,
  record completion, time to first JSON result and GNU time peak RSS: median,
  quartiles, p95, raw values. RSS is not simultaneous total memory across a
  tree of processes. No arbitrary warm-up or outlier filter.
- The interval describes variation on **one runner**, not portability or
  release readiness. No energy, disk-controller cache, total system memory,
  endpoint inside an interactive session, or statistical generality is
  inferred. Report multiple independent hosts separately before extending
  the claim. UI/installer changes are not evidence of scan speed improvement.

## Reproduce and inspect

Use Linux, Python 3.11+, GNU time, Node and the locked Blood compiler.
From a clean checkout run the release build and install rehearsal as in
[DISTRIBUTION](../DISTRIBUTION.md), saving its receipt. Build the pinned
[reference](../REFERENCE.md) with its lockfile, then:

```sh
python tests/distribution/test_study.py
python tests/distribution/study.py /path/to/slay /path/to/npkill /path/to/installed-product.json ./new-study-output
```

The destination must not exist. `environment.json` includes the randomized
schedule, Git revisions, binary hashes, engine/toolchain versions, OS, CPU,
affinity and runner identity. `trials.jsonl` contains raw rows and failures;
`summary.json`, `report.md`, and a `MATCHED` verdict are emitted only after
all comparisons pass. Incomplete artifacts without a verdict are **not**
appropriate for claims. After the initial evidence-branch runs, the workflow runs this extended
study on the integration PR, strict `release/acceptance-*` PRs, and on
explicitly requested manual/reusable runs;
look for the Linux `paired-study-*` artifact. No binary is published.

**Remaining gate:** a fresh workspace is not a cold-cache machine.
To measure OS-cache cold behavior, use a disposable dedicated native host
or fresh full guest per tool/trial with a prebuilt identical read-only
fixture volume, ensure no indexing or pre-scan, record boot/mount identity
and define whether the host/device cache is excluded. For each cold sample
take the warm repeat on that same boot; restart before switching tools.
Guest reset cannot establish device-cold. Do not flush a shared runner,
drop unrelated caches, or substitute file-data eviction for cold directory
metadata. This study alone does not close T013 or T014.
