# T009 — Remove only authorized candidates

| Field | Value |
| --- | --- |
| ID | T009 |
| Type | Vertical slice |
| Status | DONE |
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
- Independent Linux core re-review PASS. PR #11 merged 6447a21. Initial review failed on concurrent replacements. The Linux implementation now verifies the ancestor chain, mount IDs and preflight manifest, then detaches each entry into private staging before unlinking.
- tests/removal/check.py injects swaps immediately before the outer and leaf renames in separate disposable builds. Both replacement objects survived. Diagnostics locate the staging directory. An interrupted removal can be partial. Inspect item and pending before any manual recovery. Never retry automatically.
- Scope assumes a trusted account and private staging. No defense claimed against a process with the same privileges intentionally modifying that staging area. No production CLI wiring in this ticket. Non-Linux operations fail closed.
- Linux renameat2 with RENAME_NOREPLACE prevents overwriting staging entries. Fixture includes two hard links to the same inode.
