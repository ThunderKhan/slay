# Slay terminal color system

The theme uses native ANSI SGR at the final human-rendering boundary. Normal text
uses the user's terminal foreground/background; colored labels use explicit
contrast-tested foreground/background pairs, not an assumed dark background.

| Role | Foreground | Background | Contrast (sRGB) | Meaning |
|---|---|---|---:|---|
| Brand | `#F5E9DE` | `#A51D35` | 6.22:1 | Slay and panel titles |
| Focus | `#171419` | `#F04A55` | 5.05:1 | Current `>` row and selected `[x]` rows |
| Warning | `#171419` | `#E6B450` | 9.57:1 | Sensitive `!` rows, errors, and explicit removal review |
| Success | `#171419` | `#7AB8A4` | 8.01:1 | Confirmed completed work and no errors |
| Neutral | `#F5E9DE` | `#242023` | 13.47:1 | Scanning, previews and informational status |

The 256-color approximation also uses explicit high-contrast pairs (all above
7:1 with the default xterm palette). Basic ANSI uses conventional named colors
and inherits the user's custom terminal palette. The textual roles remain clear
even if that palette changes. A warning never replaces the visible
`Delete permanently`, `y confirm / n cancel`, `!`, or failure labels.

Color is emitted only to a TTY with recognized color capability, including the
interactive Windows VT session when initialized. Nonempty `NO_COLOR`, dumb or
unsupported terminals disable SGR. On an uninitialized Windows console,
standalone human CLI commands stay plain. JSON, JSON-stream, and redirects
carry no styling. The TUI still needs its normal cursor/screen controls in
no-color mode; those controls are not color codes.

Verify the actual CLI with Linux PTY and native fixture tests:

```sh
blood build --frozen -o /path/to/slay
python3 tests/terminal/theme.py /path/to/slay
```

Capture an actual rendered 120-column frame on a synthetic test tree:

```sh
python3 tests/terminal/theme.py /path/to/slay --only-capture --capture slay.ansi
```

All paths in the capture belong to a disposable fixture. The capture code
cancels the removal review; it never sends a confirmation key. Do not claim a
capture is native Windows evidence when it was produced on Linux.

## The katana browser

![Actual Linux PTY, 120-column katana layout and five disposable candidates](assets/slay-katana-pty.png)

At 114 columns and 27 lines or more, a ten-line katana sits beside the SLAY
wordmark. UTF-8 locales use a fine dotted silhouette, a wrapped grip and a framed
scan strip. A plain-text locale (for example, `LC_ALL=C`) uses an ASCII blade,
borders, alert and key legends. Smaller terminals skip the
artwork first; below 73 columns the name, size and relative project path share
one line. No icon pack, background process or external assets are required. With few rows the hints sit below the real results, not at the bottom
of an empty screen; a fuller list pages within the available height.

The header counts the current filter's matches. **Measured** sums the sizes
available across the entire scan, not the current selection, and indicates when
some sizes are unknown. Last active uses the measured project timestamp and
the scan's reference time. A disabled measurement is unknown, not zero.
The wide status badge shows **DRY RUN** or **CONFIRM REQUIRED**; compact
non-preview screens say **REVIEW BEFORE REMOVAL**. Space on a
normal results row opens a review; it does not mark it or immediately remove
it. In multi-select, Space marks the row and Enter reviews the marked set.

The ivory blade, crimson accents, and burgundy current row have independent
presentation roles. The `>` cursor, `[x]` mark, and `!` warning remain visible
without color. Path output escapes terminal controls. The data columns are
anchored after non-ASCII text so wide glyphs and combining marks do not
shift dates or sizes. Long labels are conservatively clipped at a UTF-8
boundary; the dedicated Details view gives the full escaped path.

![Actual Linux PTY, compact 55-column NO_COLOR view](assets/slay-compact-pty.png)

Both PNGs are rasterized from the real Linux CLI's output on disposable
fixtures, cropped to the occupied rows. They are not the design concept,
or evidence of native Windows/macOS results. Capture your own raw frames:

```sh
python3 tests/terminal/layout.py /path/to/slay --capture-dir /existing/output/dir
python3 tests/terminal/interactions.py /path/to/slay --reference /path/to/pinned/npkill/lib/cli.js
```

The layout suite checks 120×40 (UTF-8), 114×34 (ASCII), 80×24, 55×18, 36×8, wide/combining filenames,
markers, real measured values and termios restoration. The pin for the optional
interactive reference is `ca908483869c51ccf81dcde05a717c165b053785`. It confirms
that details is a separate read-only mode and q returns to results before a
second q exits. The exact [search engine limitations](../tests/terminal/search.md)
still apply; this is not a claim that all UI and RegExp behavior matches npkill.
