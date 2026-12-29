# T001 — Resolve invocation and diagnostics

| Field | Value |
| --- | --- |
| ID | T001 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t001-args |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t001) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Resolve invocation and diagnostics.

## Scope and explicit non-goals

Default cwd, -d --directory, -f --full, -h --help, ?, -v --version, -e --hide-errors and all combinations in the option registry. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the args boundary and tests/args. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for arguments. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Compare empty argv, help, version and temporary home selection against the reference.
- [x] Match malformed flags, missing values, conflicting modes, stderr and status without side effects.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test (3 passed), native build and version and invalid option smoke tests passed. Missing path or target values rejected for safety.
- Independent review PASS after empty-list fix. PR #3 merged 8f506e7. Linux CI passed.
- Risks and integrated revision pending
