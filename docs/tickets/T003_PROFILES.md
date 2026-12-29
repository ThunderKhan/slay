# T003 — Identify artifacts by profile

| Field | Value |
| --- | --- |
| ID | T003 |
| Type | Vertical slice |
| Status | IN_REVIEW |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t003-profiles |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t003) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Identify artifacts by profile.

## Scope and explicit non-goals

List -p --profiles, default node, comma combinations, all, user rules and -t --targets overriding profiles. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the profiles boundary and tests/profiles. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for profiles. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Exercise every upstream rule with matching markers and one near miss. Compare duplicates and custom profiles.
- [ ] An unrelated target or build directory lacking required markers stays untouched.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test (8 passed), build and two CLI suites passed. 69 rule fixtures include near misses.
- Reviewer and PASS / FAIL / INCONCLUSIVE pending
- Risks and integrated revision pending
