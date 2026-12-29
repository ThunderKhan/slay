# T000 — Freeze upstream and Blood contracts

| Field | Value |
| --- | --- |
| ID | T000 |
| Type | Foundation |
| Status | READY |
| Priority | P0 |
| Owner | Unassigned |
| Reviewer | Unassigned |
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

- [ ] Build both smoke programs, capture argv and terminal traces, resolve doc conflicts and assign every behavior a case ID.
- [ ] A missing primitive or unowned case blocks the relevant wave. Record OS probes and adapter decision.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- Commands and observed results pending
- Reviewer and PASS / FAIL / INCONCLUSIVE pending
- Risks and integrated revision pending
