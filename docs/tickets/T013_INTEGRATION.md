# T013 — Verify complete rewrite

| Field | Value |
| --- | --- |
| ID | T013 |
| Type | Integration |
| Status | IN_PROGRESS |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t013-integration |
| Parallel wave | 2 |
| Blocked by | T001–T012 reviewed and available together |
| Spec references | [Behavior](../contract.md#t013) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Verify complete rewrite.

## Scope and explicit non-goals

Connect all slices through one entry point. Reconcile reference cases, user documentation and platform results. Exclude unrelated enhancements and publication. The owner-approved [ADR 002](../12_PRACTICAL_REMOVAL_CONTRACT.md) replaces mandatory atomic staging/guaranteed recovery with trusted idle local-workspace practical removal on macOS/Windows. Linux's stronger guard and tests remain required. This is a scoped contract amendment, not a passing implementation result.

## Independence / ownership contract

Own the integration boundary and tests/integration. Own entry point integration and evidence. Return behavioral fixes to slice owners.

## Research and design

Compare the pinned source with observed behavior for integration. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Run real binary, TUI, machine output and consumer comparisons on the platform matrix. Attach evidence by case ID.
- [ ] Any dropped required feature, changed sentinel, unexplained/unaccepted discrepancy or missing required platform blocks sign-off. Explicitly distinguish the ADR 002 waiver from other documented unsupported cases; do not claim full upstream parity.
- [ ] Verify Linux guarded and macOS/Windows practical successful native removal in real CLI/TUI, JSON/JSON-stream, batch and typed public API operation plus all mandatory refusals/dry-run/sentinel checks. Attach ADR 002 case evidence, observed failures/partial states and independent guard review, including permitted link behavior, protected roots and stale pre-operation identities.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- [Case-by-case evidence, CI revisions, and known gaps](../evidence/T013.md).
- Draft PR [#17](https://github.com/ThunderKhan/slay/pull/17) integrates Linux CLI, terminal, public adapter and pinned-reference checks with macOS/Windows discovery and refusal checks.
- Historical baseline 335d463 still refuses native macOS/Windows cleanup; this is not practical support. The stronger native no-go research is retained in ADR 002, not silently reclassified as passing. Keep this ticket open until the revised native platforms and all required integration cases pass on the exact combined tree and remaining unsupported behavior is reconciled. Independent review is required.
