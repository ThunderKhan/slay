# Slay handoff

T000–T012 are represented on `main`. The later [integration](docs/tickets/T013_INTEGRATION.md)
and [distribution](docs/tickets/T014_RELEASE.md) tickets remain open: a passing
development build is not a release approval.

## Current integration candidate

The `edith/slay-integration` branch builds on the [native-installer
candidate](https://github.com/ThunderKhan/slay/pull/24). It keeps JARVIS’s
existing implementation and the topic branches’ histories. See the
[independent acceptance ledger](docs/evidence/T013_ACCEPTANCE_REVIEW.md),
[case-by-case integration results](docs/evidence/T013.md) and [distribution
rehearsal](docs/DISTRIBUTION.md) for scope and known gaps.

- **Linux:** guarded CLI and adapter cleanup exist. Discovery and dry runs
  do not authorize removal. Interrupted recovery directories are reserved:
  see [recovery guidance](README.md).
- **Windows and macOS:** native discovery and read-only fixtures run on their
  own hosts. Production cleanup was disabled in the verified combined 335d463 candidate. The owner has now approved the [practical trusted-workspace cleanup contract](docs/12_PRACTICAL_REMOVAL_CONTRACT.md), with permanent deletion, identity/type and no-follow rechecks, truthful possible partial failure, and no mandatory staging/guaranteed recovery or hostile-concurrency claim on these hosts. Native implementation and exact integrated practical acceptance are still pending. Separate stronger research is not proof of product mutation.
- **Reference parity:** all 69 pinned built-in rules have hand-labeled fixtures
  for both JSON formats. The new [profile matrix](https://github.com/ThunderKhan/slay/actions/runs/52839079647)
  passed on Linux, Windows and macOS. This does not establish full library,
  terminal or removal parity.
- **Release:** no packages, tags or published binaries. The [exact 335d463 scientific warm and mounted-fixture report](https://github.com/ThunderKhan/slay/blob/259ac62861f2a2004af17d464658c7147f7509c4/docs/evidence/T014_335D463_RESULTS.md) is scoped to that earlier executable and not physical-device-cold evidence. Rerun on the final integrated native cleanup executable after it freezes. T013 and T014 remain open; no published capability claim from the scope decision alone.

Work only in disposable test trees. Keep independent research and release
claims separate from the behavior shipped by the product.
