<p align="center">
  <img src="docs/assets/slay-wordmark.svg" alt="SLAY" width="268" height="80">
</p>

<p align="center"><strong>Find the folders eating your disk. Reclaim space on your terms.</strong></p>
<p align="center">A native developer cleanup CLI written in Blood.</p>

<p align="center">
  <a href="package.blood"><img alt="Blood 0.0.26" src="docs/assets/badge-blood.svg"></a>
  <a href="docs/05_UI_UX.md"><img alt="CLI and terminal interface" src="docs/assets/badge-terminal.svg"></a>
  <a href="adapter/package.json"><img alt="Node and RxJS compatibility adapter" src="docs/assets/badge-node.svg"></a>
  <a href="LICENSE"><img alt="MIT license" src="docs/assets/badge-license.svg"></a>
  <a href="STATE.md"><img alt="In development" src="docs/assets/badge-state.svg"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#how-slay-works">Architecture</a> · <a href="#measured-evidence">Results</a> · <a href="#platform-support">Platforms</a> · <a href="docs/01_INDEX.md">Documentation</a>
</p>

<p align="center">
  <img src="docs/assets/slay-katana-pty.png" alt="Slay’s actual dry-run terminal: a dotted katana and crimson drops above five generated candidates, with visible selection and keyboard controls" width="100%">
</p>

<p align="center"><em>Actual Linux terminal, 120 columns × 40 rows, on a disposable fixture. <a href="docs/TERMINAL_THEME.md#the-katana-browser">See the compact layout</a> or <a href="docs/assets/README.md#current-katana-captures">reproduce the capture</a>. No personal files are shown.</em></p>

## What is Slay?

