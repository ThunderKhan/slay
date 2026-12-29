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

Connect all slices through one entry point. Reconcile reference cases, user documentation and platform results. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the integration boundary and tests/integration. Own entry point integration and evidence. Return behavioral fixes to slice owners.

## Research and design

Compare the pinned source with observed behavior for integration. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Run real binary, TUI, machine output and consumer comparisons on the platform matrix. Attach evidence by case ID.
- [ ] Any dropped feature, changed sentinel, unresolved discrepancy or missing required platform blocks sign-off.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- [Case-by-case evidence, CI revisions, and known gaps](../evidence/T013.md).
- Draft PR [#17](https://github.com/ThunderKhan/slay/pull/17) integrates Linux CLI, terminal, public adapter and pinned-reference checks with macOS/Windows discovery and refusal checks.
- Keep this ticket open: native guarded removal is unavailable outside Linux. Cross-platform interactive and consumer parity remain unproved.
