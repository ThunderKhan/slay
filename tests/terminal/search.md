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
