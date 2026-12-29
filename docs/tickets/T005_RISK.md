# T005 — Expose sensitive results deliberately

| Field | Value |
| --- | --- |
| ID | T005 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t005-risk |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t005) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Expose sensitive results deliberately.

## Scope and explicit non-goals

Mirror risk classifications, reasons, default suppression and --include-sensitive. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the risk boundary and tests/risk. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for risk. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Compare ordinary and sensitive fixture paths with and without opt-in.
- [ ] Visibility never authorizes removal. Verify behavior in interactive and machine output.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test (13 passed), build and CLI suites passed. JSON and TUI integration pending.
- Independent Linux PASS after relative HOME fix. PR #7 merged 630dba4.
- Risks and integrated revision pending
