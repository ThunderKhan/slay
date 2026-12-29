# T010 — Run confirmed and unattended cleanup

| Field | Value |
| --- | --- |
| ID | T010 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t010-batch |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t010) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Run confirmed and unattended cleanup.

## Scope and explicit non-goals

-D --delete-all requires explicit targets. -y skips confirmation with delete-all. Include text summary, per-folder output and dry-run. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the batch boundary and tests/batch. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for batch. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Compare confirmed, declined, simulated and unattended batches with a recording guard.
- [x] Missing targets never mutate. A failed removal yields exit 1 and correct partial totals.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- 18 Blood tests and tests/batch/check.py passed. Linux fixtures cover mixed failure, dry run, confirmation and cancellation.
- Independent PASS after literal false path regression test. PR #13 merged 5c2ef85.
- Risks and integrated revision pending