Slay finds development folders that can accumulate across projects: `node_modules`, virtual environments, build outputs and other caches. It implements a native [Blood](https://github.com/anomalyco/blood) core targeting the behavior of [npkill](https://github.com/voidcosmos/npkill), with a small TypeScript adapter for the upstream RxJS-style public API. The standalone CLI does not depend on Node.js.

**Finding a folder is not permission to remove it.** A matching name can contain valuable work. Slay separates discovery and measurement from removal authorization, and keeps unsupported native removal disabled.

- **Profile-aware discovery** — inspect project roots, built-in ecosystem profiles, custom targets, marker rules and exclusions without changing the files.
- **Terminal review** — inspect allocated size, newest project activity and sensitive paths, search results, select multiple folders and review the exact requested paths.
- **Machine-readable output** — versioned JSON and newline-delimited JSON for scripts; a separate typed Node consumer adapter for programmatic access.
- **Guarded cleanup** — dry-run first; Linux uses retained identity/ancestry checks and no-overwrite private staging. A mismatch can leave a recovery folder rather than silently delete a replacement.

**Project status:** this README describes the [integration candidate (draft PR #28)](https://github.com/ThunderKhan/slay/pull/28), not a release. It brings together the new terminal, adapter changes, installer rehearsal and recovery protections. [Main at `71fd8dd`](https://github.com/ThunderKhan/slay/tree/71fd8ddde1ed55e000d5f15ff0915406f2fbaf35) contains T000–T012; the candidate is separate. See [the handoff](STATE.md) and [what is still unverified](docs/evidence/T013_ACCEPTANCE_REVIEW.md#release-blockers).

## Quick start

Install the pinned [Blood 0.0.26 compiler](https://github.com/anomalyco/blood/releases/tag/v0.0.26) and Clang 16 or newer. Clang 19 was used for the verified Linux development build. This is a source-build project; there is no published binary or npm package yet.

```sh
git clone --branch edith/slay-integration https://github.com/ThunderKhan/slay.git
cd slay
# Record the candidate revision you are testing.
git rev-parse HEAD
blood pkg fetch
git diff --exit-code -- package.lock
```

### 1. Build and check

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

The macOS and Windows binaries support verified read-only discovery. Native removal remains disabled; use the JSON commands below when exercising those platforms.

### 2. Scan a disposable project first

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

These commands discover candidates and return JSON; they do not delete them. `--include-sensitive` lets a read-only test under a system temporary directory display its candidate rather than silently filtering it. Once you understand the results, choose a specific project-scan directory yourself.

### 3. Explore the terminal or preview a batch

On Linux, launch the interactive review screen using the same disposable directory:

```sh
./slay -d "$demo" -t node_modules --dry-run
```

| Key | Action |
| --- | --- |
| Arrows / `j` `k`, Home / End | Move between results |
| `/` | Filter by a case-insensitive pattern ([syntax and limits](tests/terminal/search.md)) |
| `l` / `o` | Details / open parent folder |
| `t`, Space, `v`, `a` | Multi-select, toggle a row, range, toggle all |
| Enter | Review selected paths |
| `n` / `y` | Cancel / confirm the displayed operation |
| `h` / `?` / `e` | Session options / help / error log |
| `q` | Exit |

For a non-interactive **Linux-only dry-run** on the same generated fixture:

```sh
./slay -d "$demo" -t node_modules -D -y --dry-run
```

Keep `--dry-run` when exploring a new scan. Removing it from a batch command authorizes permanent removal. Do not run destructive tests on a real checkout, home directory or system root.

[Compatibility flags, configuration and public API →](docs/contract.md)

## How Slay works

<p align="center">
  <img src="docs/assets/slay-guard-flow.svg" alt="Slay resolves targets, inspects read-only candidates, asks for explicit authorization and permits guarded Linux removal only after safety checks" width="100%">
</p>

**Discovery and measurement.** Target profiles and exclusions narrow the requested root. The walker does not descend through ordinary directory links. Size estimates count allocated file blocks when available, with a 4 KiB allowance per nested directory. Hard links count once per name, so the space actually recovered can be lower. Unknown measurements are distinct from zero.

**Review and output.** The terminal, aggregate JSON, streaming JSON and Node adapter use the same Blood implementation. Selection tracks identities; it does not authorize a later occupant of a reused path. Changing the scan scope clears the old selection. Completed terminal rows remain visible but cannot be removed again without a fresh scan.

**Removal and recovery.** The Linux guard checks the scan identity, ancestor chain, mount and preflight manifest. Entries move into private no-overwrite staging before deletion. Failures can leave partial cleanup or a preserved recovery directory; inspect its `item` and `pending` entries, and never overwrite a new folder at its original name or retry blindly. An outcome is not a filesystem snapshot or a same-privilege adversary guarantee. Slay reserves recovery names of the form `.slay-<32 hex digits>`: ordinary scans ignore them even with `--no-ignore-default`, and guarded removal refuses a target containing one. Inspect recovery data manually instead of asking Slay to clear it.

**Compatibility adapter.** The [small Node package](adapter/index.ts) maps the Observable API to a trusted native subprocess; it is not the cleanup engine. With the native executable built in the repository root, on Linux run:

```sh
(cd adapter && npm ci --ignore-scripts && SLAY_BIN="$PWD/../slay" npm test)
```

For packaged-consumer setup, see the [distribution rehearsal draft](https://github.com/ThunderKhan/slay/pull/18). Only use a verified native executable at the absolute `SLAY_BIN` path.

## Platform support

Evidence is from the specified integration and distribution snapshots, not every historical main checkout or every filesystem.

| Capability | Linux x86-64 | macOS arm64 | Windows x86-64 |
| --- | --- | --- | --- |
| Native build and read-only CLI discovery | Verified | Verified | Verified |
| Terminal UI | PTY regression suite | Baseline PTY smoke | Real-console acceptance in research; not yet claimed |
| Node adapter read-only consumer | Verified | Verified | Verified |
| Native permanent removal | Guarded Linux fixtures | **Disabled** | **Disabled** |
| Local package rehearsal | Draft CI passed | Draft CI passed | Draft CI passed |

The macOS and Windows refusal tests demonstrate that unsupported removal does not mutate the fixture. Separate research into native handle-based removal is **not** part of the production removal path.

## Measured evidence

The [T013 integration CI](https://github.com/ThunderKhan/slay/actions/runs/52529046850) passed on `e51d6f8`, including Linux regressions, native macOS/Windows checks, and pinned-reference comparisons. The profile matrix exercises all 69 frozen rules across 20 built-in profiles. See [individual test cases and remaining differences](docs/evidence/T013.md).

The [T014 distribution rehearsal](https://github.com/ThunderKhan/slay/actions/runs/52529739822) passed clean archive install, integrity checks, version, native scan, typed adapter consumer and uninstall on all three hosts. Its tested revision is [`ff7cf5d`](https://github.com/ThunderKhan/slay/tree/ff7cf5d50984ee19bc44019cd066ba2767f570b5), not a tagged release. The [standard Slay CI](https://github.com/ThunderKhan/slay/actions/runs/52529739784) also passed for that tree.

### Equivalent-workload benchmark

The following are observed completion-time medians on 64 synthetic candidate folders on a hosted Linux runner (four logical CPUs, Intel Xeon 6973P-C). Both tools' candidate paths, allocated size, age and risk flags were checked against the same expectations before timing was reported. Each mode had eight first-touch and eight warm-repeat samples for each tool. The reference was pinned to [npkill `ca908483`](https://github.com/voidcosmos/npkill/tree/ca908483869c51ccf81dcde05a717c165b053785), with Node v24.22.3.

| Workload | Slay first-touch / warm | npkill first-touch / warm |
| --- | ---: | ---: |
| Discovery only | 2.55 / 2.16 ms | 198.97 / 197.83 ms |
| Discovery + size + age | 3.14 / 2.75 ms | 233.99 / 225.51 ms |

Across both modes, all **4,096 candidate observations** from 64 measured process runs matched the independent expected output.

The measured binary was 1,469,616 bytes. Full-stat first-touch runs ranged from 2.92 to 186.39 ms for Slay and from 211.83 to 503.73 ms for npkill. The [raw benchmark artifact](https://github.com/ThunderKhan/slay/actions/runs/52529739822/artifacts/18148291730) retains every observation, first-result timing, completion time, GNU time peak RSS, hardware, binary digest and exact source revision. Its SHA-256 is `18b90e0cae065d1fcffc7b73e34c0d2c9bc6423ea88c21ae75f8a90b23d4a1d9`.

This fixture includes process startup, does not represent all workloads, and does not establish a general speedup. **First-touch is not an evicted OS cold cache.** GNU time peak RSS is not simultaneous process-tree memory. Genuine cold-cache tests on a dedicated machine, full platform parity and release approval remain separate gates.

## Safety and limits

- Keep a separate disposable test fixture; do not test deletion on personal files. A dependency folder name or large size does not prove the data is disposable.
- Sensitive results are hidden by default. For destructive batches, explicitly provide `-d` when configuration defines a root, and verify every target.
- No trash/recycle-bin guarantee: successful Linux removal is permanent. A failed operation may leave private staging requiring manual inspection.
- Linux safety tests assume a trusted account and private staging, not adversarial processes with the same privileges. macOS and Windows removal stays fail-closed until native containment and recovery are independently established.

[Verification and release requirements](docs/06_VERIFICATION.md) · [Linux removal boundary](docs/tickets/T009_REMOVAL.md)

## FAQ

**Why Blood instead of a wrapper around npkill?** Slay is an original native implementation. Using one Blood core for scanning, terminal output and removal gives a single safety boundary. The optional TypeScript adapter preserves the consumer-facing RxJS workflow.

**Can I install Slay with npm yet?** No official package or binary has been published. The distribution draft verifies local native archives and a private npm adapter tarball, not a registry release.

**Does the displayed size equal space freed?** Not necessarily. Slay estimates allocation and counts hard-linked names; an existing hard link or other filesystem behavior can prevent blocks being reclaimed.

**Can I use it on Windows or macOS?** Read-only native discovery and the Node consumer have passed the listed host tests. Real native removal is disabled on both. Use JSON output rather than assuming complete Windows interactive parity.

**Is Slay a complete drop-in replacement for npkill?** Not yet. The pinned-reference comparisons provide evidence for specific cases; the [compatibility contract](docs/contract.md) and [integration ledger](docs/evidence/T013.md) track unresolved behavior.

## Documentation and attribution

- [Documentation index](docs/01_INDEX.md) · [Product requirements](docs/02_PRD.md) · [Implementation plan and tickets](docs/11_IMPLEMENTATION_PLAN.md)
- [Architecture decision](docs/10_ARCHITECTURE_DECISION.md) · [Technical requirements](docs/04_TRD.md) · [Terminal interaction](docs/05_UI_UX.md)
- [Compatibility contract](docs/contract.md) · [Reference baseline](docs/REFERENCE.md) · [Current state](STATE.md)
- [Engineering principles](ENGINEERING.md) · [Agent guidance](AGENTS.md) · [README asset provenance](docs/assets/README.md)

Slay code is [MIT licensed](LICENSE). It targets the behavior of npkill, with [upstream attribution](docs/NOTICE.md) retained for adapted material. Blood and its applicable third-party and Unicode notices are included in the draft distribution tooling. The README wordmark, badges and explanatory diagram are original Slay artwork; the terminal illustration is derived from real fixture output.
