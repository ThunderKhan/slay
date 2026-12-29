# T004 — Discover candidates within scope

| Field | Value |
| --- | --- |
| ID | T004 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t004-walk |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t004) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Discover candidates within scope.

## Scope and explicit non-goals

Apply -E --exclude, default ignores and --no-ignore-default. Test whole names, ./rooted, nested, **/suffix, absolute, drive and UNC forms, trailing separators and Unix escapes. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the walk boundary and tests/walk. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for traversal. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Compare nested matches, hidden directories, empty roots and cancellation on fixture v1.
- [ ] Reject unsupported wildcards. Exercise cycles, unreadable paths and a sibling sharing the root prefix.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test (11 passed), native build and three CLI suites passed. Linux only.
- Independent Linux PASS, PR #6 merged f53f149. Native Windows and cancellation integration pending.
- Risks and integrated revision pending
