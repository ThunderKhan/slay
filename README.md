<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/slay-wordmark-dark.svg">
    <img src="docs/assets/slay-wordmark.svg" alt="SLAY" width="342" height="90">
  </picture>
</p>

<p align="center"><strong>Find what takes up space. Keep what matters.</strong></p>
<p align="center">A native, open-source developer cleanup tool written in Blood.</p>

<p align="center">
  <a href="package.blood"><img alt="Built with Blood" src="docs/assets/badge-blood.svg"></a>
  <a href="docs/05_UI_UX.md"><img alt="CLI and terminal interface" src="docs/assets/badge-terminal.svg"></a>
  <a href="adapter/package.json"><img alt="Node compatibility adapter" src="docs/assets/badge-node.svg"></a>
  <a href="LICENSE"><img alt="MIT license" src="docs/assets/badge-license.svg"></a>
</p>

<p align="center">
  <a href="https://slay-cli.vercel.app/">Website</a> · <a href="#quick-start">Quick start</a> · <a href="#measured-evidence">Benchmarks</a> · <a href="#platform-support">Platforms</a> · <a href="CONTRIBUTING.md">Contribute</a>
</p>

<p align="center">
  <img src="docs/assets/slay-terminal-rounded.svg" alt="SLAY's native terminal showing development folders, sizes, modification ages and selected dry-run results" width="100%">
</p>

<p align="center"><sub>Actual terminal output on disposable projects in dry-run mode. <a href="docs/TERMINAL_THEME.md#the-katana-browser">Explore the terminal</a> · <a href="docs/assets/README.md#current-katana-captures">Capture provenance</a></sub></p>

## What is SLAY?

Old dependencies, virtual environments, build artifacts and caches can consume space long after you stop working on a project. SLAY finds them and shows how much disk space they use, when they were last modified, and which folders you've selected for review.

- **Find** — scan 20 built-in ecosystem profiles or specify your own target folders.
- **Review** — inspect paths, sizes and modification ages in an interactive terminal.
- **Reclaim** — dry-run a cleanup, then explicitly approve the folders you want removed.
- **Automate** — use structured JSON, JSON streams or the typed Node compatibility adapter.

SLAY is an original native implementation of the [npkill](https://github.com/voidcosmos/npkill) workflow, built in [Blood](https://github.com/anomalyco/blood).

## Quick start

Check the [installation requirements](npm-slay/README.md), then run:

```sh
npx ThunderKhan/slay install
```

Once installed, launch SLAY from a terminal. For your first run, try a disposable directory and keep dry-run enabled:

```sh
slay --directory "./sandbox" --dry-run
```

Replace `./sandbox` with a disposable test directory. Press `q` to exit.

The installer builds the native runtime locally from GitHub. It is a **source preview**, not an official binary release or an npm registry package. It requires Node/npm and a build toolchain; the standalone executable does not require Node. The [installation guide](npm-slay/README.md) covers prerequisites, pinned source, PATH and uninstall. To build directly with Blood, see [contributor setup](CONTRIBUTING.md#development-setup).

### Everyday commands

| Command | What it does |
| --- | --- |
| `slay` | Opens the interactive browser in the current directory |
| `slay --dry-run` | Reviews cleanup without deleting anything |
| `slay --directory "./sandbox" --json --dry-run` | Prints structured candidate data for a disposable directory |
| `slay --profiles` | Lists built-in search profiles |
| `slay --help` | Shows available options and controls |

Move with the arrow keys, filter with `/`, toggle a result with Space and review selected paths with Enter. See the [terminal guide](docs/TERMINAL_THEME.md#the-katana-browser) and [CLI contract](docs/contract.md) for more controls, targets, filters and automation options.

## Measured evidence

SLAY and npkill were compared on the same generated Linux project trees. Each row contains the median of 20 matched pairs, measuring native scan completion including startup.

| Workload | SLAY | npkill |
| --- | ---: | ---: |
| 64 projects, warm repeat | **4.48 ms** | 231.49 ms |
| 256 projects, warm repeat | **25.36 ms** | 314.78 ms |
| 64 projects, fresh-mounted ext4 | **24.41 ms** | 277.58 ms |
| 256 projects, fresh-mounted ext4 | **178.25 ms** | 393.85 ms |

Across two separately measured studies, all 103,680 candidate observations matched in 800 process invocations. The tested versions were SLAY `57a1b92` and npkill `ca908483`.

These are native executable timings, not Node-launcher or deletion timings. A fresh mount does not represent a physically cold drive; at 256 projects on the fresh mount, SLAY's 95th percentile was slower (615.62 vs 405.32 ms). [Full methodology, exact revisions, measurements and limitations](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md).

## Platform support

| Platform | Scan, terminal and installation | Removal model |
| --- | --- | --- |
| Linux x86-64 | Verified | Guarded, staged cleanup |
| macOS arm64 | Verified | Trusted, idle local workspace |
| Windows x86-64 | Verified | Trusted, idle workspace on fixed local NTFS |

Verification applies to the tested native runtime `57a1b92`. Other platform, architecture and filesystem combinations are not covered. The [acceptance report](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md#3-exact-native-distribution-and-revised-acceptance) records the native tests and limits.

The older [pinned source preview](docs/PREVIEW_INSTALL.md) supports removal only on Linux; the current GitHub installer uses the newer native runtime.

## Safety and limits

Discovery and dry runs do not remove files. Live cleanup requires explicit authorization and is permanent: there is no recycle-bin guarantee. Use only your own trusted, idle local workspaces, never system roots or active, shared or network folders.

Linux uses private staging and identity checks. macOS and Windows remove validated paths in place; concurrent changes or a failed operation can result in partial loss, with no guaranteed rollback. Disk usage is an estimate, not a promise of reclaimed bytes.

Read the [native cleanup contract](docs/12_PRACTICAL_REMOVAL_CONTRACT.md) before live removal. Report unexpected mutation or vulnerabilities through our [security policy](SECURITY.md).

## Documentation

| Resource | Details |
| --- | --- |
| [Installation](npm-slay/README.md) | Requirements, pinned source, PATH and uninstall |
| [Terminal and CLI](docs/TERMINAL_THEME.md) | Controls, search and keyboard interaction |
| [Architecture](docs/10_ARCHITECTURE_DECISION.md) | Native Blood core and design decisions |
| [Node adapter](adapter/index.ts) | Typed Observable compatibility API |
| [Documentation index](docs/01_INDEX.md) | Requirements, verification, contracts and implementation |
| [Contributing](CONTRIBUTING.md) | Setup, testing and pull request workflow |

## Contributing

Bug reports, targeted improvements and documentation contributions are welcome. Start with the [contribution guide](CONTRIBUTING.md). For sensitive filesystem issues, use [private security reporting](SECURITY.md).

## License

SLAY is licensed under the [MIT license](LICENSE). See [third-party attribution](docs/NOTICE.md) and [artwork provenance](docs/assets/README.md).
