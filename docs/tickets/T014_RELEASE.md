# T014 — Validate install and performance

| Field | Value |
| --- | --- |
| ID | T014 |
| Type | Verification |
| Status | BLOCKED on T013; local rehearsal available |
| Priority | P0 |
| Owner | Unassigned |
| Reviewer | Unassigned |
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

- [ ] Smoke-test clean installs, checksums, versions and uninstall. Verify actual installed native product, typed consumer and platform-specific successful removal: Linux `required`, macOS/Windows `practical`, no `refused` fallback. Record observed obstructions, nonmutation, partial/failure behavior, archive rejection and independent review; do not infer recovery on practical platforms.
- [ ] Rerun the preregistered matched warm/first-touch and dedicated isolated mounted-filesystem-cache study for the exact frozen combined executable; retain original raw trials, provenance, failures, all strata and statistics. No device-cold or universal speed claim.
- [ ] Reject wrong-platform artifacts or unsupported speed claims. Keep publication separate.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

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
  evidence only. It does not permit publication. macOS/Windows removal remained disabled in that earlier rehearsal; the ADR 002
  practical native acceptance remains pending.
- Independent distribution draft `ff7cf5d` passed all three native clean-install jobs in [run 52529739822](https://github.com/ThunderKhan/slay/actions/runs/52529739822). Exact combined release verification includes the Windows console harness against the extracted checksummed optimized executable, not just the debug build. No product archives are published.
- Gate remains open: complete T013, pass the exact integrated installed-product matrix with successful guarded/practical removal, obtain independent review, and secure matched benchmark evidence for that same executable. The earlier [335d463 warm and controlled mounted-filesystem report](https://github.com/ThunderKhan/slay/blob/259ac62861f2a2004af17d464658c7147f7509c4/docs/evidence/T014_335D463_RESULTS.md) is verified only for its earlier executable and refusal-era platform scope. First-touch is not a cold-cache run; freshly mounted fixture namespace results are not physical-device-cold evidence. Do not reuse old timings for a changed native candidate. Publication remains separate.
