# Engineering contract

## Design

Start with one working vertical slice. Separate pure decisions from filesystem, time and terminal effects. Prefer simple sequential code until measurements justify concurrency. Bound queues and handles. Cancel pending work, release resources and restore terminal state on every exit. Keep stable candidate IDs through sorting and asynchronous updates.

## Invariants

- Discovery never removes files. A match describes a candidate, never permission. A dry run has no mutating capability, even through the API or batch path.
- Validate input before traversal. Recheck object identity, ancestors, link status and containment at removal. Refuse uncertain operations. A string prefix check or a one-time canonical path is insufficient. [ADR 002](docs/12_PRACTICAL_REMOVAL_CONTRACT.md) defines the approved trusted idle local-workspace model and the residual check-to-use race on practical Windows/macOS cleanup; Linux's stronger staged guard is unchanged.
- Keep raw paths separate from escaped display labels. Preserve Unicode, spaces and control characters in machine output through proper encoding. Never interpolate paths into a shell.
- Unknown size and age differ from zero. Do not double count results, failed removals or simulations. Never automatically retry an interrupted or failed cleanup, reuse stale approval, or remove an observed replacement. Request a fresh inspection and authorization. Linux's existing staging/retry guard is retained; practical Windows/macOS cleanup does not claim immunity to concurrent replacement after the final recheck or recovery of deleted files.
- With fixed inputs and clock, decisions are deterministic. Respect upstream ordering where defined. Test idempotency of repeated scans, cancellation and cleanup attempts.

## Playbooks

For a feature, record preconditions, expected effects and postconditions before writing the smallest passing implementation. For a bug, isolate a failing fixture, fix its cause and keep the regression test. For refactoring, preserve observable traces. For performance changes, publish equivalent before/after workloads and report regressions alongside wins.

Review correctness, boundary cases, error propagation, ownership, complexity and portability. Trace every removal path to the same guard. Test a real binary as well as isolated functions. No passing claim from skipped tests or unverified mocks.

## Handoff

Record ticket, branch, commit, paths, commands, environment, actual outcomes, unresolved risks and integration revision. Follow the [verification plan](docs/06_VERIFICATION.md). Never publish personal paths or secrets in evidence.
