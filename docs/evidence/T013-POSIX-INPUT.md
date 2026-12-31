# T013 · POSIX terminal input packet boundary

Scope: keyboard input only, starting from exact Slay
`720ff8f9668ac4c7c8050a9ef7b3e59a90721311` and pinned npkill
`ca908483869c51ccf81dcde05a717c165b053785`. The approved terminal art,
table, navigation keys, native removal guard and machine-output paths are
unchanged. Windows retains its existing console reader; fragmented Windows
console input is not certified by these POSIX results.

## Reproduction

On real Linux PTYs, each implementation scanned a separately generated
temporary root with independently checked candidate markers. Startup
focus was explicitly moved to Home. The ordinary whole Down sequence
selected beta in both products.

| Input | Exact baseline Slay | Pinned npkill |
| --- | --- | --- |
| `ESC [` then `B` after about 80 ms | prefix independently consumed/redrawn; still alpha | beta |
| During `/alpha` typing, the same split sequence | filter `alphaB`, no hits | filter `alpha`, one hit |
| During search, UTF-8 bytes C3 then BC (ü) | bytes lost; empty filter, all three hits | ü, only the expected candidate |

No removal or confirmation keys were sent during this baseline comparison.
Both processes exited via Ctrl+C, restored their exact terminal mode and
preserved the generated markers. The durable regression also fails the
unchanged native baseline when an incomplete CSI causes a redraw.

## Correction

POSIX input now assembles an incomplete UTF-8 scalar or VT control sequence
as one bounded packet, using a fixed 160 ms monotonic continuation budget,
5 ms wait slices and a 256-byte maximum. A complete packet uses the original
key mappings and review/approval boundary. Standalone Escape resolves on
timeout; other incomplete or invalid packets dispatch no queued actions.
An expired/overlong/malformed CSI or SS3 retains only its discard state
until a final byte; discard the entire physical read, track any newly
started ESC, and do not reinterpret a late suffix as approval. Ctrl+C
preempts partial/malformed input. An observed EOF returns without dispatching
pending keys. After the packet, viewport dimensions are read again.

This is a conservative input policy; a malformed/expired control sequence
can consume the next independent printable key. It does not promise a
wall-clock latency under arbitrary process scheduling, or a general
terminal protocol parser. It does not use Windows event counts for a
timed ReadConsoleW call. Existing Windows full-key normalization remains
equivalent.

## Verification

Local Linux x86-64, Blood 0.0.26, frozen dependencies:

- `blood check --frozen`, pure POSIX decoder tests and native debug build
  passed. The source checkout used the exact base commit, not another
  worker's mutable branch. Native binary SHA-256
  `b9d69a6f895f73e86a7274a21c387ec21af64ef92418c86b524f457833e7743d`.
- Real PTY comparison with pinned npkill now agrees on the three
  reproduced cases. Existing read-only interactions and actual compact/wide
  layout tests passed (120×40, 114×34, 80×24, 55×18, 36×8, wide/combining
  labels). No design pixels or artwork were changed.
- `python3 tests/terminal/input_fragments.py /path/to/slay` on fresh
  generated fixtures verifies CSI/SS3 continuation, a 64-byte read boundary,
  two- and four-byte UTF-8, resize during continuation, standalone Escape,
  expired/late/nested control suffixes and exact termios restoration.
  The EOF fixture explicitly enables canonical VEOF on a private controlling
  tty while the CSI is pending; this is actual input EOF, not a claim about
  recovery after power loss or a revoked terminal.
- Linux only: the test uses **`--dry-run`** on generated candidates and
  deliberately attempts the two negative authorization cases: grouped
  Space+Y cannot approve the newly shown review, and a late CSI final Y
  cannot approve an existing review. Both remain in review, show no
  simulation, and are explicitly cancelled with `n`. Complete temporary
  namespace, file/directory identities, metadata and bytes are compared
  before and after (atime excluded). No intentional removal approval or
  actual deletion is executed.
- Linux CI runs the suite from the existing terminal harness. Darwin's
  existing installed-product PTY verification invokes it using the actual
  extracted executable. Check exact native CI before integrated acceptance.

T013 remains open for separate native removal and other compatibility gates.
