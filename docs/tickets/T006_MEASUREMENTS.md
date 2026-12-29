# T006 — Measure size and project activity

| Field | Value |
| --- | --- |
| ID | T006 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t006-metrics |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t006) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Measure size and project activity.

## Scope and explicit non-goals

--size-unit auto/mb/gb, -s --sort size/path/age, --older-than days, --no-size, --no-age and --no-stats. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the metrics boundary and tests/metrics. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for measurements. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Compare 1024 MB boundary, tied values, newest project file and exact day cutoff using fixed times.
- [ ] Check unavailable metadata, zero bytes, skipped work and incompatible age filters.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, test, native build and tests/metrics/check.py. Linux tests use disposable trees.
- Independent Linux PASS including unknown timestamps. PR #8 merged a423a13.
- Risks and integrated revision pending
