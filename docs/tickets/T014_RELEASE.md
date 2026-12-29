# T014 — Validate install and performance

| Field | Value |
| --- | --- |
| ID | T014 |
| Type | Verification |
| Status | DRAFT |
| Priority | P0 |
| Owner | Unassigned |
| Reviewer | Unassigned |
| Branch / worktree | ticket/t014-distribution |
| Parallel wave | 3 |
| Blocked by | T013 passes on the release revision |
| Spec references | [Behavior](../contract.md#t014) · [Verification](../06_VERIFICATION.md) · [Terminal](../05_UI_UX.md) |

## Goal

Validate install and performance.

## Scope and explicit non-goals

Package standalone Blood binaries and compatibility adapter. Document installation, upgrades, usage, warnings and upstream notices. Exclude unrelated enhancements and publication.

## Independence / ownership contract

Own the distribution boundary and tests/distribution. Own packaging and install checks against the verified binary.

## Research and design

Compare the pinned source with observed behavior for release. Document any ambiguity before changing the contract.

## Acceptance criteria

- [ ] Smoke-test clean installs, checksums, versions and uninstall. Publish equivalent workload measurements with raw evidence for review.
- [ ] Reject wrong-platform artifacts or unsupported speed claims. Keep publication separate.
- [ ] Repeated runs on fresh fixtures agree after allowed normalization.

## Verification plan

Record inputs and expected outcomes first. Run the above cases independently and compare with the pinned reference where applicable. Attach failures and the actual revision. Distinguish isolated tests from integrated results.

## Handoff / independent review

- Commit and changed paths pending
- Commands and observed results pending
- Reviewer and PASS / FAIL / INCONCLUSIVE pending
- Risks and integrated revision pending
