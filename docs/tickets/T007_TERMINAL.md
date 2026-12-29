# T007 — Browse live results

| Field | Value |
| --- | --- |
| ID | T007 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t007-terminal |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t007) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Browse live results.

## Scope and explicit non-goals

Navigation, details, parent opening, help, status, resize, quit and search per terminal specification. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the terminal boundary and tests/terminal. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for terminal. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Replay slash search, Enter, details and return while rows arrive. Verify parent opener arguments with a test double.
- [ ] Escape, interrupt and narrow windows restore terminal and preserve selection identity.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- Linux PTY replay via tests/terminal/check.py. Live scan frames use std.os.Libc bytes_readable. PTY verifies grouped search input, opener stub and terminal restoration. Native platform checks pending.
- Independent Linux PASS after grouped input fix. PR #9 merged 75886cc.
- Risks and integrated revision pending
