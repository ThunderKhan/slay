# T013 — Read-only relative names and equal-date Unicode ordering

Scope: the public TypeScript read methods and their existing native bridge. The
baseline is Slay `720ff8f9668ac4c7c8050a9ef7b3e59a90721311` (tree
`475846b555da7d5fb37ae2939c1cb9b814ddd7bb`), the reference is npkill
`ca908483869c51ccf81dcde05a717c165b053785` with its built public API. Local
reproduction: Linux x86-64, Node 24.24.0, Blood 0.0.26 (`9278c48e`) and the
adapter's existing locked npm dependencies (no install scripts). Fresh generated
fixture trees only; no live workspace or user paths.

## T013.api-relative-whitespace — reproduced failure, fixed

Upstream [`resolveRequiredPath`](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/npkill.ts)
rejects non-strings and the empty string, not a valid relative filesystem name
that happens to be all whitespace. Slay previously used the same `!path.trim()`
check for both read and deletion calls. The initial actual comparison gave these
results for each literal relative directory name `"   "`, `"\t"`, `"\u00a0"`
(NBSP), inside a generated current directory:

| Method | Exact baseline Slay | Pinned npkill and corrected Slay |
| --- | --- | --- |
| `validateRoot` | false, path does not exist | `{isValid:true}` |
| `startScan$` | `Invalid path` error | one expected `project/node_modules` path retaining whitespace |
| `getSize$` | `Invalid path` error | same allocation as the absolute path (16,384 bytes on this fixture/filesystem) |
| `getNewestFile$` | `Invalid path` error | expected `newest.txt`, exact absolute path and Date ms `1700000000123` |

All 12 initially differing observations match on the corrected adapter in the
same read-only differential probe. The new regression first failed against
unchanged baseline `validateRoot("   ")`; it then passed on the corrected
adapter and pinned reference. Ordinary whitespace-named files, relative and
absolute file/directory sizes, preserved sentinels/identity/timestamps, and
empty/NUL refusal are tested in
[`api_file_reads.mjs`](../../tests/integration/api_file_reads.mjs) and
[`api_root.mjs`](../../tests/integration/api_root.mjs). Windows exercises NBSP;
ASCII trailing spaces and tab are deliberately not positive Win32 filename cases.

Only four read call sites use the new non-empty, NUL-free resolver. The existing
`absolute` resolver used by `delete$`, raw dot-component refusal, options and
all native guards are unchanged. The test explicitly rejects whitespace-only
relative deletion even in dry-run; an injected read-only service is never
called to delete these invalid requests. This retains the existing intentional
mutation-policy difference from upstream. The path fix itself changes no Blood
code; the separately demonstrated Windows newest-order fix below is read-only.

## T013.api-newest-directory-order — proven Windows divergence, corrected

