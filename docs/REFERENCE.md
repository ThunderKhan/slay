# T000 · Reference freeze

Blood 0.0.26 (9278c48e), Linux x86-64, Debian 13, Clang 19.1.7 and Node 24.24.0. The Linux Blood release archive matched SHA-256 48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6. Use a clean npkill checkout and Python 3.11+ without optimization.

```sh
git clone https://github.com/voidcosmos/npkill.git ../npkill
git -C ../npkill checkout --detach ca908483869c51ccf81dcde05a717c165b053785
(cd ../npkill && npm ci --ignore-scripts && npm run build)
blood check
blood test
blood build -o /tmp/slay
/tmp/slay --version
python3 tests/foundation/reference.py ../npkill > /tmp/reference.json
diff -u tests/foundation/reference.json /tmp/reference.json
```

The Blood bootstrap only prints its version. The [reference capture](../tests/foundation/reference.json) indexes option groups, executable profile rules, component keys, type exports and upstream test suites including literal test titles. Suite IDs cover dynamic cases. These are inventory entries, not passing Slay tests. The recorded traces check default discovery, exclusions, help, errors, version, profiles and a 110×32 terminal session. Only the fixture prefix and run duration are normalized.

## Observable differences and ownership

- T001.conflict. Profiles plus targets print a diagnostic and exit **0**. Delete-all without targets exits 1. Diagnostics for these cases are on stdout. Preserve exit behavior without allowing mutation. JSON modes conflict. JSON deletion needs -y. Positive age filters conflict with disabled age.
- T002.config. Test explicit, cwd and home resolution despite the shorter help description. T003 uses the compiled rule list including repeated target names with alternate markers.
- T004.scope, T005.risk and T006.stats own scope pruning, sensitive filtering and nullable measurements. Use the [fixture](../tests/foundation/fixture.json) and extend it in isolated copies. Discovery emits candidate ID, path, matched rule and risk. Measurement events attach optional bytes and project time by ID.
- T007.search and T007.interrupt cover slash, text, Backspace, Escape, Enter and Ctrl+C outside the key maps. Include options editing, help, warning, logs and details. T008 owns selection state and emits frozen IDs. T009.guard alone authorizes mutation. T010.text covers noninteractive summaries. T011.format owns versioned JSON objects. T012.methods covers all methods in the contract and emitted Observable lifecycle.
- T013.update. The update service has no active call in the executable source. Do not introduce outbound traffic. T014.install checks packaged entry points separately.

## Platform and adapter decisions

Use a subprocess with framed JSON lines for the Node adapter. Send cancellation on unsubscribe, close streams and reap the child. This avoids a native addon ABI and keeps one removal implementation. Use a private protocol distinct from public JSON v1.

Blood's packaged std.sig exposes std.sys.Tty.raw_mode, std.os.DirFd.open_at_bytes and unlink_at on the POSIX path, plus win_is_symlink_or_junction on Windows. Signature inspection alone cannot establish race safety. At the original T000 freeze, T009 remained blocked for any platform lacking verified handle-relative containment. Native Windows and macOS probes remained open for T013. Linux pseudo-terminal replay exercised npkill only. The later owner-approved [ADR 002](12_PRACTICAL_REMOVAL_CONTRACT.md) amends the macOS/Windows product acceptance model; the original stronger research limitation and historical observations remain recorded. New practical support still requires exact native success.
