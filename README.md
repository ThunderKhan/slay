<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/slay-wordmark-dark.svg">
    <img src="docs/assets/slay-wordmark.svg" alt="SLAY — crimson-marked katana and wordmark" width="342" height="90">
  </picture>
</p>

<p align="center"><strong>Reclaim space on your terms.</strong></p>
<p align="center">A native developer cleanup tool written in Blood.</p>

<p align="center">
  <a href="package.blood"><img alt="Blood 0.0.26" src="docs/assets/badge-blood.svg"></a>
  <a href="docs/05_UI_UX.md"><img alt="CLI and terminal interface" src="docs/assets/badge-terminal.svg"></a>
  <a href="adapter/package.json"><img alt="Node and RxJS compatibility adapter" src="docs/assets/badge-node.svg"></a>
  <a href="LICENSE"><img alt="MIT license" src="docs/assets/badge-license.svg"></a>
  <a href="STATE.md"><img alt="In development" src="docs/assets/badge-state.svg"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#how-slay-works">Architecture</a> · <a href="#measured-evidence">Benchmarks</a> · <a href="#platform-support">Platforms</a> · <a href="docs/01_INDEX.md">Documentation</a>
</p>

<p align="center">
  <img src="docs/assets/slay-terminal-rounded.svg" alt="SLAY terminal showing five development folders, their sizes and modification ages, one selected result and an active dry run" width="100%">
</p>

<p align="center"><em>Real terminal output from a dry run on five disposable projects, 120 × 40 characters. <a href="docs/TERMINAL_THEME.md#the-katana-browser">Compact view and controls</a> · <a href="docs/assets/README.md#current-katana-captures">Capture provenance</a>.</em></p>

## What is Slay?

Development dependencies, virtual environments, build artifacts and caches can accumulate long after you stop working on a project. Slay finds them, measures their disk allocation and modification age, and gives you one place to decide what to keep.

