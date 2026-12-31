# Contributing to SLAY

SLAY is a developer disk cleaner with a native Blood CLI, a TypeScript compatibility adapter and a separate website. We welcome focused bug reports, tests, documentation and improvements that respect the filesystem safety boundary. Please read the scope before making changes.

## Start here

- Read [the current state](STATE.md), [engineering contract](ENGINEERING.md), [working rules](AGENTS.md), [compatibility contract](docs/contract.md) and [ticket plan](docs/11_IMPLEMENTATION_PLAN.md).
- Use the [ticket workflow](docs/tickets/00_TICKET_SYSTEM.md) for implementation ownership, tests and review. For public bug reports or proposed features, use the repository's issue templates and link the relevant local ticket if one exists.
- Report security or unexpected deletion issues privately; see [SECURITY.md](SECURITY.md).
- Keep review discussions respectful and focused on the behavior, evidence and proposed change.

### What is verified?

Check the exact revision before reproducing or fixing a problem. At the main baseline `c82927c01642f0461a3d6be70cfff81f1a94590c`, the narrower implementation is described in STATE and README. The separate integrated runtime `57a1b92db217defad6b85bb2efaf85bf829ea79a` (and documentation-only follow-up `d142a61bc7a24f0204b005c77326cd28d734eb50`) was reviewed under the owner-approved practical scope. See the [exact acceptance and measurement evidence](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md) for the tested platform policies and limitations. That evidence is not a public release, complete upstream compatibility, or a claim that all of it is already on main.

On that verified integration revision, Linux keeps its stronger staged cleanup guard. Windows x86-64 on verified fixed local NTFS and macOS arm64 support practical permanent cleanup in trusted, user-owned, idle local workspaces within the documented bounds. No guaranteed recovery or hostile-concurrent mutation protection is claimed on those two platforms. Other host/filesystem/path cases may refuse. Do not test removal on a real workspace to establish coverage.

## Development setup

Clone the repository into a location you control, then check the revision and worktree:

```sh
git clone https://github.com/ThunderKhan/slay.git
cd slay
git status --short
git rev-parse HEAD
```

Use the baseline and branch agreed for your ticket, not another contributor's writable worktree. Preserve existing changes; don't force-push or rewrite shared history.

The Blood version is pinned by [package.blood](package.blood). The historical main CI installs Blood 0.0.26 and verifies the Linux x86-64 compiler archive SHA-256 before using it; see [the workflow](.github/workflows/ci.yml) and [reference freeze](docs/REFERENCE.md). Install the matching compiler/toolchain for your host from the pinned official Blood release, verify the relevant archive digest, and make it available on PATH. Do not run an unverified downloaded executable. Use Python 3.11+ without optimized assertions, and Node 24 with npm for the adapter and website. The exact integrated CI uses pinned toolchain/dependency checks; use the frozen lockfile commands when they exist in that revision.

### Core: current main foundation

On Linux, in an isolated development/test environment from repository root, with the verified Blood executable on PATH:

```sh
blood --version
blood check
blood test
build_dir="$(mktemp -d "${TMPDIR:-/tmp}/slay-contrib.XXXXXX")"
blood build -o "$build_dir/slay"
"$build_dir/slay" --version
python3 tests/args/check.py "$build_dir/slay"
python3 tests/config/check.py "$build_dir/slay"
python3 tests/walk/check.py "$build_dir/slay"
python3 tests/metrics/check.py "$build_dir/slay"
python3 tests/terminal/check.py "$build_dir/slay"
python3 tests/json/check.py "$build_dir/slay"
```

Use the commands in the checked-out revision's CI workflow as the authority. The integrated revision also uses `blood pkg fetch`, `git diff --exit-code -- package.lock`, `blood check --frozen`, `blood test --frozen` and `blood build --frozen` with its tracked lockfile, and native checks on their respective hosts. Do not silently regenerate a dependency lock or transplant workflows onto an incompatible baseline.

The replacement/removal, batch and adapter test harnesses can perform real deletion **of their generated disposable fixtures**. Run them in an isolated, unprivileged test environment only after verifying that fixture construction and outside-sentinel checks will be used; never replace fixture paths with personal, project, system or shared data:

```sh
python3 tests/removal/check.py
python3 tests/batch/check.py "$build_dir/slay"
(cd adapter && npm ci --ignore-scripts && SLAY_BIN="$build_dir/slay" npm test)
```

Follow [the verification plan](docs/06_VERIFICATION.md). Check results and keep all failing cases; do not disable checks to obtain a green run. Use the exact integration ticket and native workflows for new platform removal or installer features, not Linux-only evidence from this foundation.

### Website

The landing page is a separate project in [website/](website/README.md). From that directory:

```sh
npm ci
npm run check
npm run dev
```

`npm run check` runs lint, TypeScript validation and the static production build. Use the documented local static HTTP server and optional browser smoke check in [the website guide](website/README.md) for end-to-end UI validation. Respect [its own agent guidance](website/AGENTS.md) and [design system](website/design.md). Do not deploy, add telemetry, alter the native terminal art or claim additional platform support as part of a site-only change.

## Before opening a pull request

1. Describe the observable problem, expected behavior, scope and exact base revision. A small complete vertical slice is easier to review than a broad refactor.
2. Preserve existing safety and public behavior. Add deterministic fixtures for the failure and relevant negative/boundary cases.
3. Run applicable checks using disposable data. Discovery and previews must never mutate. Use no-follow identity/containment checks in removal paths; keep untrusted filenames separate from command text and escaped display labels. Treat uncertainty as refusal, never a reason to bypass the guard.
4. For a native claim, provide evidence from the affected native host (OS/architecture/filesystem/runtime). Note unavailable, skipped or failed checks accurately; Linux or simulated behavior is not Windows/macOS proof.
5. For performance claims, use equivalent frozen workloads, correctness-first comparison, repeated paired measurements, exact revision, hardware, cache-state definitions, raw results and dispersion. Report regressions and tail latency as well as median improvements. Don't equate a fresh filesystem mount with a cold physical device.
6. Keep the diff focused; don't share sensitive paths, keys, credentials or personal files in screenshots, logs or test fixtures. Record changed files, commands, results, limitations and ticket in your PR. Seek independent review per the ticket system.

The maintainer coordinates integration and any publication. Passing development CI alone is not release approval; no binary, package, release tag, registry or deployment should be published from a contribution without the separate owner decision. Code contributions are subject to the repository's [MIT license](LICENSE) and [upstream attribution](docs/NOTICE.md).
