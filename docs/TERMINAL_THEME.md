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
