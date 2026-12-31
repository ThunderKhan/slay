# T014 — Validate install and performance

| Field | Value |
| --- | --- |
| ID | T014 |
| Type | Verification |
| Status | ACCEPTED — exact scoped install and matched performance |
| Priority | P0 |
| Owner | Unassigned |
| Reviewer | Independent native receipt and benchmark/raw-trial review |
| Branch / worktree | ticket/t014-distribution |
| Parallel wave | 3 |
| Blocked by | T013 passes on the release revision |
| Spec references | [Behavior](../contract.md#t014) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Validate install and performance.

## Scope and explicit non-goals

Package standalone Blood binaries and compatibility adapter. Document installation, upgrades, usage, warnings and upstream notices. Exclude unrelated enhancements and publication. The [ADR 002](../12_PRACTICAL_REMOVAL_CONTRACT.md) amendment distinguishes native installed Linux guarded and Windows/macOS practical success, not refusal-only checks.

## Independence / ownership contract

Own the distribution boundary and tests/distribution. Own packaging and install checks against the verified binary.

## Research and design

Compare the pinned source with observed behavior for release. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Smoke-test clean installs, checksums, versions and uninstall. Verify actual installed native product, typed consumer and platform-specific successful removal: Linux `required`, macOS/Windows `practical`, no `refused` fallback. Record observed obstructions, nonmutation, partial/failure behavior, archive rejection and independent review; do not infer recovery on practical platforms.
- [x] Rerun the preregistered matched warm/first-touch and dedicated isolated mounted-filesystem-cache study for the exact frozen combined executable; retain original raw trials, provenance, failures, all strata and statistics. No device-cold or universal speed claim.
- [x] Reject wrong-platform artifacts or unsupported speed claims. Keep publication separate.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Read the [local install, upgrade, uninstall and benchmark guide](../DISTRIBUTION.md).
  Nothing is published to a registry or GitHub Releases.
- At T013 input `c80efad46a4e6851d461d792e209ba8b3896620e`, Blood 0.0.26
  and Clang 19 produced a Linux x86-64 release binary. The native install rehearsal
  passed: repeatable ZIP, expected digest, wrong checksum/platform, wrong binary
  format, unexpected member, existing destination refusal, version, real scan and uninstall.
- The separately packed adapter installed into a new npm consumer, discovered the fixture
  through the installed Blood CLI, and uninstalled successfully. Only compiled public
  entry points, manifest, license and attribution ship in the private tarball.
- The benchmark refused baseline Slay: one 16-byte fixture file occupied 4096 bytes;
  Slay reported 16. No comparison timings were emitted. Rerun after the T013 metrics
  correction, and attach raw observations from the exact release build.
- Isolated `distribution.yml` runs native release builds, archive/typed consumer install
  and uninstall on Linux, macOS and Windows and retains verified Linux raw JSON
  evidence only. It does not permit publication. macOS/Windows removal remained disabled in that earlier rehearsal; the separate exact ADR 002 practical native acceptance is recorded below.
- Independent distribution draft `ff7cf5d` passed all three native clean-install jobs in [run 52529739822](https://github.com/ThunderKhan/slay/actions/runs/52529739822). Exact combined release verification includes the Windows console harness against the extracted checksummed optimized executable, not just the debug build. No product archives are published.
- Exact runtime candidate `57a1b92db217defad6b85bb2efaf85bf829ea79a`, CI checkout `3806676ff67c6e71bf0eb040d9a041c0c38585ca` and tree `d4c15c7282be281b0a3a56aeea636bd6653fadd9` (the head and checkout trees are identical). [Slay CI 52972112526](https://github.com/ThunderKhan/slay/actions/runs/52972112526), [Distribution 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446) and [Completions 52972112449](https://github.com/ThunderKhan/slay/actions/runs/52972112449) passed all nine jobs. The [independent final acceptance ledger and raw archive](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md) records the scoped cases, conditional native fixture limits, executable hashes and prior failed runs.
- All three original native installer receipt ZIPs and embedded JSON hashes were independently verified. Each platform-specific successful policy, checksum/architecture, native console, installed API, version, clean install/uninstall, partial/sibling record protection and archive refusal passed. No actual upgrade between released versions or broader filesystem/recovery guarantee is inferred.
- Linux optimized executable SHA-256 `37e20bcfdf29e445115b1a291ce1633fadce04ea4b7c586755a61344c6761bc1`: matched exact installed receipt and read-only 480-invocation warm/first-touch study (52,480 checked observations), and independently built [dedicated mounted-fixture run 52972816553](https://github.com/ThunderKhan/slay/actions/runs/52972816553) (320 invocations; 51,200 checked observations). Both isolated read-only ext4 calibration witnesses passed (0 → 262,144 → 0 resident bytes); all 320 matched trials passed with 528–9,888 loop read sectors cold, zero warm and unchanged image hashes. All raw accepted/invalidity records, provenance, paired measurements and intervals are retained in the final archive. No first-touch or fresh mounted OS-filesystem cache result implies physical-device coldness or universal speed.
- Earlier [335d463 warm and controlled mounted-filesystem report](https://github.com/ThunderKhan/slay/blob/259ac62861f2a2004af17d464658c7147f7509c4/docs/evidence/T014_335D463_RESULTS.md) remains evidence only for that earlier executable and refusal-era native scope. No pooling or reclassification. Publication remains a separate owner decision.