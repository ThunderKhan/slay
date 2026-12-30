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
  <img src="docs/assets/slay-terminal-rounded.svg" alt="SLAY terminal showing five development folders, their sizes and last activity, one selected result and an active dry run" width="100%">
</p>

<p align="center"><em>Real terminal output from a dry run on five disposable projects, 120 × 40 characters. <a href="docs/TERMINAL_THEME.md#the-katana-browser">Compact view and controls</a> · <a href="docs/assets/README.md#current-katana-captures">Capture provenance</a>.</em></p>

## What is Slay?

Development dependencies, virtual environments, build artifacts and caches can accumulate long after you stop working on a project. Slay finds them, measures their disk allocation and last activity, and gives you one place to decide what to keep.

It is an original native implementation of the [npkill](https://github.com/voidcosmos/npkill) workflow, built in [Blood](https://github.com/anomalyco/blood). The standalone executable does not require Node.js.

- **Find** — discover folders using 20 built-in ecosystem profiles, custom target names, marker rules and exclusions.
- **Review** — filter results, look at project activity, inspect sensitive paths, and select the exact folders to review.
- **Reclaim** — preview a cleanup first. On Linux, explicitly approve guarded removal; an unverified target is refused.
- **Automate** — consume versioned JSON or newline-delimited results, or use the typed RxJS-compatible Node adapter.

**Status:** this is the [integration candidate, draft PR #28](https://github.com/ThunderKhan/slay/pull/28), not a published release. Linux supports guarded cleanup; macOS and Windows support read-only discovery and refuse native removal. See [platform support](#platform-support) before attempting removal.

## Quick start

### 1. Build from source

Install [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26) and Clang 16 or newer. The verified Linux development build uses Clang 19. There is no official binary or npm release yet.

Clone the candidate and select the exact application revision covered by this README:

```sh
git clone --branch edith/slay-integration https://github.com/ThunderKhan/slay.git
cd slay
git checkout --detach db56fdbc991aa85445a0b4049c670cead0a8b240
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

Try a small generated fixture first. These commands print candidate metadata without changing it.

**Linux / macOS**

```sh
demo=$(mktemp -d)
mkdir -p "$demo/alpha/node_modules" "$demo/beta/node_modules"
printf 'disposable fixture\n' > "$demo/alpha/node_modules/fixture.txt"
./slay -d "$demo" -t node_modules --json --include-sensitive
```

**Windows (PowerShell)**

```powershell
$demo = Join-Path $env:TEMP ("slay-demo-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path "$demo\alpha\node_modules" -Force | Out-Null
.\slay.exe -d $demo -t node_modules --json --include-sensitive
```

The fixture uses `--include-sensitive` so the demo's temporary location does not hide its results. On a real scan, leave that option off unless you have reviewed the risks. Start with a specific project directory instead of a home directory or disk root.

### 3. Review before cleanup

On Linux, launch the terminal in dry-run mode on the same fixture:

```sh
./slay -d "$demo" -t node_modules --include-sensitive --dry-run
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
./slay -d "$demo" -t node_modules --include-sensitive -D -y --dry-run
```

Keep `--dry-run` when testing. Removing it from that batch command authorizes permanent deletion. Native macOS and Windows deletion (including CLI removal previews) is currently refused; use the read-only JSON scan instead.

[All targets, configuration, filters and API options →](docs/contract.md)

## How Slay works

<p align="center">
  <img src="docs/assets/slay-guard-flow.svg" alt="Target discovery, read-only inspection, authorization and guarded Linux removal" width="100%">
</p>

**Discovery.** Slay reads the chosen scope, skipping ordinary directory links and reserved private recovery names. A matching folder name identifies a candidate, not permission to delete one. Scan and measurement do not mutate candidates.

**Authorization.** The terminal displays the requested paths before accepting a new confirmation. Batch removal requires explicit target names; machine-mode batches require `-y`. Dry-run remains non-mutating. Selection uses scan identities, so approval does not transfer to a replacement folder at the same path.

**Guarded removal (Linux).** Before cleanup, Slay checks identity, ancestors, mount boundaries and the preflight directory manifest. It moves entries through unique private staging names without replacing existing objects. A failed operation can leave a partially cleaned tree or a recovery directory; see [recovery and safety limits](#safety-and-limits).

**Programmable access.** Aggregate JSON, JSON streams and the terminal share the Blood core. The small TypeScript adapter preserves the npkill Observable API and delegates native filesystem operations to a trusted executable. Injected read services never authorize live removal. From the repository root, with Linux `./slay` built:

```sh
(cd adapter && npm ci --ignore-scripts && SLAY_BIN="$PWD/../slay" npm test)
```

See the [adapter contract](adapter/index.ts), [compatibility evidence](docs/evidence/T013-ADAPTER-SERVICES.md) and [package install rehearsal](https://github.com/ThunderKhan/slay/pull/18). Only use a verified native executable at an absolute `SLAY_BIN` path.

## Platform support

| Capability | Linux x86-64 | macOS arm64 | Windows x86-64 |
|---|---|---|---|
| Native CLI and read-only scan | Verified | Verified on prior snapshots | Verified |
| Interactive terminal | PTY regression suite | Prior PTY smoke | Real-console fixture checks |
| Node adapter read-only access | Verified | Verified on prior snapshots | Verified |
| Native removal | Guarded disposable fixtures | **Disabled** | **Disabled** |
| Clean install / uninstall | Verified rehearsal | Verified on prior snapshots | Verified rehearsal |

For the pinned application revision [`db56fdb`](https://github.com/ThunderKhan/slay/tree/db56fdbc991aa85445a0b4049c670cead0a8b240), the Linux, Windows and reference jobs passed in [Slay CI](https://github.com/ThunderKhan/slay/actions/runs/52842203655); Linux and Windows clean installs passed in the [distribution rehearsal](https://github.com/ThunderKhan/slay/actions/runs/52842203622). The matching macOS jobs were still queued when this README was prepared. Earlier native macOS discovery and installer evidence is retained in the [integration ledger](docs/evidence/T013.md).

Refusal tests on Windows demonstrate nonmutation, not deletion support. Narrow [Windows handle and recovery research](https://github.com/ThunderKhan/slay/actions/runs/52839769010) and [macOS recovery inspection](https://github.com/ThunderKhan/slay/actions/runs/52839510167) are separate experimental proofs, not product removers. No installer or registry package has been published.

## Measured evidence

Observed completion-time medians on 64 generated candidate folders, comparing Slay with [npkill `ca908483`](https://github.com/voidcosmos/npkill/tree/ca908483869c51ccf81dcde05a717c165b053785). Both implementations ran on the same hosted Linux runner (four logical CPUs, Intel Xeon 6973P-C; reference Node v24.22.3). The benchmark verified candidate paths, allocation, age and risk flags before accepting timings.

| Same workload | Slay first-touch / warm | npkill first-touch / warm |
|---|---:|---:|
| Discovery only | **2.55 / 2.16 ms** | 198.97 / 197.83 ms |
| Discovery + size + age | **3.14 / 2.75 ms** | 233.99 / 225.51 ms |

All 4,096 candidate observations across 64 process runs matched independent expectations. The measured earlier Slay binary was 1,469,616 bytes. Each mode used eight first-touch and eight warm-repeat samples. Full-stat first-touch times ranged from 2.92–186.39 ms for Slay and 211.83–503.73 ms for npkill.

[Benchmark fixture and every raw observation](https://github.com/ThunderKhan/slay/actions/runs/52529739822/artifacts/18148291730) · [original distribution run](https://github.com/ThunderKhan/slay/actions/runs/52529739822) · [tested revision `ff7cf5d`](https://github.com/ThunderKhan/slay/tree/ff7cf5d50984ee19bc44019cd066ba2767f570b5)

This includes process startup and measures one synthetic workload, not general performance or the final candidate's binary size. First-touch is not an evicted cold cache. GNU time peak RSS is not total concurrent process-tree memory. Controlled cold-cache testing, complete platform parity and release approval remain open.

For developers, the [verification plan](docs/06_VERIFICATION.md), [case-by-case evidence](docs/evidence/T013.md) and [release blockers](docs/evidence/T013_ACCEPTANCE_REVIEW.md#release-blockers) explain how to reproduce checks and which guarantees are still missing.

## Safety and limits

- Successful Linux deletion is permanent. There is no trash or recycle-bin guarantee. Do not test it on personal data, a checkout, a home directory or a system root.
- Displayed size estimates allocated blocks, not the guaranteed bytes eventually freed. Hard-linked names may share blocks; unknown metrics are not zero.
- The guard rejects uncertain identities and reserves recovery names matching `.slay-<32 hex digits>`. Ordinary discovery skips those names even with `--no-ignore-default`; guarded cleanup refuses a target containing one.
- After an interruption, inspect the preserved staging directory and its `item` or `pending` entries manually. Never assume the original name still contains the same folder and never retry blindly.

The Linux safety model assumes a trusted account and private staging, not defense against adversarial processes with the same privileges. The native removal behavior on arbitrary Windows and macOS trees, including interruptions and link aliases, is still unproved and disabled. See the [removal boundary](docs/tickets/T009_REMOVAL.md).

## Documentation and attribution

- [Product requirements](docs/02_PRD.md) · [Technical architecture](docs/10_ARCHITECTURE_DECISION.md) · [Terminal interaction](docs/05_UI_UX.md)
- [Compatibility contract](docs/contract.md) · [Pinned upstream reference](docs/REFERENCE.md) · [Implementation and state](STATE.md)
- [Engineering principles](ENGINEERING.md) · [Agent guidance](AGENTS.md) · [Original artwork and screenshot provenance](docs/assets/README.md)

Slay code is [MIT licensed](LICENSE). Upstream npkill attribution is preserved in [NOTICE](docs/NOTICE.md). The native CLI is implemented in Blood, with the applicable Blood and Unicode notices included by draft distribution tooling. The katana mark, wordmark, badges and explanatory graphic are original Slay assets; the pictured terminal is real fixture output.
