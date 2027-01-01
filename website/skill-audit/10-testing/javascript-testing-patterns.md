# javascript-testing-patterns

- Catalog: `ThunderKhan/dua-studio` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/10-testing/javascript-testing-patterns/`.
- Read the complete `SKILL.md` (9102d72c46491ba9b36886fc10603e4583e524d9) and `references/advanced-testing-patterns.md` (b3df847319e08dab0177bfcf07d6459e22ca3ba0), including unit and async tests, mocks/DI, integration, role-based component tests, fixture isolation, timers, coverage and failure paths. Examples were not executed.
- Exact baseline: `f8983588bd01f0d61245ed851ac0116bb0439bce`.
- Disposition: **added a focused durable behavior regression for stale asynchronous clipboard results and OS switches, using the existing browser-smoke harness.** No application source, dependencies, installed tools, native core or QA package changes. Owner coordination keeps denial/manual-copy recovery and keyboard tests separate from this change.

## Actual test gap

The site's principal user action is copying the exact reviewed one-paste install command. Existing `website/tests/browser-smoke.py` (7164ba4812b7298cf335f333af1d589298e0ac3a) exercised successful copy, exact digests, expanded inspect, synchronized OS tabs, output modes, benchmarks and layout/asset checks. It did not retain a case for delayed clipboard promises settling *after* a user chooses another OS, or for the older of two rapid clicks settling last with the opposite result. Those are actual React control and user-feedback contracts, not hypothetical service behavior.

Current `install.tsx` (028ca7cb795b2667e00350f17ba1b230227a1726) intentionally tracks request sequence, clears timers, filters feedback by command value and keys the panel by selected OS. A late success or rejection must not appear to confirm or block an unrelated newer action. The existing implementation passes; this is regression preservation, not a claim of a newly observed UI bug. Its clipboard call cannot cancel a browser write already submitted; the test validates feedback and selected command, not an unsupported guarantee that old native clipboard writes can be undone.

## Applied test design

The test-only candidate `website/tests/browser-smoke.py` (fa3b8cc89b506b062cc89655a12a98e9cbec2c4b) adds `verify_copy_ordering(browser, url)` and calls it before the existing three viewport cases. The test uses real rendered React in an isolated new Chromium context, local-origin request allowlisting and a narrowly scoped fake for native `navigator.clipboard.writeText` to control promise completion deterministically. It never actually writes a clipboard via that double. Actual visible/accessible feedback, aria-selected platform state, panel code literals and request arguments are asserted with role-based queries. The isolated context disposes the double/cookie/test data on completion; no production timers or code are replaced, and no arbitrary sleeps or retries hide a failure.

Three behavioral cases (six queued mock writes):
1. Queue two Windows requests then pick Linux from the closing selector. Verify both panels switch to the new exact command; a stale Windows success and stale Windows rejection leave both panels neutral.
2. Click twice on the same current Linux panel. The more recent success must remain authoritative if the earlier write subsequently rejects; no stale failure status.
3. Reverse the outcomes: latest failure remains visible if the old write later succeeds. No false “Copied” marker or stale success and the untouched closing panel remains neutral.

These cases apply the skill's AAA, explicit asynchronous dependency mocks, semantic queries, actual observable state, error/edge coverage and cleanup. The existing local static build workflow remains more direct than adding a second Jest/Vitest/jsdom stack solely for this one-page app. API/DB test examples are not applicable; no backend exists. No unmeasured coverage-percent claim is made.

## Actual verification and negative controls

The read-only exact site's immutable static export was independently built during the previous category. Verified all 32 current runtime/config/test/asset path/blob SHA1 pairs against those source files: no differences. The new isolated ordering case passed on actual Chromium against that exact export.

To prove the two rapid-order assertions detect regressions (rather than just recording successes), ran the very same helper against two **separate temporary copies** of the static output with one precise compiled guard removed in each:
- Removing only the obsolete-rejection guard failed as expected at `Older rejection replaced latest success`.
- Removing only the obsolete-success guard failed as expected at `Older success replaced latest failure`.

The expected assertion reasons were verified, not just any failure exit. Those synthetic mutants were never published, both disposable copies were discarded, and the verified original chunk remained byte-identical. No source/runtime guard was actually weakened.

Ran the full test-only candidate with the genuine unchanged export and already provisioned Chromium/Playwright: the ordering regression passed, followed by all existing 1440×900 desktop, 390×844 mobile, and 320×700 narrow smoke cases. Each reported all eight sections, loaded required local fonts, exact real clipboard copies, synchronized selectors, output modes, benchmark interaction, local image/anchor checks, and no observed page/network errors. Screenshots were temporary QA results. No redundant Next build was needed because this patch only adds optional Python browser-test coverage.

No actual launcher shell command, native SLAY scan, file removal, user data, remote service, mock of a product backend, package install, deployment or ref update was performed. Existing visual presentation and actual command bytes remain untouched; the coordinated owner will independently re-run the combined smoke after merging the test additions.
