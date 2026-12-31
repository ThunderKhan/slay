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

The matcher remains linear; a pattern whose expanded representation exceeds
the native parser's 4,096-byte input budget is refused. This is not a general
ECMAScript parser. In particular, lookarounds/backreferences, legacy case
folding and word boundaries, dot on Unicode line separators, and arbitrary
ranges that span surrogate and non-surrogate characters are not covered.

`python3 tests/integration/search_classes.py /absolute/path/to/slay /path/to/pinned-npkill`
replays the real TUI in a private POSIX terminal and compares which rows appear
against the pinned, built upstream results filter. It never sends cleanup or
confirmation keys. The fixture checks ASCII and non-ASCII digits, whitespace,
quoted backslashes, mixed/negated classes, UTF-16 escapes, literal emoji,
supplementary private-use filenames and invalid input. In the Linux rehearsal,
the baseline matched 7 of 24 expressions; the revised filter matched 24 of 24
on 25 paths (600 pattern/path decisions). This is not an all-platform or
full-grammar parity claim.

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
