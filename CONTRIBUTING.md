# Contributing to SLAY

Thanks for helping improve SLAY. We welcome focused bug fixes, deterministic tests, documentation, accessibility improvements and performance work.

SLAY is a native Blood CLI with a TypeScript compatibility adapter and a separate website. Keep the native filesystem operations in Blood and preserve the [engineering contract](ENGINEERING.md).

## Report a problem or propose an improvement

Use the [issue templates](https://github.com/ThunderKhan/slay/issues/new/choose) for bug reports, feature requests and usage questions. Include the exact revision, OS, architecture, filesystem, expected behavior and a small reproducible example using generated data.

For vulnerabilities or unexpected filesystem mutation, follow the [security policy](SECURITY.md) and report privately. Do not post sensitive paths, exploit details or reproduction commands publicly.

Before starting a larger change, read the [implementation plan](docs/11_IMPLEMENTATION_PLAN.md), [compatibility contract](docs/contract.md) and [ticket workflow](docs/tickets/00_TICKET_SYSTEM.md). Follow [AGENTS.md](AGENTS.md) when using automated coding tools.

## Development setup

Clone the repository and create a focused branch:

```sh
git clone https://github.com/ThunderKhan/slay.git
cd slay
git switch -c fix/my-change
git status --short
git rev-parse HEAD
```

Use the following toolchain versions, matching the checked-in CI workflows:

| Area | Requirements |
| --- | --- |
| Native CLI | Blood 0.0.26, Clang 16+ and platform linker/SDK |
| Test harnesses | Python 3.12, without optimized assertions |
| TypeScript adapter | Node 24 and npm |
| Website | Node 26 and npm (production CI version) |

Download the compiler from the [pinned Blood release](https://github.com/anomalyco/blood/releases/tag/v0.0.26), verify its platform archive SHA-256 against [native CI](.github/workflows/ci.yml) or the [distribution workflow](.github/workflows/distribution.yml), then put the verified executable on PATH. Do not run an unverified binary.

### Native CLI

From repository root, with Blood available on PATH:

```sh
blood --version
blood pkg fetch
git diff --exit-code -- package.lock
blood check --frozen
blood test --frozen
```

On Linux and macOS, build in a temporary directory and verify the version:

```sh
build_dir="$(mktemp -d "${TMPDIR:-/tmp}/slay-contrib.XXXXXX")"
blood build --frozen -o "$build_dir/slay"
"$build_dir/slay" --version
```

On Windows, use a disposable build directory and follow the native Windows steps in [CI](.github/workflows/ci.yml), including the `.exe` output and console tests. Preserve the tracked dependency lock unless you are deliberately changing dependencies.

The current main contains the integrated native runtime. The accepted runtime `57a1b92` passed native Linux x86-64, macOS arm64 and Windows x86-64 tests under the [approved removal policy](docs/12_PRACTICAL_REMOVAL_CONTRACT.md). See its [exact acceptance evidence](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md). These are scoped test results, not a public binary release or a claim of complete upstream parity.

### Node adapter

With the verified native executable built in the temporary directory above, run from repository root on Linux/macOS:

```sh
(cd adapter && npm ci --ignore-scripts && SLAY_BIN="$build_dir/slay" npm test)
```

Use the corresponding native Windows executable for Windows checks. See the [adapter implementation](adapter/index.ts) and [native CI workflow](.github/workflows/ci.yml) for the platform-specific consumer and removal tests.

### Website

```sh
cd website
npm ci --no-audit --no-fund
npm run check
npm run dev
```

The check runs lint, TypeScript validation and the static production build. For browser smoke tests and local export serving, follow the [website guide](website/README.md). Preserve the [design system](website/design.md) and [website-specific guidance](website/AGENTS.md); do not change the native terminal identity or add telemetry as part of a site-only change.

## Testing safely

All tests that remove or replace files must use generated, disposable fixtures in an isolated, unprivileged test environment. Never substitute a real checkout, home directory, drive root, system folder or shared workspace.

- Use the applicable tests in [native CI](.github/workflows/ci.yml), the [distribution workflow](.github/workflows/distribution.yml) and the [verification plan](docs/06_VERIFICATION.md). Check that any mutation fixture and outside sentinel are generated and isolated.
- Discovery and dry runs must not mutate data. Validate containment and identity before live removal; refuse uncertain operations, never bypass a guard.
- Retain Linux's staged cleanup guard. macOS and Windows practical removal is scoped to trusted, user-owned, idle local workspaces (fixed local NTFS on Windows). Deletion is permanent and may be partial; do not claim rollback or protection from hostile concurrent replacement.
- Test native changes on the affected OS, architecture and filesystem. Report skipped, unavailable and failed checks honestly.
- For performance changes, use matched, repeated workloads with exact revisions, raw observations, cache conditions and correctness checks. Report regressions and tail latency as well as median improvements.

## Pull requests

1. Keep the change focused; link the issue or ticket and describe the observable problem, intended behavior and baseline revision.
2. Add regression coverage for the original failure and relevant negative or boundary cases.
3. Run the applicable checks and record the commands, environments, results and unresolved limitations in the PR.
4. Preserve existing work. Never force-push or overwrite another contributor's work.
5. Wait for review and the [repository merge gate](.github/workflows/verify.yml). Do not disable checks or treat simulated or skipped cases as passing results.

Use the [pull request template](.github/pull_request_template.md) when describing your changes. Maintainers coordinate integration and releases; passing development CI does not authorize publishing binaries or registry packages.

Contributions are subject to the project's [MIT license](LICENSE) and [third-party attribution](docs/NOTICE.md).
