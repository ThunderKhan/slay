# Python error handling — actual browser QA failure semantics

- Skill: `07-backend/python-error-handling`, full pinned [SKILL](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/07-backend/python-error-handling/SKILL.md) (`41214dab84b84df78724236a0da61e7a6209aa8a`) and [advanced examples](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/07-backend/python-error-handling/references/details.md) (`64f6611d90648362561b7c7e90c6516415594e57`).
- Baseline website commit: `8f62ba7c616ee3839404ced773dbb81da255ed01`; exact existing static export from this revision, all 38 non-ledger website blobs hash-checked against the complete Git tree.
- Result: a real false-success condition in the optional local browser smoke check corrected. Website runtime/layout unchanged.

## Scope and reproduction

There is no deployed Python backend, authored API route or production batch-processing endpoint. The only authored website Python file is `tests/browser-smoke.py`. Error handling is still relevant there: a smoke test must fail clearly when an expected resource fails, rather than assert success because the browser substitutes a fallback.

Read the complete exact smoke file (blob `50474617dacf7a7b7f51d3299e5afdec088cc84d`). It recorded uncaught JavaScript exceptions and HTTP statuses >=400, but not transport-level failed requests, and merely printed the Zalando availability boolean. The final PASS line claimed all fonts and network errors had been verified. Three original runs against one unchanged static export, using a disposable loopback HTTP server, real Chromium, ephemeral output directories and no executed shell commands from the page:

| Controlled fixture | Original exit | Observed |
|---|---:|---|
| Unchanged static export | 0 | 1440, 390, 320 all passed; font boolean true |
| Return only invalid bytes with HTTP 200 for Zalando WOFF2 | 0 (incorrect) | All three widths printed font boolean false, then PASS fonts |
| Close only the Zalando WOFF2 connection without HTTP response | 0 (incorrect) | All three widths printed font boolean false, then PASS fonts and network |

## Narrow change

Collect Playwright `requestfailed` events with browser failure reason and URL. Check page/network failures immediately after initial network idle/font readiness and retain the end-of-scenario check. Read actual named FontFaceSet statuses from the document, not a fallback availability boolean; assert that the three used roles (Zalando, Ubuntu Mono, appFace/Inter) exist with status `loaded`. JetBrains Mono is declared but unused in the current page; do not force a load or create a false failure for it. Diagnostic assertions include the viewport scenario and actual status dictionary or response/failure tuples. Keep failure-fast test semantics, original successful interactions, screenshot output, commands and runtime page unchanged. No catch-all, custom exception hierarchy, retries, Pydantic or partial-batch abstraction is needed in this small test harness.

## Verification

Proposed body-only smoke blob `12156fb49762566803eeaa4e8c288cbed041ab00` was tested against that same static export, without rebuilding or running SLAY:

| Test | New exit | Evidence |
|---|---:|---|
| Unchanged output, 1440/390/320 | 0 | All original interactions passed; all three actual roles loaded; unused JetBrains Mono unloaded |
| HTTP 200 malformed Zalando | 1 | desktop + required local fonts not loaded + zalando:error |
| HTTP 200 malformed Ubuntu Mono | 1 | desktop + required local fonts not loaded + ubuntuMono:error |
| HTTP 200 malformed Inter | 1 | desktop + required local fonts not loaded + appFace:error |
| Aborted Zalando connection | 1 | desktop + page/network errors + net::ERR_EMPTY_RESPONSE + exact local font URL |
| Missing Zalando, HTTP 404 | 1 | desktop + page/network errors + (404, font URL), transport aborted |

Every negative fixture was intentionally isolated and failed before copy/interaction tests; normal smoke still verifies all existing behavior at three widths. Independent incoming configuration/optimized-assertion guard changes concern only the script preamble; this patch concerns its per-page body and can combine without overwriting those changes. No new website dependency, core/installer change, deployment, external service, or production build.
