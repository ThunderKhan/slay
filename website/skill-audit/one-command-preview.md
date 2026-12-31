# Verified single-paste source preview

The single-paste install is a **source preview**, not an official binary release.
The actual runtime source is `720ff8f9668ac4c7c8050a9ef7b3e59a90721311`; the
immutable wrapper commit is
`89542cf5135508de3d549ef7f9f05c87b7416a5e` with SHA-256
`4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5`.

Native acceptance [PR #38](https://github.com/ThunderKhan/slay/pull/38),
[run 52917532770](https://github.com/ThunderKhan/slay/actions/runs/52917532770):
the exact pasted POSIX and PowerShell commands download and authenticate the
bootstrap, fetch the exact reviewed source and independently checksummed
Blood compiler kit, build frozen locally, install in a disposable user's
versioned directory and resolve bare Slay in the same shell. Linux x86-64,
macOS arm64 and Windows x86-64 (PowerShell 5.1) passed. Wrong wrapper checksum,
an existing command collision, retry into existing destination and modified
owned member uninstall were correctly refused; unrelated marker survived.
Test-only head `115b4e336ade75d9a0ddb722f0165e792cca65d1` adds prerequisite
failures without changing the wrapper. [Run 52918759740](https://github.com/ThunderKhan/slay/actions/runs/52918759740)
passed all three native rechecks: empty executable PATH refuses missing Git
before any installation; mocked missing Clang identifies the requirement.

The website uses exact one-line command text from that tested command
generator. SHA-256 of the literal clipboard string:
- POSIX: `bee9d6795ca804e7a0d03995a6646ab27f5b43a09f5939d4fdef728e68f4c01a` (917 ASCII characters).
- PowerShell: `8f931e877ba73b299b6c8fcb9b6bc5e3845ccce8983a2230e4cb273bce687680` (1,439 ASCII characters).

The actual Prized-derived installer/closing shells, synchronized keyboard OS
controls, mobile hit areas and existing feedback motion remain. The compact
command strip scrolls within its own region; the explicit View full command
control wraps the same single code node without changing what copies.
Clipboard-denied recovery stays close to the Copy control, and changing
platforms resets stale delayed success even when macOS and Linux use the
identical POSIX string. Header action now says Install preview. Visible
per-platform notes identify architecture, PowerShell version on Windows,
Git, Python 3.12+, curl/curl.exe, Clang 16+, POSIX unzip and sha256sum or
shasum, compiler download size (about 128/140/144 MB), local installation,
current-shell-only PATH setup and verified platform removal limitations.
The immutable installation/removal guide is linked. The native binary needs
no runtime build prerequisites once installed. No public binary exists.

Website candidate based on `9482ee7` was built locally in an isolated copy
without network installs. Earlier exhaustive browser interaction pass at
320, 390, 768 and 1440 CSS px with normal/doubled root font and two
forced-color cases verified every OS's literal code SHA in both panels, real
clipboard, compact/full inspect, forced denial and retry, simulated old
async response/rejection, synchronized keyboard selection and no horizontal
overflow or JS errors. Initial automated scroll timeout at 390 was resolved
by measuring and scrolling the actual target before a normal pointer click;
no actual click failure reproduced.

Final replacement install component (blob
`4223c1c72ec3cef6b87fcd4c9bb3c68aa6541ee5`) adds explicit platform prerequisites
and the closing lede line-height reflow correction without changing command
bytes. Production lint, typecheck and static export passed. Real Chromium
on all eight width/root-size combinations and 390 normal/320 doubled
forced-color checks verified OS notes, both exact command SHA hashes,
`elementFromPoint` confirmed unobstructed compact/expanded Copy center
points in both hero and closing, actual pointer clicks and clipboard bytes,
wrapped code contained, no page overflow or errors. Closing lede retained
28px normal line-height and measured at least 1.47× its text size when
doubled. Desktop/mobile screenshots inspected.

The benchmark section must separately identify its measured binary revisions
and hosts; wrapper commit is not a new benchmark executable. No claim of
public release, unsupported native removal, universal performance, or
persistent PATH mutation is implied.
