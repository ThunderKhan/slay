# T013 — Verify complete rewrite

| Field | Value |
| --- | --- |
| ID | T013 |
| Type | Integration |
| Status | ACCEPTED — revised practical native scope |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Independent scoped guard, integration and distribution review |
| Branch / worktree | ticket/t013-integration |
| Parallel wave | 2 |
| Blocked by | T001–T012 reviewed and available together |
| Spec references | [Behavior](../contract.md#t013) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Verify the integrated standalone Blood product under the amended acceptance boundary.

## Scope and explicit non-goals

Connect all slices through one entry point. Reconcile reference cases, user documentation and platform results. Exclude unrelated enhancements and publication. The owner-approved [ADR 002](../12_PRACTICAL_REMOVAL_CONTRACT.md) replaces mandatory atomic staging/guaranteed recovery with trusted idle local-workspace practical removal on macOS/Windows. Linux's stronger guard and tests remain required. This is a scoped contract amendment; the exact integrated verification below establishes only that applicable revised native scope.

## Independence / ownership contract

Own the integration boundary and tests/integration. Own entry point integration and evidence. Return behavioral fixes to slice owners.

## Research and design

Compare the pinned source with observed behavior for integration. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Run real binary, TUI, machine output and consumer comparisons on the platform matrix. Attach evidence by case ID.
- [x] No required applicable native case, changed sentinel, unexplained/unaccepted discrepancy or required platform remains open within the revised tested scope. Any such issue in future revisions blocks sign-off. Explicitly distinguish the ADR 002 waiver from other documented unsupported cases; do not claim full upstream parity.
- [x] Verified Linux guarded and macOS/Windows practical successful native removal in real CLI/TUI, JSON/JSON-stream, batch and typed public API operation plus all mandatory refusals/dry-run/sentinel checks. Attach ADR 002 case evidence, observed failures/partial states and independent guard review, including permitted link behavior, protected roots and stale pre-operation identities.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- [Case-by-case evidence, CI revisions, and known gaps](../evidence/T013.md).
- Draft PR [#17](https://github.com/ThunderKhan/slay/pull/17) integrates Linux CLI, terminal, public adapter and pinned-reference checks with macOS/Windows discovery and refusal checks.
- Historical baseline 335d463 refused native macOS/Windows cleanup; the stronger native no-go research remains retained in ADR 002, not silently reclassified as passing.
- Exact runtime candidate `57a1b92db217defad6b85bb2efaf85bf829ea79a`, CI checkout `3806676ff67c6e71bf0eb040d9a041c0c38585ca` and tree `d4c15c7282be281b0a3a56aeea636bd6653fadd9` (the head and checkout trees are identical). [Slay CI 52972112526](https://github.com/ThunderKhan/slay/actions/runs/52972112526), [Distribution 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446) and [Completions 52972112449](https://github.com/ThunderKhan/slay/actions/runs/52972112449) passed all nine jobs. The [independent final acceptance ledger and raw archive](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md) records the scoped cases, conditional native fixture limits, executable hashes and prior failed runs.
- Applicable cases include explicit authorization, cancellation, dry-run/nonmutation, ordinary guarded/practical native removal, protected roots and aliases, stale captured identities, no-follow link and hardlink handling, reserved/special/locked obstruction, mixed batch failure and typed consumer boundaries. Windows controlled injected failure after actual child cleanup reports false/partial without retry; Darwin actual rmdir permission denial after cleanup also reports partial. No current hostile-concurrency/recovery promise on practical hosts.
- Conditional unavailable creation: the generated target had no short 8.3 alias on the tested NTFS volume; the APFS test volume rejected malformed UTF-8 name creation. Neither specific native mutation case passed or was performed; raw exact names, local supported volume scope and intentional refusal rules remain the boundary. Unsupported regex/adapter cases are documented; no claim of complete upstream parity.
- Final exact candidate accepted within the revised tested scope; publication and wider compatibility claims remain separate.