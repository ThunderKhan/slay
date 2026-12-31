# Terminal filter compatibility

`/` edits a case-insensitive regular expression over the whole displayed result
path (a match can occur anywhere). Enter accepts; Escape while editing clears.
An empty filter shows all results. Invalid or unsupported patterns return no
results rather than falling back to a literal or admitting every path.

Slay uses the pinned, capability-free [Blood matcher at v0.0.26](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/regex/README.md).
It supports ordinary literals, alternation, groups, ranges, anchors, escapes and
repetition, without launching a JavaScript runtime. This is not exact ECMAScript
RegExp compatibility. The linear matcher rejects backreferences, lookbehind or
positive lookahead and can reject patterns that exceed its compilation budget.
Its Unicode and anchor rules and inline flag syntax also differ. Matching is
case-insensitive, not a mutation authorization: confirmation still uses the
scan identity and guard, not the result's numeric index.

## Digit, whitespace and supplementary filenames

The pinned npkill filter uses JavaScript without the Unicode flag. Slay treats
`\d` as ASCII digits, not every script's decimal digits. `\s` includes the
byte-order mark (U+FEFF) but not NEXT LINE (U+0085). The complements `\D` and
`\S` work inside and outside bracket classes. Escaping the backslash still
matches the literal spelling. An emoji takes two regex units: `x..y` matches
`x😀y`, as do the corresponding UTF-16 escapes. Only matching uses these
internal units. The path shown, the row identity, and the path used by the
filesystem are never rewritten.

The matcher remains linear; a raw pattern or an expanded representation over
4,096 bytes is refused. This is not a general ECMAScript parser. General
lookarounds/backreferences, ambiguous decimal/named escapes with groups,
class ranges without two known scalar/unit endpoints, active multiline
anchors, and other grammar edge cases are not covered.

`python3 tests/integration/search_classes.py /absolute/path/to/slay /path/to/pinned-npkill`
replays the real TUI in a private POSIX terminal and compares which rows appear
against the pinned, built upstream results filter. It never sends cleanup or
confirmation keys. The fixture checks ASCII and non-ASCII digits, whitespace,
quoted backslashes, mixed/negated classes, UTF-16 escapes, literal emoji,
supplementary private-use filenames and invalid input. In the Linux rehearsal,
the baseline matched 7 of 24 expressions; the revised filter matched 24 of 24
on 25 paths (600 pattern/path decisions). This is not an all-platform or
full-grammar parity claim.

## Literal classes and dot

A regular expression typed in the terminal uses the pinned reference's
legacy bracket grammar rather than the Blood parser's newer set operators.
`[a&&b]` is a choice of characters, `[]` never matches a character, `[^]`
matches any code unit, and `[` inside a class is literal. Repeated dash
ranges are parsed as ranges or literal hyphens, not set subtraction. Dot
excludes carriage return, newline and both Unicode line separators unless
inside a scoped dot-all modifier. The translation preserves literal escaped
punctuation and stays within the same native parser budget; it never enables
backtracking or invokes an outside regex program.

The expanded differential fixture tests 45 expressions across 38 paths,
including control-character filenames and punctuation. It also retains all
24 previous cases. On the combined baseline `f31fe510`, 32 of 45 matched;
after this follow-up, all 45 matched (1,710 pattern/path decisions). It measures exact visible result identities, not only
counts, and checks the terminal mode and every marker on exit.

## ASCII word classes and legacy case equivalence

Without the Unicode flag in the pinned reference, word characters are only
ASCII letters, digits and underscore. This also governs word boundaries, but
not the scope of case-insensitive literal matching. For example k does not
match the Kelvin sign, s does not match long s, and lowercase ß does not match
capital ẞ in legacy JavaScript regex mode. Ordinary accents and Greek/Cyrillic
single-unit uppercase equivalents still match irrespective of case. A Unicode
case fold is not a substitute for those rules.

The native matcher accepts caller-pinned Unicode tables. Slay supplies the
ASCII general categories for word membership and an offline-generated BMP
canonicalization table (Node Unicode 17.0) for case equivalence. The latter
uses ECMAScript's uppercase-only rule: exclude mappings that expand to more
than one code unit or map non-ASCII to ASCII. It is not the Unicode simple
case-fold table. Surrogate halves, supplementary private-use encoding and
filesystem strings remain untouched. Inside brackets, backslash-b is a
backspace and backslash-B is a literal B rather than a boundary.

node tools/search-case-fold.mjs --check reproduces the table against the
pinned runtime version and fails visibly on Unicode table drift. The native
executable does not invoke Node. The expanded real-terminal differential
covers 80 expressions across 62 paths, including all 45 earlier expressions.
On baseline aa36a236, 57 of 80 matched; with the custom table and bracket
escape fix, all 80 match (4,960 pattern/path decisions). This remains a
bounded linear matcher; backtracking and executable patterns are not
introduced.

## Legacy identity, control and octal escapes

The non-Unicode reference treats escapes such as `\a`, `\A`, `\p` and `\z` as
legacy identity escapes, not native bell, anchor or Unicode-property syntax.
A malformed fixed-width `\xHH` or `\uHHHH` escape likewise leaves literal x/u;
a brace that cannot form a counted bound is a literal, while valid bound
syntax still goes through the existing bounded compiler. This makes, for
example, `\p{L}` a literal spelling and `\p{2}` a repetition of p. A literal
escaped supplementary character uses the same private UTF-16 units as a
literal unescaped supplementary character.

