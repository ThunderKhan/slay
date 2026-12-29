# T009 — Remove only authorized candidates

| Field | Value |
| --- | --- |
| ID | T009 |
| Type | Vertical slice |
| Status | BLOCKED |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t009-removal |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t009) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Remove only authorized candidates.

## Scope and explicit non-goals

Single shared guard for CLI and library, --dry-run simulation including delay, errors and per-item results. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the removal boundary and tests/removal. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for removal. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Remove a disposable candidate once. Compare dry-run tree hashes and verify the outside sentinel.
- [ ] Reject roots, dot paths, swapped ancestors, links and junction escapes. Retry cannot delete a recreated entry.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test and python tests/removal/check.py passed on Linux.
- Independent FAIL. Added ancestor IDs, nested identity and mount checks. Private staging isolates the original name after rename. Concurrent modifications through previously opened handles remain unresolved.
- Keep destructive behavior disconnected from CLI. A replacement before rename can become stranded at .slay-<token>/item. Return recovery details before any production integration. Require isolation and race tests before live use.
