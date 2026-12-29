# README assets

The README layout is inspired by the user's TRACE repository. The Slay wordmark, local badges and workflow diagram are original SVGs, drawn locally for this project. They use the Slay crimson and neutral palette; no TRACE identity artwork, third-party imagery or stock screenshots are reused. All branding artwork is distributed under the repository's MIT license.

- Deep crimson: `#A51D35`; ivory: `#F5E9DE`.
- Focus crimson: `#F04A55`; charcoal: `#171419`; neutral surface: `#242023`.
- Status accents: amber `#E6B450` and muted teal `#7AB8A4`.

## Terminal capture

`slay-terminal.png` is a raster rendering of **actual** Linux terminal output,
not an imagined screenshot. `slay-terminal.ansi.b64` retains the unchanged 446-byte raw frame in Base64
(CRLF and terminal escape controls are preserved after decoding; inspect as data). The
terminal itself was 120 columns by 32 rows. The PNG crops only empty surrounding
columns and rows, adds a neutral border and padding, and renders the actual ANSI
true-color pairs, text, markers and whitespace using DejaVu Sans Mono. No result
names, allocation values, selection markers or status text are composed by hand.

- Theme source: `c5778acb6a9f31e347dd84869aa0ab69c95a9e32`, an isolated
  theme snapshot based on integration `e51d6f8ad5823b0be15a3713c1776e60e0a13985`.
  It was in development at capture time; the source-build quick start is pinned
  to the earlier integration snapshot, so its exact colors may differ.
- Actual native binary SHA-256:
  `788a73eb10df56cb257363214cb2def3b221c79eb7ebbddd828d5919b5b576eb`.
- Raw ANSI SHA-256:
  `9b635d699799201a3a497a14b7a5a8bc823c9ffdd2868e4645e4fcb6b86d1ad8`.
- Linux PTY, `TERM=xterm-256color`, `COLORTERM=truecolor`, `NO_COLOR` unset.
- Disposable root under `/dev/shm/slay-theme-*`; generated candidates
  `alpha/node_modules`, `omega/node_modules` and `.config/node_modules`
  contained 2, 4 and 6 MB allocated fixtures respectively. The sensitive
  `.config` result was intentionally shown for the review, and `omega` is the
  focused row. The test cancels the removal review; it does not delete data.

Capture command in the source theme snapshot after a frozen native build:

```sh
TMPDIR=/dev/shm python3 tests/terminal/theme.py /absolute/path/to/slay --capture slay-terminal.ansi
```

The capture shows Linux behavior only; it is not evidence of Windows console
support or native removal on macOS or Windows. See the integration ledger for
those platform gates.
