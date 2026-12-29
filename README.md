# slay

A developer disk cleaner written in [Blood](https://github.com/anomalyco/blood). Slay targets the behavior of [npkill](https://github.com/voidcosmos/npkill). Full parity and release verification are still in progress.

## Build from source

Install Blood 0.0.26 and Clang 16 or newer. Run these from the repository root on Linux.

```sh
blood pkg fetch
blood check --frozen
blood test --frozen
blood build --frozen -o ./slay
./slay -p
./slay -d ~/Projects --json --no-stats
./slay -d ~/Projects -t node_modules -D -y --dry-run
```

The last command simulates an unattended batch. **Removing --dry-run makes it permanent.** A matching directory can contain valuable work. Review the full path, root and target names first. Size estimates count allocated file blocks when available (otherwise file length), plus 4 KiB per nested directory. Symlinks are skipped; hard links count once per name, so deleting a folder may free less space than shown.

## Browse

Run Slay in a terminal. Use j/k or arrows to move, / to filter, l for details and o to open the parent. Use t for multi-select, Space to toggle, v for a range and Enter to review. Review the listed paths before confirming. Use n to cancel. Press h or Left for session options, ? for the guide, e for session errors, and q to quit. Changing the scan scope clears the old selection. Completed rows stay visible but cannot be removed again without a fresh scan.

## Compatibility and recovery

- Linux supports staged removal. Native macOS and Windows removal is disabled. Do not assume a successful read-only build proves deletion support.
- Automatic settings use .npkillrc. For destructive batches, explicitly pass -d if the configuration sets a root. Sensitive results are hidden unless requested.
- Removal can fail partway through. If Slay reports a recovery folder, inspect its item and pending entries before moving anything. A new folder may already exist at the old path. Do not overwrite it or rerun cleanup blindly.
- The [Node adapter](adapter/index.ts) uses RxJS and a separate native process. Set SLAY_BIN to the absolute executable path. Only use a trusted build.

[Documentation](docs/01_INDEX.md) · [Compatibility contract](docs/contract.md) · [Tickets](docs/11_IMPLEMENTATION_PLAN.md) · [State](STATE.md) · [Engineering](ENGINEERING.md) · [MIT](LICENSE) · [Attribution](docs/NOTICE.md)
