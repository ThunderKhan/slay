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
mutation-policy difference from upstream. Native CLI/core/removal code unchanged.

## T013.api-newest-unicode-tie — counterexample found to wrong assumption, no fix

The pinned [`getFileStatsInDir`](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/services/files/files.service.ts)
walks the actual `readdir` order, then keeps the first file at the newest Date;
it does **not** use JS Array.sort on names. For equal file mtimes, these real
Linux fixtures were created in reverse order and measured through the pinned
API, Slay adapter and actual native bridge:

| Pair | `fs.readdir` first entry and selected file |
| --- | --- |
| U+E000 vs U+10000, direct files | U+E000 file |
| U+FFFD vs U+1F600, direct files | U+FFFD file |
| U+E000 vs U+10000, nested branches | U+E000 / `nested.txt` |

The timestamp `1700000000.1238` seconds is read as equal `1700000000124`
Date milliseconds in all three cases. All three already matched at baseline;
the comparator must not be switched to UTF-16 ordering merely because the
reference is JavaScript. Keep native tie logic unchanged. Durable tests now
repeat each case twice with `fs.readdirSync` as the concrete ordering oracle,
and both the pinned API and real Blood bridge run those tests on each native
family CI runner, as well as the actual typed consumer. This is scoped to
valid Unicode names; arbitrary invalid UTF-8 POSIX bytes are not a new claim.

### Native Windows failure under investigation

Exact first hosted revision `9fb1a25f320eea17193dc5d244f3bf2f81de3081`,
[CI run 52958262147](https://github.com/ThunderKhan/slay/actions/runs/52958262147),
passed Linux, pinned Linux reference and macOS, but failed Windows native
consumer: U+E000 was selected by Slay whereas actual Node `readdirSync`
selected U+10000 first, both at the same timestamp. The Windows pinned API
step had not yet run. This is a real unresolved native ordering gap.

[Node v24.24.0 Windows libuv scandir](https://github.com/nodejs/node/blob/v24.24.0/deps/uv/src/win/fs.c#L1418-L1592)
retains native directory enumeration order; it does not sort UTF-16 strings.
[Blood SystemFs.list](https://github.com/anomalyco/blood/blob/v0.0.26/std/sys/fs.blood#L560-L573)
explicitly sorts by UTF-8 name. A generic Windows UTF-16 sort is not justified.
The diagnostic-only follow-up builds a standalone read-only raw listing probe
and compares actual Node sync/async order, frozen newest API, and Blood
`DirFd.list_dir` ordering for mixed Unicode, case, nesting and multiple raw
batches before changing production code. Results pending. No test is skipped.

## Local verification and integration gate

- `blood check --frozen`, `blood build --frozen`, `blood test --frozen`:
  exact baseline native source (unchanged), 31 tests passed, zero skipped.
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
