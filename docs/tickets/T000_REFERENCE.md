# T000 — Freeze upstream and Blood contracts

| Field | Value |
| --- | --- |
| ID | T000 |
| Type | Foundation |
| Status | DONE |
| Priority | P0 |
| Owner | Codex |
| Reviewer | Independent reviewer |
| Branch / worktree | ticket/t000-foundation |
| Parallel wave | 0 |
| Blocked by | None |
| Spec references | [Behavior](../contract.md#t000) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Freeze upstream and Blood contracts.

## Scope and explicit non-goals

Pin ca908483869c51ccf81dcde05a717c165b053785 (package 1.0.0), compiler and fixture manifest v1. Inventory source, tests, help, keys, hidden modes, exported types and active update behavior. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the foundation boundary and tests/foundation. Define shared fixture v1 and module seams. Use the upstream checkout independently.

## Research and design

Compare the pinned source with observed behavior for reference. Document any ambiguity before changing the contract.

## Acceptance criteria

- [x] Build both smoke programs, capture argv and terminal traces, resolve doc conflicts and assign every behavior a case ID.
- [x] A missing primitive or unowned case blocks the relevant wave. Record OS probes and adapter decision.
- [x] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Reviewed local revision d2e45d8, package.blood, main.blood, tests/foundation and documentation
- See [baseline](../REFERENCE.md). Native check, build and one test passed. Reference traces captured.
- Independent review PASS. Fresh capture matched byte for byte.
- Native Windows and macOS pending at T013. Integration tracked by the ticket PR.
