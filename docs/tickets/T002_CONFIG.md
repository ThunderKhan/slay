# T002 — Load existing user settings

| Field | Value |
| --- | --- |
| ID | T002 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t002-config |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t002) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Load existing user settings.

## Scope and explicit non-goals

--config, local then home .npkillrc. Cover rootDir, exclude, sortBy, sizeUnit, includeSensitiveResults, dryRun, defaultProfiles and profiles. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the config boundary and tests/config. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for config. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Test distinct local and home settings plus explicit path and CLI overrides.
- [x] Compare invalid JSON, missing files, unknown fields and invalid custom rules.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- blood check, blood test (6 passed), native build and tests/config/check.py passed. Config tests check dispatch only.
- Independent PASS after marker and read error fixes. PR #4 merged 3ede3e9. Linux CI passed.
- Risks and integrated revision pending