Control-letter escapes and the legacy digit/underscore control escapes in
brackets are translated to their explicit code units. Decimal escapes inside
brackets, zero-prefixed escapes, and nonzero decimal escapes with no
unquoted group are unambiguous legacy octal or identity 8/9. Octal reads no
more than three digits (only two when its first digit is 4–7). A conservative
preflight refuses nonzero decimal escapes outside brackets when any unquoted
group may capture, even if it turns out to be noncapturing; it also refuses
`\k` when any group may capture. This is deliberately less permissive than JS.
The lexer does not resolve capture numbers, named references or lookarounds,
and uses only the pinned linear matcher. No JavaScript execution in Slay,
no backtracking or PCRE fallback, and no changes to actual filesystem paths
or authorization.

The expanded regression fixture compares 131 expressions across 99 private
generated POSIX paths and separately insists that five unsupported
expressions which do match the frozen reference return no Slay rows. On
unmodified integration 720ff8f, the regression-only reference job
[52957652558](https://github.com/ThunderKhan/slay/actions/runs/52957652558)
reproduced 84 of 131 matches and 5 of 5 refusals. It verifies exact visible
rows, marker bytes and terminal restoration without sending cleanup keys.
The reference job [52958081216](https://github.com/ThunderKhan/slay/actions/runs/52958081216)
for implementation 25088e5 reported all 131 expressions equal (12,969
pattern/path decisions) and all 5 unsupported refusals. Its three native
unit jobs exposed a pure fixture typo (two x characters instead of the
required three); the correction does not change runtime code. All three
installed-executable distribution jobs passed on that implementation. The
corrected exact revision must still pass the full hosted matrix.

## Mixed UTF-16 intervals and multiline assertions

A legacy bracket range is ordered by its original UTF-16 units, not by the
native private-use representation. A valid ascending interval that crosses
the surrogate block is split into the BMP-below, surrogate and BMP-above
intersections. The surrogate intersection alone maps to the reserved
matching scalars. All pieces remain members of the same positive or
negated class, with the original case rules and no path rewriting. A
reversed interval is invalid before mapping and must not become a valid
range in the native private-use order. A range endpoint that cannot identify
one original unit (such as a class escape) is refused, including within a
negated class. Consecutive ranges consume their endpoint; a following
hyphen can be a literal atom. A supplementary literal contributes its
original two units; the remaining unit after a range endpoint is still
a separate class member. This is bounded lexical translation, not a full
ECMAScript parser.

The native multiline assertions do not recognize U+2028/U+2029 as line
terminators or the interior of CRLF in the same way as JavaScript.
Rather than silently present an incorrect subset, Slay refuses patterns with
an unescaped ^ or $ in an effectively enabled scoped multiline region.
Scoped modifiers preserve the outer modes across groups; a nested
disable of m permits ordinary anchors, and m without an active anchor,
escaped anchors, and anchors inside bracket classes remain usable.
Only scoped i/m/s modifiers are recognized; the native-only/global
modifier spellings are not a workaround. This intentionally leaves active
multiline-anchor parity unsupported. Other unproved grammar cases remain
outside the supported subset.

The test-only probe [52958984867](https://github.com/ThunderKhan/slay/actions/runs/52958984867)
on green escape revision f0b0c retained all 131 earlier equalities and five
refusals, but matched 6 of 15 additional expressions on 22 private UTF-8
paths. It demonstrated both missing rows and dangerous search-result
overmatches (an invalid reversed E000–DFFF range became valid after
mapping). Three active multiline-anchor cases diverged. The follow-up
candidate now compares 25 additional equality expressions on 28 private
paths, with seven separately deliberate refusals that must match in the
pinned reference but yield no Slay rows. The complete candidate native and
reference checks are pending. No cleanup keys are sent; fixture marker
bytes and terminal state must remain unchanged. Search results never
authorize a removal.

## Reproducible dependency

The project manifest grants no host capabilities to the first-party regex
package. The committed lock names `pkg/regex` at Blood v0.0.26, Git commit
`5e39bf1df33b6f948a10ad29dc8060682bf0233d`, package BLAKE3
`dafa68882863000d06eb17bad561261bfc732f9e62593191d47f14a988cad823`.
From a clean checkout and the verified compiler, run `blood pkg fetch` once,
then `blood check --frozen`, `blood test --frozen` and
`blood build --frozen -o slay`. Frozen checks use the already populated
package cache; a cold, offline machine needs a preseeded verified cache.

The [package source](https://github.com/anomalyco/blood/tree/5e39bf1df33b6f948a10ad29dc8060682bf0233d/pkg/regex)
is [MIT, copyright 2026 Anomaly](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/LICENSE).
[Upstream notices](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/THIRD-PARTY-NOTICES.md)
identify the regex Unicode tables as © 1991–2026 Unicode, Inc., under the
[Unicode License V3](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/UNICODE-LICENSE.txt).
Binary redistribution must retain the applicable notices and license text.
