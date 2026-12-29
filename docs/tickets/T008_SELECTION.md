# T008 — Select individual and grouped candidates

| Field | Value |
| --- | --- |
| ID | T008 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t008-selection |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t008) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Select individual and grouped candidates.

## Scope and explicit non-goals

Single actions, multi-select, range reversal, select all, clear and filtered batches. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the selection boundary and tests/selection. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for selection. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Replay t, Space, v, movement, v and Enter. Compare exact IDs sent to a recording action sink.
- [x] Cancel and toggle off clear the intended state. Sorting cannot retarget a pending operation.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- 17 Blood tests passed and PTY selection preview verified.
- Independent PASS after sorting regression fix. PR #10 merged e3daea6.
- Risks and integrated revision pending
