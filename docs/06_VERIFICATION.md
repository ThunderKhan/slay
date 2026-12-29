# Verification and release

Build two independent disposable trees from the same manifest. Isolate HOME, working directory and config. Record reference commit, OS, filesystem, terminal dimensions, tool versions, argv, input events, stdout, stderr, exit and before/after tree. Keep a sentinel outside the scan root but inside the sandbox. Never run destructive comparisons on personal files.

Compare results against both hand-labeled expectations and upstream. Normalize only fixture prefixes, clocks and explicitly unordered discovery events. Preserve JSON types, nulls, errors and sorted order. Replay TUI input through a pseudo-terminal. Recreate fixtures before each mutation. Test blocked permissions under an unprivileged account, disappearing paths, replaced ancestors, symlinks, junctions and interrupted batches. A changed sentinel or any dry-run write fails the suite.

Record one evidence row per case with ticket, reference location, inputs, expected and actual observations, platform, revision and verdict. Investigate discrepancies. Any unresolved behavior, skipped required platform or unsafe mismatch blocks parity. Never emulate unsafe upstream behavior without review.

For benchmarks use identical options and trees, release builds, alternating order and separate cold and warm runs. Report sample count, median, p95, peak memory, time to first result and completion. Verify identical candidate sets and measurement work first. Publish raw data and hardware details.
