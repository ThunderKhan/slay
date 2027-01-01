# Verified compact source-preview launcher

The user requested genuinely shorter install commands. The original native-tested
917/1,439-character paste is superseded **on the website** by short 163/166-character
Bash/zsh and PowerShell 5.1+ commands, an approximately 82%/88% reduction. They are
still complete executable commands, not a mock shortened display or a public binary
release. Native source remains `720ff8f9668ac4c7c8050a9ef7b3e59a90721311`; benchmark
evidence remains the same runtime revision, no new measured claim.

## Pinned launcher and exact acceptance

Draft [PR #38](https://github.com/ThunderKhan/slay/pull/38) commit
`e11d7ff4e1547a4ffd420acd47073a9a4308ab8a`, exact public short raw ref
`e11d7ff4e1547a4f`:
- [POSIX launcher](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/i.sh),
  SHA-256 `bb41161918129638f429f4b4cc0f3b3270203f0471d67921376871331b335255`.
- [PowerShell launcher](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/i.ps1),
  SHA-256 `66083bcf3b49a02b302b5da0f8170eea91fd104126b30c8d9584c5726866fb88`.

The POSIX process substitution **buffers the complete, successful, nonempty**
response before sourcing and emits a literal failing return for failed/empty curl;
partial failed bytes never reach the caller. Requires Bash or zsh (not generic
POSIX sh). PowerShell scopes its nonempty buffered response, refuses errors and
redirects before ScriptBlock creation. Both use a reviewed pinned GitHub HTTPS
launcher, no mutable branch, direct streamed remote-code pipe or external
shortener. Native CI resolves the 16-hex commit prefix to the exact full SHA,
checks direct HTTP 200 public raw bytes against canonical full Git bytes and
prints each hash. The first-stage compact launcher relies on reviewed GitHub
HTTPS trust rather than a user-side inline checksum; the site makes the review
link and stronger optional checksum method visible. The internal launcher
downloads the earlier full-commit Python bootstrap and authenticates SHA-256
`4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5` before
executing it. The compiler is independently pinned/checksummed as before.

[Short native run 52925504358](https://github.com/ThunderKhan/slay/actions/runs/52925504358):
all three actual jobs green (Linux x86-64 Bash, macOS arm64 zsh, Windows x86-64
PowerShell 5.1). Each exact paste runs a real current-user native source-preview
install in a disposable home with spaces, verifies same-shell bare Slay/version
and read-only fixture, checks bad internal SHA and nonexistent/empty/partial
first-stage response fail closed, preserves a colliding existing shell command
through a second real disposable install, refuses retry without overwrite,
cleans owned launcher/bootstrap temporary files and passes matching ownership-
checked uninstall after a deliberately refused changed-file operation; unrelated
markers retained. No real user directory scanned or removed. [Slay CI](https://github.com/ThunderKhan/slay/actions/runs/52925504397)
and [distribution rehearsal](https://github.com/ThunderKhan/slay/actions/runs/52925504347)
also succeeded for the exact same commit.

Literal clipboard string SHA-256:
- POSIX 163 ASCII characters:
  `4ccf4f00619e7fb0168614f9d4ddb8ebbd04a0dbe8fccd9b18b71c8cfc0ae176`
- PowerShell 166 ASCII characters:
  `977ee59d1b71c517e2a47cecd79512b45be33a5724f25262eb1a8d790cd0690c`

The compact generator uses the full reviewed ref to derive and print the exact
short commands. The stronger historical longer first-stage checksum verification
and matching removal remain available in [the full-commit guide](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md).
No official binary release or universal native-removal claim, no permission
escalation, persistent profile/registry or PATH mutation. A truly 40–60-character
install would need a separate public short endpoint explicitly authorized; no
protected Vercel preview or unapproved public hosting substituted.

## Actual website candidate

Based on shared `adccdaa5880b4eeda1c8639464ceecf15b5b9525`, install source base
`0de20539be633669078aeb82164090b4a8acbafb`,
candidate `1c9afc7571f32acfff3d2e0da1bc9de08f9e5509`.
Only literal constants and source-preview/shell/trust/guide copy changed; existing
pressed state, ARIA association, synchronized OS selection, failure and compact
command recovery, literal `translate="no"`, exact full-wrap disclosure,
clipboard permissions/race logic, layout and benchmark data remain. The note
shows architecture, Bash/zsh or PowerShell version, local Git/Python/curl/Clang
and POSIX prerequisites, approximate compiler size, current-shell-only activation,
real platform deletion limits and no published binary. Two per-platform full-
commit review/guide links; no command execution from the browser. README,
design guide and browser smoke fixture updated to match the exact new commands
and first-stage trust distinction.

Production lint, typecheck, static export succeeded. Actual local Chromium:
320/390/768/1440 × default/doubled root (eight passing reduced-motion cases);
96 requested compact/full copy actions, both panels and all OS options,
one-line exact displayed/clipboard SHA and length, selected platform sync,
same full-wrap payload, manual selection/failure/retry, `translate=no` and
both immutable full-commit links, unobstructed real Copy center after ordinary
scroll, zero horizontal overflow or page errors. Separate ordinary-motion fresh
sentinel test (390 normal Windows and 1440 doubled Linux × hero/closing) proves
denied copy leaves unrelated clipboard sentinel unchanged, manual selection
returns exact literal, successful real retry replaces sentinel with native-
tested exact bytes. Desktop/mobile screenshots inspected; no fake shortened code
or coerced display. Existing older ledger describes the historical direct
checksum-vetted 917/1,439-character paste, not the new live-site command.
