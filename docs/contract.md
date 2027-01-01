# Compatibility contract v1 · ADR 002 amendment

Reference [npkill source](https://github.com/voidcosmos/npkill/tree/ca908483869c51ccf81dcde05a717c165b053785). This is the reference planning inventory and amended acceptance contract. Exact runtime evidence is tracked in [STATE.md](../STATE.md); the ADR 002 native practical scope is accepted for the exact candidate linked there, with the recorded conditional native fixture limitations and intentional compatibility bounds. Reconcile upstream drift before release and add tickets for uncovered behavior. Preserve the invocation shape under the slay executable. No mandatory scan subcommand.

## T000

Pin ca908483869c51ccf81dcde05a717c165b053785 (package 1.0.0), compiler and fixture manifest v1. Inventory source, tests, help, keys, hidden modes, exported types and active update behavior.

## T001

Default cwd, -d --directory, -f --full, -h --help, ?, -v --version, -e --hide-errors and all combinations in the option registry.

## T002

--config, local then home .npkillrc. Cover rootDir, exclude, sortBy, sizeUnit, includeSensitiveResults, dryRun, defaultProfiles and profiles.

## T003

List -p --profiles, default node, comma combinations, all, user rules and -t --targets overriding profiles.

## T004

Apply -E --exclude, default ignores and --no-ignore-default. Test whole names, ./rooted, nested, **/suffix, absolute, drive and UNC forms, trailing separators and Unix escapes.

## T005

Mirror risk classifications, reasons, default suppression and --include-sensitive.

## T006

--size-unit auto/mb/gb, -s --sort size/path/age, --older-than days, --no-size, --no-age and --no-stats.

## T007

Navigation, details, parent opening, help, status, resize, quit and search per terminal specification.

## T008

Single actions, multi-select, range reversal, select all, clear and filtered batches.

## T009

Single shared guard policy for CLI and library, --dry-run simulation including delay, errors and per-item results. The owner-approved [ADR 002](12_PRACTICAL_REMOVAL_CONTRACT.md) amends the macOS/Windows acceptance model: trusted idle local-workspace permanent cleanup with explicit authorization, no-follow containment, identity/type revalidation and truthful partial failure; no required atomic staging, hostile-concurrency protection or guaranteed recovery on those hosts. Linux retains its stronger staged guard and existing tests. The applicable exact native practical acceptance cases have passed, with conditional fixture limits recorded in STATE and the case ledger; unsupported paths still refuse.

## T010

-D --delete-all requires explicit targets. -y skips confirmation with delete-all. Include text summary, per-folder output and dry-run.

## T011

--json and --json-stream version 1. Preserve result fields, nullable size and projectModificationTime, optional deletion success/error and structured diagnostics.

## T012

Npkill constructor, service overrides, startScan$, stopScan, getSize$, getNewestFile$, delete$, getLogs$, validateRoot, getVersion and all src/index.ts type exports.

## T013

Connect all slices through one entry point. Reconcile reference cases, user documentation and platform results. Verify exact native policy success on all three hosts, including the cases in ADR 002; read-only refusals and the historical strict research probes do not count as practical cleanup support. Unresolved or unaccepted discrepancies still block sign-off; record the intentionally bounded regex, adapter and path/platform subsets.

## T014

Package standalone Blood binaries and compatibility adapter. Document installation, upgrades, usage, warnings and upstream notices. Require exact installed-product success using Linux `required` and Windows/macOS `practical` policies, not a `refused` fallback, and matched final-executable benchmark evidence. Publication is a separate owner decision.

## Profile rule inventory

Source [profiles.md](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/docs/profiles.md). Verify against executable rules in T000. See [notice](NOTICE.md).

| Profile     | Targets                                          | Found when                                                                             |
| ----------- | ------------------------------------------------ | -------------------------------------------------------------------------------------- |
| `node`      | `node_modules`, `.angular`                       | Always                                                                                 |
| `node`      | `.next`, `.nuxt`, `.svelte-kit`, `.parcel-cache` | Next to `package.json`                                                                 |
| `node`      | `.nx`                                            | Next to `nx.json`                                                                      |
| `node`      | `.output`                                        | Contains `nitro.json`                                                                  |
| `node`      | `.vite`                                          | Contains `deps`                                                                        |
| `node`      | `.turbo`                                         | Next to `turbo.json` or `turbo.jsonc`                                                  |
| `node`      | `storybook-static`                               | Next to `package.json` and `.storybook`, contains `index.html` and `iframe.html`       |
| `node`      | `.docusaurus`                                    | Contains `DONT-EDIT-THIS-FOLDER`                                                       |
| `node`      | `coverage`                                       | Contains `coverage-final.json`, `lcov.info` or `clover.xml`                            |
| `python`    | `__pycache__`                                    | Always                                                                                 |
| `python`    | `.pytest_cache`, `.mypy_cache`, `.ruff_cache`    | Contains `CACHEDIR.TAG`                                                                |
| `python`    | `.tox`                                           | Next to `tox.ini`, `tox.toml`, `pyproject.toml` or `setup.cfg`                         |
| `python`    | `.nox`                                           | Next to `noxfile.py`                                                                   |
| `python`    | `.venv`, `venv`, `env`                           | Contains `pyvenv.cfg`                                                                  |
| `java`      | `target`                                         | Next to `pom.xml`                                                                      |
| `java`      | `build`                                          | Next to `build.gradle` or `build.gradle.kts`                                           |
| `java`      | `.gradle`                                        | Next to `settings.gradle`, `settings.gradle.kts`, `build.gradle` or `build.gradle.kts` |
| `android`   | `build`, `.cxx`                                  | Next to `build.gradle` or `build.gradle.kts`                                           |
| `dotnet`    | `obj`                                            | Contains `project.assets.json`                                                         |
| `rust`      | `target`                                         | Next to `Cargo.toml`                                                                   |
| `elixir`    | `_build`, `deps`                                 | Next to `mix.exs`                                                                      |
| `elixir`    | `.elixir_ls`                                     | Always                                                                                 |
| `haskell`   | `dist-newstyle`                                  | Contains `cache`                                                                       |
| `haskell`   | `.stack-work`                                    | Always                                                                                 |
| `scala`     | `target`                                         | Next to `build.sbt` or `build.properties`                                              |
| `scala`     | `.bloop`, `.metals`                              | Next to `build.sbt`                                                                    |
| `cpp`       | `CMakeFiles`                                     | Next to `CMakeCache.txt` or `cmake_install.cmake`                                      |
| `cpp`       | `cmake-build-debug`, `cmake-build-release`       | Contains `CMakeCache.txt`                                                              |
| `unity`     | `Library`                                        | Next to `Assets` and `ProjectSettings`. Unity reimports every asset afterwards         |
| `unreal`    | `Intermediate`, `DerivedDataCache`               | Next to `Config` and `Content`                                                         |
| `godot`     | `.import`, `.godot`                              | Next to `project.godot`. Includes local editor state and export credentials            |
| `clojure`   | `.cpcache`                                       | Next to `deps.edn`                                                                     |
| `elm`       | `elm-stuff`                                      | Next to `elm.json`                                                                     |
| `php`       | `vendor`                                         | Next to `composer.json`, contains `autoload.php`                                       |
| `dart`      | `.dart_tool`, `build`                            | Next to `pubspec.yaml`                                                                 |
| `swift`     | `.build`                                         | Next to `Package.swift`                                                                |
| `zig`       | `.zig-cache`, `zig-cache`, `zig-out`             | Next to `build.zig`                                                                    |
| `terraform` | `.terraform`                                     | Next to `.terraform.lock.hcl`. The selected workspace goes back to `default`           |
