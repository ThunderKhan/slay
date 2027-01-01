# python-testing-patterns

- Catalog: `ThunderKhan/dua-studio` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/10-testing/python-testing-patterns/`.
- Read full `SKILL.md` (4fe8a4245c55e9e79e70b5f75ab387e2349f91dc), `references/details.md` (bf296f1634742776817e8cfbb5800927b72855d2) and `references/advanced-patterns.md` (da186a91e60c44339a28ddb3b6ce478b7d23af64): AAA, meaningful coverage, fixtures/teardown, parameterization, mocks, error paths, temporary paths, async tests, CI and coverage. No reference examples were executed.
- Exact website audit baseline: `f8983588bd01f0d61245ed851ac0116bb0439bce`.
- Disposition: **fix a reproduced screenshot-artifact isolation defect in existing optional Python browser smoke**, without adding a Python framework or changing website/runtime source. Separate testing owners retain their own behavior-test hunks.

## Evidence and scope

The current 7164ba4812b7298cf335f333af1d589298e0ac3a `website/tests/browser-smoke.py` already uses Playwright context managers around the browser and each viewport, creating independent contexts, recording page/response/request failure events, checking explicit positive assertions, and validating local URL/output/browser configuration before starting Chromium. Its `__debug__` gate prevents optimized Python from silently dropping assertions. Those are good fixture cleanup and failure-propagation properties; no service/database fixtures, automatic retries, Hypothesis or pytest migration is justified by this small browser QA tool. Never convert a failing behavior into an expected pass. Other coordinated 10-testing work adds actual missing interaction/negative fidelity cases.

A concrete artifact isolation gap remained: all runs wrote six fixed screenshot filenames directly into the configured `SLAY_SCREENSHOTS` directory (by default a shared temporary directory). A repeat or parallel run could overwrite older evidence; an early failure could leave previous flat PNGs with no distinction from new results. This is directly relevant to the user's multi-agent verification, not just a preference about naming.

Before changing the optional configuration contract, inventoried the exact tree and searched 40 tracked scripts/config/source and operational README/AGENTS/design/source-import docs for `SLAY_SCREENSHOTS`, `slay-prized-`, and `browser-smoke.py`; no fetch failures. The only matches were the test file and website README. No tracked workflow/script consumed the six flat filenames. The other active QA owners confirmed that their prior temporary verifier scripts can adapt to the reported run folder and have no owned hunk conflict. The output parent remains user-supplied, and the filename format within a run stays unchanged.

**Reproduction:** ran the genuine exact baseline test on the verified identical local static export with a disposable output parent containing a pre-existing `slay-prized-desktop.png` sentinel. All three existing smoke viewports passed, but the sentinel was replaced with generated PNG bytes and six flat output images appeared. This proves actual overwrite of a same-name pre-existing file, without exposing or modifying real user files.

## Minimal applied fix

- Existing `website/tests/browser-smoke.py` base 7164ba4812b7298cf335f333af1d589298e0ac3a → candidate 3ac6e6fd54754464677c19576fc0d9e3a61bb327. Import standard-library `mkdtemp` alongside `gettempdir`. After all existing config validation, create an independently named `slay-browser-smoke-*` child within the existing supplied/default output parent, fail explicitly if creation is impossible, print its path before launching the browser, and use it as the existing `output` Path. No change to viewport loops, assertions, captures, image data or cleanup. Retain the child intentionally as QA evidence, rather than auto-deleting screenshots the user may want.
- Existing `website/README.md` base 98fb7126a5f630ace9be467bac884a02d47331c2 → candidate 80f24ab4e82fef42b570038ced9cdc9c176d4d34. Clarify that the existing writable directory is the output **parent** and that each run prints its own unique screenshot subdirectory. Thus explicit user configuration remains the chosen location; the nested artifact layout is documented rather than silently introduced.

The reusable standard-library temporary directory allocator is a narrowly applied fixture-isolation pattern. No global test settings or application dependencies introduced; no percentage coverage claim. Test-generated screenshots are separate between runs, but still use the existing useful readable names inside their own directory. Prior or parallel output is never deliberately truncated or deleted by the changed test. A run that aborts before captures logs its own path, so an empty/partial folder is not confused with a prior success.

## Actual verification

The unchanged exact website runtime was available as an already verified static export, with all 32 tracked runtime/config/test/asset paths and hashes previously independently matched to the source baseline. No redundant Next build or package install needed for this harness-only change.

Ran the candidate against that genuine local export using the provisioned Chromium and Python Playwright:
- 1440×900 desktop, 390×844 mobile and 320×700 narrow all passed the original full smoke: layout, loaded fonts, exact copy/inspect, synchronized platform tabs, output controls, paired benchmarks, anchors, images and no observed page/network errors.
- One run folder was printed under the explicit disposable parent; all six expected PNG names appeared inside it. The pre-existing flat same-name sentinel remained byte-identical.
- Deliberately served a synthetic local HTTP 503 early failure under the same parent. The candidate failed nonzero with the expected page/network error including 503 and printed a **different** run subdirectory. The failed child contained no PNGs, all six previous successful PNG SHA-256 hashes remained identical, and the original flat sentinel remained untouched. This demonstrates distinct repeated success/failure evidence; no claim of an actual simultaneous multi-process stress benchmark is made.
- The two disposable proof parents were cleaned up after verification, not any pre-existing repository/user files. The verified original site/export was not modified.

No website runtime patch, installer invocation, native scan/deletion, external service/registry call, production secrets, framework migration, deployment, ref update or new screenshot contents were involved. The parent coordinates these additive test/README hunks with the other verified changes, and final combined verification should read the printed run path rather than assume flat filenames.
