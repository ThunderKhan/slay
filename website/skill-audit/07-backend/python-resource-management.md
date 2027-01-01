# python-resource-management — deterministic browser QA cleanup

Read the complete [pinned Dua Studio resource-management skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/07-backend/python-resource-management/SKILL.md) (blob `6f9d63b942bbe416253aedee5a03d955f7b57671`) and full advanced reference (blob `a1f1775a20bd150d9e227df8540cf346e2fd8be8`). Scoped to actual website checkpoint `8f62ba7c616ee3839404ced773dbb81da255ed01`, sole optional Python helper `website/tests/browser-smoke.py` original blob `50474617dacf7a7b7f51d3299e5afdec088cc84d`. Website is static; no server DB/pool, streamed remote response, file-handler lifecycle or backend transaction to redesign. Native Blood process and bootstrap are separate.

## Demonstrated gap and localized correction

The smoke helper acquires Playwright with a context manager, but obtains Browser/BrowserContext via direct assignments and invokes `ctx.close()` and `browser.close()` only at the end of the successful assertion path. A failure in a later acquisition, navigation, assertion or screenshot skips explicit graceful browser/context shutdown and relies on outer Playwright transport teardown. This is a missing orderly cleanup path, not evidence of a leaked OS process. Source inspection of the locally installed Playwright sync API confirms both `Browser.__exit__` and `BrowserContext.__exit__` call their own `close()`; Playwright context manager stops outer connection separately. No artificial resource abstraction needed.

Mechanically use `with pw.chromium.launch(...) as browser` and an inner `with browser.new_context(...) as ctx` per existing viewport iteration; indent the existing body and remove exactly the two success-only explicit close statements. Browser must close after all contexts, outer Playwright after browser, each failure should propagate. Candidate blob **`fc00fc65a10d8fc325e0ae7e26b32cddbcba8ed1`** against original above. This changes only the QA lifecycle, never production website, selected platform, copied payload, assertions, screenshots, test URL or launch flags. Coordinate by applying this mechanical wrapper to the final combined smoke helper after other owners' independent hunks; do not overwrite their latest assertions or resource/path refinements.

## Verification

Read-only local Python execution, all test doubles held in memory (no actual browser, screenshot output, filesystem mutation, network, or native cleanup). Execute exact source/candidate with substituted `playwright.sync_api` fake clients whose calls record acquired resources and can inject deterministic failures. Original failure trace reaches only outer Playwright exit whenever inner test errors; candidate executes proper nested closures:

| Forced location | Original explicit closure | Candidate ordered closure |
| --- | --- | --- |
| browser acquisition fails | Playwright exit | Playwright exit (no Browser acquired) |
| context acquisition fails | Playwright exit | Browser close → Playwright exit |
| page navigation raises | Playwright exit | Context close → Browser close → Playwright exit |
| first real H1 assertion fails | Playwright exit | Context close → Browser close → Playwright exit |

All four original failure types propagated in candidate (no suppression), actual recorded traces compared with expected exact arrays. Machine-compared AST of the entire original loop test work (excluding the explicit success-only close) against candidate inner body, plus original loop target and iterable: **exact identity**. Separate test-only AST substitutes the assertion work with a lifecycle marker: all desktop/mobile/narrow iterations enter and close their respective context once each, then browser close, then Playwright exit. No assertion modifications. This verifies resource-lifecycle logic and uses the exact supported library context protocol, not a claim of physical browser-process behavior or a new full browser check. Run existing integrated real-browser smoke after composing the independent QA patches.

**Disposition:** one small demonstrated QA-only cleanup repair using the native context manager idiom. No untrusted examples executed, new dependency, publication, ref, external service, core, release or production website changes.
