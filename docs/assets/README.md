# README assets

The README layout is inspired by the user's TRACE repository, not its identity artwork. Slay's katana lockup is a new original geometric mark and hand-drawn angular SLAY lettering. The blade's crimson accent and small abstract drop echo the approved terminal artwork without graphic detail. No font files, stock imagery or third-party marks are needed to render it. Local badges and the workflow diagram remain original Slay SVGs. All branding artwork is distributed under the repository's MIT license.

- `slay-mark.svg`: reusable standalone katana icon.
- `slay-wordmark.svg`: light-background lockup with dark lettering.
- `slay-wordmark-dark.svg`: matching lockup with ivory lettering for dark surfaces.

The README uses GitHub's responsive picture element to choose the matching lockup by theme. Only the identity assets and product copy changed in this pass; the terminal renderer and original screenshot pixels are unchanged.

- Deep crimson: `#A51D35`; ivory: `#F5E9DE`.
- Focus crimson: `#F04A55`; charcoal: `#171419`; neutral surface: `#242023`.
- Status accents: amber `#E6B450` and muted teal `#7AB8A4`.

## Current katana captures

The README displays `slay-terminal-rounded.svg`, which embeds the complete unchanged approved `slay-katana-pty.png` bytes and clips only the four presentation corners. The original PNG is a 120×40 Linux PTY frame captured with true color. `slay-compact-pty.png` shows the 55×18 no-color layout. Both are
real dry-run sessions on generated test data. The separate `slay-katana-concept.webp`
is design artwork, not a product screenshot. The [terminal guide](../TERMINAL_THEME.md#the-katana-browser)
explains the controls and responsive behavior.

The captures come from [the final terminal source at f66e323](https://github.com/ThunderKhan/slay/tree/f66e32312498fdb4b472c5139ff3873ca7c78920).
SHA-256 of the PNG files:

- Wide: `ce75c4dd5f0986277538ba70a7f1dae17521d1d56964c146cedaf1d6b42899bc`
- Compact: `de756dbe82ae9d169a08b2e980ec90fcdb36243c92924bc3eb57a18950ba0d25`

To generate fresh raw frames from your own frozen build on Linux, create an
empty output directory and run
`python3 tests/terminal/layout.py /absolute/path/to/slay --capture-dir /absolute/path/to/output`.
The test uses temporary fixtures. First-touch paths and timestamps can vary;
a fresh frame need not match the recorded PNG byte for byte.

## Historical terminal capture

`slay-terminal.png` is a raster rendering of **actual** Linux terminal output,
not an imagined screenshot. `slay-terminal.ansi.b64` retains the unchanged 446-byte raw frame in Base64
(CRLF and terminal escape controls are preserved after decoding; inspect as data). The
terminal itself was 120 columns by 32 rows. The PNG crops only empty surrounding
columns and rows, adds a neutral border and padding, and renders the actual ANSI
true-color pairs, text, markers and whitespace using DejaVu Sans Mono. No result
names, allocation values, selection markers or status text are composed by hand.

- Theme source: `c5778acb6a9f31e347dd84869aa0ab69c95a9e32`, an isolated
  theme snapshot based on integration `e51d6f8ad5823b0be15a3713c1776e60e0a13985`.
  It was in development at capture time and predates the katana UI.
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
