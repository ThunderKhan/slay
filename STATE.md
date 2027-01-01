# Slay handoff

T000–T012 are represented on `main`. On the combined integration candidate,
[T013](docs/tickets/T013_INTEGRATION.md) and [T014](docs/tickets/T014_RELEASE.md)
are accepted under the owner-approved revised practical native scope. This is
not publication or full upstream parity. This verification does not update main or publish packages, tags or public
release binaries.

## Current integration candidate

The `edith/slay-integration` branch retains the original implementation and
topic histories. Exact runtime candidate `57a1b92db217defad6b85bb2efaf85bf829ea79a`, CI checkout `3806676ff67c6e71bf0eb040d9a041c0c38585ca` and tree `d4c15c7282be281b0a3a56aeea636bd6653fadd9` (the head and checkout trees are identical). [Slay CI 52972112526](https://github.com/ThunderKhan/slay/actions/runs/52972112526), [Distribution 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446) and [Completions 52972112449](https://github.com/ThunderKhan/slay/actions/runs/52972112449) passed all nine jobs. The [independent final acceptance ledger and raw archive](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md) records the scoped cases, conditional native fixture limits, executable hashes and prior failed runs.

- **Linux x86-64:** existing stronger guarded CLI/adapter staged cleanup,
  authorized removal, dry-run refusals and recovery tests are retained.
- **macOS arm64 / Windows x86-64:** actual native practical cleanup, confirmed
  CLI/TUI, JSON/JSON-stream and typed native consumers passed generated local
  workspace fixtures. Only trusted, user-owned idle local workspaces qualify;
  Windows mutation is scoped to verified fixed local NTFS. See [ADR 002](docs/12_PRACTICAL_REMOVAL_CONTRACT.md).
  Permanent deletion has no guaranteed staging, rollback or hostile-concurrent
  replacement protection. macOS exercised a real within-tree partial failure;
  Windows exercised an injected final-root error after real child cleanup,
  not a kernel interruption. The generated target had no short 8.3 alias
  on the hosted NTFS fixture; APFS rejected invalid UTF-8 entry creation.
  Those contingent cases were not executed or counted as passes. Wider
  filesystem or alias behavior is unverified.
- **Reference:** pinned profile/read/consumer checks passed all three native
  hosts, 69 profile rules in each output form; scoped regex checks matched
  131/131 plus 25/25 expressions, with 5 plus 7 deliberate unsupported
  refusals. Full ECMAScript regex/extension-hook parity is not promised.
- **Distribution:** exact checksummed optimized native products passed native
  installation, console, consumer and uninstall, with Linux `required` and
  macOS/Windows `practical` policies (no refused fallback). Same executable
  Linux SHA-256 `37e20bcfdf29e445115b1a291ce1633fadce04ea4b7c586755a61344c6761bc1`
  matched the 480-invocation warm/first-touch study and independently rebuilt
  320-invocation [dedicated mounted-fixture run 52972816553](https://github.com/ThunderKhan/slay/actions/runs/52972816553). Both isolated read-only ext4 calibration witnesses passed (0 → 262,144 → 0 resident bytes); all 320 matched trials passed with 528–9,888 loop read sectors cold, zero warm and unchanged image hashes. Both studies compare matched read-only
  generated work; mount-cold measures a fresh isolated filesystem namespace
  and is not physical-device-cold or universal speed evidence.

Work only in disposable test trees. Review a dry-run before live cleanup.
Release approval, actual registry publication, and changed public-facing
support or performance claims remain separate owner decisions.
