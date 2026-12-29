# T011 — Preserve automation formats

| Field | Value |
| --- | --- |
| ID | T011 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t011-json |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t011) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Preserve automation formats.

## Scope and explicit non-goals

--json and --json-stream version 1. Preserve result fields, nullable size and projectModificationTime, optional deletion success/error and structured diagnostics. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the json boundary and tests/json. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for json. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Parse final results and meta.resultsCount/runDuration. Parse every stream line as version plus result before scan completion.
- [x] Verify empty sets, failed deletions, disabled stats, stderr errors, flush and absence of ANSI output.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test, native build and all Python CLI suites passed.
- Independent PASS after malformed option order tests. PR #15 merged 9c2759a.
- Risks and integrated revision pending
