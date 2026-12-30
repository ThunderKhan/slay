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
  own hosts. Production cleanup is disabled. Separate guarded-removal research
  is not a substitute for verified native product behavior.
- **Reference parity:** all 69 pinned built-in rules have hand-labeled fixtures
  for both JSON formats. The new [profile matrix](https://github.com/ThunderKhan/slay/actions/runs/52839079647)
  passed on Linux, Windows and macOS. This does not establish full library,
  terminal or removal parity.
- **Release:** no packages, tags or published binaries. A verified archive or
  a warm/first-touch benchmark is not a release or a cold-cache performance
  claim.

Work only in disposable test trees. Keep independent research and release
claims separate from the behavior shipped by the product.