It is an original native implementation of the [npkill](https://github.com/voidcosmos/npkill) workflow, built in [Blood](https://github.com/anomalyco/blood). The standalone executable does not require Node.js; the npx install route includes a Node launcher.

- **Find** — discover folders using 20 built-in ecosystem profiles, custom target names, marker rules and exclusions.
- **Review** — filter results, compare modification ages, inspect sensitive paths, and select the exact folders to review.
- **Reclaim** — preview a cleanup first. Approve only the paths you intend to remove. Linux uses staged cleanup; macOS and Windows use the narrower local-workspace policy described below.
- **Automate** — consume versioned JSON or newline-delimited results, or use the typed RxJS-compatible Node adapter.

**Status:** source preview available from main, not an official binary or npm registry release. The npx installer builds the [verified native runtime](https://github.com/ThunderKhan/slay/tree/57a1b92db217defad6b85bb2efaf85bf829ea79a). The [older pinned source preview](docs/PREVIEW_INSTALL.md) builds 720ff8f and supports removal only on Linux. The npx preview has the [platform behavior below](#platform-support).

## Quick start

### 1. Install from GitHub

```sh
npx ThunderKhan/slay install
slay --version
```

Then type `slay` in your terminal. The installer runs from GitHub's current main and builds the exact verified native runtime locally; it is not a registry package. Requires Node 22.15+, npm/npx, Python 3.12+, Git, curl, Clang 16+ and a suitable linker/SDK, plus a user-owned npm global bin directory already on PATH. The compiler download is about 128–145 MB. See the [installer guide](npm-slay/README.md) for the full prerequisites, immutable installer reference, platform-specific notes and uninstall (`npm uninstall -g @thunderkhan/slay`).

### Alternative: build the standalone executable from source

Install [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26) and Clang 16 or newer. The verified Linux development build uses Clang 19. There is no official binary or npm release yet.

Clone the repository and select the exact application revision covered by this README:

```sh
git clone https://github.com/ThunderKhan/slay.git
cd slay
git checkout --detach 57a1b92db217defad6b85bb2efaf85bf829ea79a
blood pkg fetch
git diff --exit-code -- package.lock
```

**Linux / macOS**

```sh
blood build --frozen --release -o ./slay
./slay --version
./slay -p
```

**Windows (PowerShell)**

```powershell
blood build --frozen --release -o slay.exe
.\slay.exe --version
.\slay.exe -p
```

### 2. Find disposable folders

Try a small generated fixture first. These commands print candidate metadata without changing it. If you built the standalone executable instead of installing via npx, use `./slay` on POSIX or `.\slay.exe` on Windows wherever the examples say `slay`.

**Linux / macOS**

```sh
demo=$(mktemp -d)
mkdir -p "$demo/alpha/node_modules" "$demo/beta/node_modules"
printf 'disposable fixture\n' > "$demo/alpha/node_modules/fixture.txt"
slay -d "$demo" -t node_modules --json --include-sensitive
```

**Windows (PowerShell)**

```powershell
$demo = Join-Path $env:TEMP ("slay-demo-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path "$demo\alpha\node_modules" -Force | Out-Null
slay -d $demo -t node_modules --json --include-sensitive
```

The fixture uses `--include-sensitive` so the demo's temporary location does not hide its results. On a real scan, leave that option off unless you have reviewed the risks. Start with a specific project directory instead of a home directory or disk root.

### 3. Review before cleanup

On Linux, launch the terminal in dry-run mode on the same fixture:

```sh
slay -d "$demo" -t node_modules --include-sensitive --dry-run
```

| Key | Action |
|---|---|
| ↑ / ↓, `j` / `k`, Home / End | Navigate results |
| `/` | Filter by a [case-insensitive pattern](tests/terminal/search.md) |
| `l` / `o` | View details / open parent folder |
| `t`, Space, `v`, `a` | Multi-select, toggle, select a range, toggle all |
| Enter | Review the selected paths |
| `n` / `y` | Cancel / confirm the operation on screen |
| `h` / `?` / `e` | Session options / help / errors |
| `q` | Quit |

A non-interactive Linux dry run uses the same guarded preview:

```sh
slay -d "$demo" -t node_modules --include-sensitive -D -y --dry-run
```

Keep `--dry-run` when testing. Removing it from that batch command authorizes permanent deletion. For the older 720ff8f source preview, macOS and Windows remain scan-only; the npx build supports only the scoped local-workspace cleanup described below.

[All targets, configuration, filters and API options →](docs/contract.md)

## How Slay works

<p align="center">
  <img src="docs/assets/slay-guard-flow.svg" alt="Target discovery, read-only inspection, authorization and guarded Linux removal" width="100%">
</p>

**Discovery.** Slay reads the chosen scope, skipping ordinary directory links and reserved private recovery names. A matching folder name identifies a candidate, not permission to delete one. Scan and measurement do not mutate candidates.

**Authorization.** The terminal displays the requested paths before accepting a new confirmation. Batch removal requires explicit target names; machine-mode batches require `-y`. Dry-run remains non-mutating. SLAY checks identities and refuses changes it observes. Do not run cleanup while another process can change the target.

**Guarded removal (Linux).** Before cleanup, Slay checks identity, ancestors, mount boundaries and the preflight directory manifest. It moves entries through unique private staging names without replacing existing objects. A failed operation can leave a partially cleaned tree or a recovery directory; see [recovery and safety limits](#safety-and-limits).

**Practical removal (macOS / Windows).** The verified runtime checks the selected path before removing it in place. Use only your own idle local workspace; Windows requires a fixed local NTFS volume. A failed cleanup may already have removed some entries. It cannot promise rollback or protection from changes between the final check and removal. [Read the exact contract](docs/12_PRACTICAL_REMOVAL_CONTRACT.md).

**Programmable access.** Aggregate JSON, JSON streams and the terminal share the Blood core. The small TypeScript adapter preserves the npkill Observable API and delegates native filesystem operations to a trusted executable. Injected read services never authorize live removal. From the repository root, with Linux `./slay` built:

```sh
(cd adapter && npm ci --ignore-scripts && SLAY_BIN="$PWD/../slay" npm test)
```

See the [adapter contract](adapter/index.ts), [compatibility evidence](docs/evidence/T013-ADAPTER-SERVICES.md) and [package install rehearsal](https://github.com/ThunderKhan/slay/pull/18). Only use a verified native executable at an absolute `SLAY_BIN` path.

## Platform support

| Capability | Linux x86-64 | macOS arm64 | Windows x86-64 |
|---|---|---|---|
| Native CLI and read-only scan | Verified | Verified | Verified |
| Interactive terminal | PTY regression suite | Native PTY smoke | Real-console fixture checks |
| Node adapter read-only access | Verified | Verified | Verified |
| Native removal | Staged guard | Trusted idle local workspace | Trusted idle workspace, fixed local NTFS |
| Clean install / uninstall | Verified rehearsal | Verified rehearsal | Verified rehearsal |

These results apply to native source `57a1b92`, not every build or filesystem. All nine native CI, distribution and shell-completion jobs passed for that revision. See the [checks, exact executable hashes and fixture limitations](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md#3-exact-native-distribution-and-revised-acceptance). The npx installer builds locally, checks the installed package, and verifies the native version with its own tests. The older 720ff8f source-preview launcher remains read-only on macOS and Windows.

## Measured evidence

Read-only, startup-inclusive CLI completion times on generated Linux projects, using SLAY `57a1b92` and [npkill `ca908483`](https://github.com/voidcosmos/npkill/tree/ca908483869c51ccf81dcde05a717c165b053785). Each full-stat condition below has 20 matched pairs; the two studies used separate hosts and their timings are not pooled.

| Full-stat condition | SLAY median | npkill median |
|---|---:|---:|
| 64 projects, warm repeat | 4.48 ms | 231.49 ms |
| 256 projects, warm repeat | 25.36 ms | 314.78 ms |
| 64 projects, fresh-mounted ext4 fixture | 24.41 ms | 277.58 ms |
| 256 projects, fresh-mounted ext4 fixture | 178.25 ms | 393.85 ms |

Across both studies, all 103,680 candidate observations matched in 800 process invocations. At 256 projects on the fresh mount, SLAY's 95th percentile was **slower** (615.62 vs 405.32 ms). These native executable timings exclude Node launcher startup and digest verification. They measure scan completion, not deletion, and a fresh-mounted filesystem is not a physically cold drive. [Method, raw observations, uncertainty and limitations](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md).

## Safety and limits

- Successful deletion is permanent. There is no trash or recycle-bin guarantee. Do not test it on personal data, a checkout, a home directory or a system root.
- Displayed size estimates allocated blocks, not the guaranteed bytes eventually freed. Hard-linked names may share blocks; unknown metrics are not zero.
- The guard rejects uncertain identities and reserves recovery names matching `.slay-<32 hex digits>`. Ordinary discovery skips those names even with `--no-ignore-default`; guarded cleanup refuses a target containing one.
- After a staged Linux interruption, inspect any preserved staging directory and its `item` or `pending` entries manually. Never assume the original name still contains the same folder and never retry blindly.

The Linux safety model assumes a trusted account and private staging, not defense against adversarial processes with the same privileges. On macOS and Windows, do not use live cleanup on shared, active, system or network paths. Removal is permanent and can be partial; no staged recovery is promised. See [supported paths and refusal rules](docs/12_PRACTICAL_REMOVAL_CONTRACT.md).

## Documentation and attribution

- [Product requirements](docs/02_PRD.md) · [Technical architecture](docs/10_ARCHITECTURE_DECISION.md) · [Terminal interaction](docs/05_UI_UX.md)
- [Compatibility contract](docs/contract.md) · [Pinned upstream reference](docs/REFERENCE.md) · [Implementation and state](STATE.md)
- [Engineering principles](ENGINEERING.md) · [Agent guidance](AGENTS.md) · [Original artwork and screenshot provenance](docs/assets/README.md)

Slay code is [MIT licensed](LICENSE). Upstream npkill attribution is preserved in [NOTICE](docs/NOTICE.md). The native CLI is implemented in Blood, with the applicable Blood and Unicode notices included by draft distribution tooling. The katana mark, wordmark, badges and explanatory graphic are original Slay assets; the pictured terminal is real fixture output.