The pinned [`getFileStatsInDir`](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/services/files/files.service.ts)
walks actual `readdir` order depth-first, then keeps the first file at the
newest Date; it does **not** use JS Array.sort on names. Linux fixtures with
U+E000 versus U+10000, U+FFFD versus U+1F600 and nested Unicode branches all
matched baseline. [Node v24.24.0 Unix libuv scandir](https://github.com/nodejs/node/blob/v24.24.0/deps/uv/src/unix/fs.c#L560-L593)
sorts names bytewise; do not change the POSIX comparator.

Initial hosted revision `9fb1a25f320eea17193dc5d244f3bf2f81de3081`,
[CI run 52958262147](https://github.com/ThunderKhan/slay/actions/runs/52958262147),
passed Linux, pinned Linux reference, macOS and all three distribution jobs,
but failed the real Windows consumer: Slay selected U+E000 instead of Node's
first U+10000 at the same timestamp. This was not dismissed as a test failure.
[Node Windows libuv scandir](https://github.com/nodejs/node/blob/v24.24.0/deps/uv/src/win/fs.c#L1418-L1592)
retains native filesystem enumeration order without sorting;
[Blood SystemFs.list](https://github.com/anomalyco/blood/blob/v0.0.26/std/sys/fs.blood#L560-L573)
sorts by UTF-8 name. A generic Windows UTF-16 order is also wrong for mixed case.

A test-only baseline diagnostic commit `defca36b57af209806d9f536534535441b511244`
([Windows job 163967690739](https://github.com/ThunderKhan/slay/actions/runs/52959227227/job/163967690739))
built a standalone read-only `DirFd.list_dir` probe and compared exact Node
sync/async and Blood raw directory-entry arrays versus the pinned public API.
All **15/15** fresh hosted Windows order fixtures agreed, including a 180-long-name
multi-batch directory. The old Slay native newest result diverged in **10/15**
(creation-order reversals included); the original regression still failed.

| Representative equal-Date fixture | Pinned Windows and raw DFS first | Baseline Slay |
| --- | --- | --- |
| U+E000 / U+10000 direct files | U+10000 | U+E000 |
| U+FFFD / U+1F600 direct files | U+1F600 | U+FFFD |
| `a-file.txt` / `B-file.txt` | `a-file.txt` | `B-file.txt` |
| `a-branch/A.txt` / `B-file.txt` | `a-branch/A.txt` | `B-file.txt` |
| U+E000 / U+10000 nested branches | U+10000 / `nested.txt` | U+E000 / `nested.txt` |

Both creation orders matched the same observed Windows enumeration. Actual
Date value for all ties: `1700000000124` milliseconds. The probe used Blood
`DirFd.open_dir_nofollow` and its documented unsorted `list_dir` (backed by
[FileIdBothDirectoryInfo](https://github.com/anomalyco/blood/blob/v0.0.26/std/sys/pal/win/fs/dir.blood#L157-L225));
one handle was closed before returning the list. This proves agreement on
the tested Windows runner/filesystem, not a universal guarantee across all
filesystems or invalid Unicode names.

**Fix:** Windows-only explicit API newest visits actual raw directory order
with an iterative stack of entry frames, closes each directory handle before
processing children, keeps the first equal Date while updating for a strictly
newer Date, rechecks descendant types, skips ignored directories and denied or
vanished descendants, and preserves existing explicit root alias validation.
POSIX `api_newest_before`, other measurement/CLI traversal, and all mutation
paths are unchanged. The diagnostic-only build was removed from the final
workflow; durable native and pinned tests now cover 15 order cases twice each,
plus strictly newer timestamps and existing alias/link/error fixtures.

## Local verification and integration gate

- `blood check --frozen`, `blood build --frozen`, `blood test --frozen`:
  baseline 31/31 freshly executed, zero skipped. Final Linux check/build and
  test passed (4 freshly executed and 27 cached, 31 reported passed). A scratch
  shadow build selected the raw DFS on Linux to exercise its order against
  actual unsorted listing: first equal, strictly newer, explicit alias, ignored
  directories, skipped descendant links and sentinel bytes all passed. The
  production Linux path still uses the original POSIX comparator.
- Locked adapter build and `SLAY_BIN=<native> npm test` passed, including the
  existing isolated consumer removal and injected-remover refusal assertions.
- `node tests/integration/api_file_reads.mjs <native> <pinned>`;
  `node tests/integration/api_root.mjs <native> <pinned>`;
  `node tests/integration/native_consumer.mjs <native>`;
  `node tests/integration/adapter_services.mjs <native> <pinned>`: passed on
  fresh Linux fixtures, including alias retarget failure and intact markers.
- `.github/workflows/ci.yml` uses the already built pinned reference on Windows
  and macOS to verify both API fixtures, instead of only running the alias-root
  test without the pinned oracle. These native hosted results must be checked
  before any integrated parity claim. No platform is assumed passed by local
  tests. T013 remains open; macOS/Windows production removal remains disabled.
