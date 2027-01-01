# T012 — Support existing API consumers

| Field | Value |
| --- | --- |
| ID | T012 |
| Type | Vertical slice |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t012-adapter |
| Parallel wave | 1 |
| Blocked by | T000 publishes fixture v1 and interfaces |
| Spec references | [Behavior](../contract.md#t012) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Support existing API consumers.

## Scope and explicit non-goals

Npkill constructor, service overrides, startScan$, stopScan, getSize$, getNewestFile$, delete$, getLogs$, validateRoot, getVersion and all src/index.ts type exports. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the adapter boundary and tests/adapter. Use fixture v1 and recording doubles for neighboring boundaries. Leave entry point edits to T013.

## Research and design

Compare the pinned source with observed behavior for library. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Compile a TypeScript consumer and compare Observable events, completion, errors and unsubscribe using fixture services.
- [ ] Invalid roots and forbidden delete paths fail safely. Cancellation leaves no workers or subscriptions.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- Strict TypeScript consumer compiled and passed on Linux via SLAY_BIN and npm test.
- Independent review PASS, PR #16 merged 71fd8dd. Public consumer and file service tests passed.
- Risks and integrated revision pending
