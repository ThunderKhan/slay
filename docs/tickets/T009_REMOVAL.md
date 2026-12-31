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

Single shared guard policy for CLI and library, --dry-run simulation including delay, errors and per-item results. Exclude unrelated enhancements and publication. The original DONE slice below describes Linux. The owner-approved [ADR 002](../12_PRACTICAL_REMOVAL_CONTRACT.md) amends only macOS/Windows native acceptance; that implementation and integration evidence are still pending under T013.

## Independence / ownership contract

Own the removal boundary and tests/removal. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for removal. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Remove a disposable candidate once. Compare dry-run tree hashes and verify the outside sentinel.
- [ ] Reject roots, dot paths, swapped ancestors, links and junction escapes. Preserve the existing Linux staged protection for replaced entries. For practical macOS/Windows, require observed stale identity/type/ancestor refusal before the final recheck, no-follow links and no automatic retry or reuse of stale approval; no atomic post-recheck race or guaranteed recovery claim.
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

## ADR 002 follow-up (pending)

The historical Linux acceptance remains unchanged. Run the actual practical-platform guard cases PR.A1–PR.API in ADR 002 on Windows/macOS, including successful native cleanup, protected path refusals, truthful failure, partial/cancellation boundaries and separate adapter authorization. Do not mark the new scope implemented or supported from research probes, mocks or old refusal-only CI. T013 owns combined sign-off.
