# T013 — Explicit read-only API root exclusions

Baseline: verified PR 41 head `410fe517791637976b08daa2a393c3b6742ee082`,
exact tree `947c7ff80bbfde13623c6abb110b71daa68b67a4`. Frozen npkill
`ca908483869c51ccf81dcde05a717c165b053785`. Local Linux x86-64, Node
24.24.0, Blood 0.0.26 (`9278c48e`). All roots, aliases, children and marker
files generated for these probes; no arbitrary user path and no removal.
Existing guard regression tests remain confined to disposable fixtures.

## Reproduction

The pinned public `startScan$` validates the root, then
[`FileService.listDir`](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/services/files/files.service.ts)
compiles exclusions and checks the **explicit root** before opening the scan
worker. Its [pattern parser](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/services/files/exclude-patterns.ts)
uses the caller's lexical path, not the physical target of a link, and strips
host trailing separators and rejects a resulting `.` pattern. A child-only
anchored or anywhere-suffix pattern is tested from the root's relative path
(empty), not the root's basename. Every pattern is compiled before returning
an empty scan.

A fresh physical tree had two `node_modules` fixtures: one in a child with
exactly the **alias basename**, one in an unrelated sibling. A generated link
was the explicitly requested root. Actual typed consumer and fixed native
scan protocol, compared with the actual frozen public API, reproduced:

| Cases | Pinned behavior | Baseline Slay behavior |
| --- | --- | --- |
| Exact alias absolute path, bare alias basename, both with repeated trailing separators | no rows (4 cases) | one or two rows |
| Absolute alias path with lexical parent normalization, `unused/..`, `././`, `../<alias name>` | no rows (4 cases) | two rows |
| POSIX literal backslash/question-mark root name, escaped basename and escaped absolute spellings | no rows (2 cases) | one row |
| `.`, `./`, `.///`, valid root pattern before and after invalid dot | error (5 cases) | two rows |
| Physical target path/name, mismatched case for name/path (4 controls) | both rows | both rows |
| `./<alias name>` and `**/<alias name>` child exclusions (2 controls) | sibling row only | sibling row only |
| Empty pattern (control) | error | error |
| Repeat normal scan (control) | both rows | both rows |

The new durable regression first failed against the exact baseline on the
absolute alias pattern (two emitted paths; pinned result empty). After the
narrow fix all **23/23** actual read-only vectors match the pinned result set
or error channel: 15 mismatches corrected and eight existing controls retain
behavior.

### Additional preflight precedence cases

Independent review found that a root short-circuit must not conceal invalid
patterns that pass the older shared validation. Actual frozen-reference and
native protocol probes against the intermediate dot-only candidate demonstrated
five forms (`**/`, `**/../x`, `**/./x`, `**//x`, plus two escaped backslashes
followed by an unescaped wildcard) × three input orderings: alone, after an
exact root exclusion, and before one. Pinned API rejects all 15, while the
intermediate candidate wrongly returned rows or an empty success. Two valid
suffix controls (trailing separator and unmatched suffix) retained their
expected rows. The final candidate matches **40/40** actual probe vectors
including all 30 demonstrated mismatches and 10 controls. Native protocol
root-exclusion returns exit 0 with empty stdout; invalid patterns return exit 1
with no rows irrespective of order. Existing generic native refusal text is
retained, not a claim of byte-identical error wording. Sentinel bytes, identity
and mtime preserved.

## Scope

Only the fixed internal read-only API (`api_scan_bound` in
[`api_scan.blood`](../../api_scan.blood)) adds a root-domain decision after
existing config/pattern/rule validation. The helper compares the lexical
normalized alias with an absolute or rooted-relative exclusion, compares
bare names with the alias basename, decodes supported literal POSIX escapes
for that comparison, and leaves `**/suffix` to the existing descendant
matcher. API-only preflight rejects the proven malformed empty/dot-only forms,
invalid raw anywhere-suffix segments and unescaped wildcard characters before
returning an empty scan. Raw `**/` classification and suffix splitting happen
before Windows path normalization, matching pinned validation. POSIX literal
escape pairs are decoded without treating an unescaped wildcard after an
escaped backslash as a second escape; Windows backslashes are separators.
Even a suppressed scan must pass
the existing `scan_root_matches` identity check. No substitution of resolved
physical root name for the caller's lexical name. Windows separators and case
(including drive-letter case) are covered by pure path tests; the new durable
native API host cases remain gated on hosted verification. Do not generalize
this to every drive-relative/device/UNC form.

No shared CLI pattern parser, config, traversal or candidate rules change;
no TypeScript/injected service or deletion authorization changes. This is not
an expansion to acceptance of whitespace-only targets, a general exclusion
parser rewrite, or CLI exclusion parity. Existing shared validation and child
matching still have unverified grammar/normalization edge cases; do not infer
complete exclusion parity from this root and validation slice. All native
removal limitations and other T013/T014 gates are unchanged.

## Verification

- New pure Blood root-domain test exercises POSIX and Windows path flavors,
  normalization, anchored/suffix controls, case, escaped names and invalid
  pattern precedence. `blood check --frozen`, native build and test pass; 32
  tests reported passed, five freshly executed and 27 unchanged cached.
- Local actual `node tests/integration/api_root.mjs <candidate> <pinned>`
  passed all new cases (including malformed pattern and both orderings), repeat
  scans, native fixed protocol, existing relative
  reads, alias/descendant-link checks, native refusal and alias-retarget failure.
- Existing frozen CLI trailing exclusion cases, direct read ordering, locked
  adapter full tests, and native typed consumer/service fixtures passed.
- The fixture runs in existing pinned Linux and native macOS/Windows CI jobs;
  hosted outcomes on the new exact draft must be confirmed before integrating.
  Production macOS/Windows guarded removal remains disabled. T013 remains open.
