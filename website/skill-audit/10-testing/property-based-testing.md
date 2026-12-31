# Property-based testing — browser-representable loopback URL contract

- Skill: full pinned [property-based-testing](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/10-testing/property-based-testing/SKILL.md) (`1cc39d8d8cba5955bf9c8d7c9a2aef348722a55e`), and full refactoring (`d4be7fb1fd4f00e53fde109254dd6dc937248011`), generating (`0133ccd27580a6f68d662807832de67cb1d91514`), reviewing (`a2ca783a7dabaece9e383f0ace972bb4fe2f7881`) and interpreting-failures (`10aeac48d239da352206b8c49f72ee776e5ca5be`) references.
- Website candidate `f8983588bd01f0d61245ed851ac0116bb0439bce`; exact single local Python browser smoke script blob `7164ba4812b7298cf335f333af1d589298e0ac3a`.
- Result: a bounded deterministic property probe of one actual pure validator reveals and corrects a test-configuration fail-fast defect. No site runtime change, new random framework, refactor, installer execution, core action or remote navigation.

## Applicable property, not random UI testing

The site has fixed actual OS, output modes, benchmark rows and known user-facing interactions that other skills verify through independent selected values and exact command digests/report links. A random property-test library for end-to-end UI tests (expressly outside this skill), or a generated rewrite of pure visual calculations already verified in earlier geometry reviews, would add no useful coverage. One nontrivial pure input validator already exists in the optional local test harness: `local_url(value)` accepts initial configured HTTP(S) loopback URLs only, rejects credentials/out-of-range ports, and validates before starting Chromium. The earlier configuration review exercised 25 hand-picked cases, not the representative cross-products below.

**Independent property/oracle:** For a deterministic constrained set of strings, the exact validator preserves the input string unchanged iff it is an allowed, browser-representable HTTP(S) loopback URL in the set. Rejected inputs raise the specific `SystemExit` diagnostic rather than reaching browser setup. Accepted values are checked with the actual Chromium `new URL(value)` parser in an offline context remaining at `about:blank`; normalized host is localhost, [::1], or 127.* and protocol HTTP(S), with no credential fields. No navigation or network request. Test expectation is specified from the documented loopback scope and explicit first-octet rule 127/8, not a reimplementation with the same `ip_address` classifier.

Read the exact local smoke script and hash-verified its bytes. Use Python AST to load only the actual `local_url` function with its standard-library `urlsplit` and `ip_address` dependencies, so startup/Playwright side effects do not run for the generated strings. No discarded/vacuous cases, no arbitrary fuzz traffic; actual ordinary smoke separately verifies integration.

| Input domain (deterministic cross-product) | Count | Expected accepted |
| --- | ---: | ---: |
| All 256 IPv4 first octets, two suffixes (0.0.1, 255.255.254), both HTTP(S) schemes, no explicit port/1/65535 | 3072 | 12 |
| localhost, LOCALHOST, [::1], expanded [0:0:0:0:0:0:0:1] × both schemes × same three port choices | 24 | 24 |
| localhost/127.0.0.1/[::1] × both schemes × ports 0, 65536, -1, nan | 24 | 0 |
| Three same local hosts × both schemes × username-only and username/password | 12 | 0 |
| Three same local hosts × ftp/file/ws/javascript | 12 | 0 |
| [::1%25lo], [::1%lo], expanded [0:0:0:0:0:0:0:1%25eth0] × both schemes × same three port choices | 18 | 0 |
| **Total representative bounded input set** | **3162** | **36** |

## Counterexample and classification

Original validator accepted 54 of 3162; every ordinary case matched expectations, but all 18 scoped-IPv6 strings were accepted because this Python's `ip_address` regards scope-qualified ::1 as loopback. Actual offline Chromium URL constructor accepted the 36 ordinary cases but returned TypeError for all 18 scoped addresses. Short reproducer: `http://[::1%25lo]:8427/fixture`. That is not a remote host bypass, physical IPv6 reachability measurement or production vulnerability. It violates the local smoke guard's browser-representability/fail-before-browser purpose: some syntactically unacceptable Chromium destinations got through Python validation.

Approve minimal source change in the existing `local_url` condition: reject a percent-bearing parsed host before calling `ip_address`, with comment describing unsupported scoped IPv6 in Chromium. Ordinary unscoped IPv6, alternate IPv4 loopback, localhost, HTTP(S), exact returned input and existing safe diagnostic remain unchanged. No extra module, PBT package, random seed, URL parser service or public runtime behavior introduced.

## Verification

Candidate test blob `5c4d4a26fdafee20549e7c7427c39f1344b788e7` (only this preamble hunk, disjoint from other reviewers' separate body/output changes):

- Repeated identical 3162 cases: 36 accepted, 3126 refused, zero mismatches. All 36 accepted values parsed correctly as local HTTP(S) in actual offline Chromium's URL constructor; no navigation.
- Direct candidate script startup for the three scoped forms with a deliberately missing Chromium executable returned exit 1 and exactly the URL configuration diagnostic before reaching executable validation/browser entry. Unscoped 127.0.0.1, localhost and [::1] with the same nonexistent executable progressed to the existing Chromium-specific diagnostic, proving valid local URLs are still accepted in startup.
- Actual ordinary candidate smoke against same unchanged local static export on an ephemeral loopback server passed desktop 1440, mobile 390 and narrow 320 (exit 0), all original interactions, fonts/assets and no page/network error.

This is bounded representative enumeration, not proof over arbitrary URL strings or all browser engines. No real remote destinations were contacted, no SLAY commands run, and no new dependencies or runtime build needed. Retain the already proven finite UI checks rather than duplicating the other reviewers' test changes.
