# Python anti-patterns — website scope

- Skill: `07-backend/python-anti-patterns`, full [pinned checklist](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/07-backend/python-anti-patterns/SKILL.md) (blob `ee62f8c14f15fbcb5b83d9d0417ef72b53416d72`).
- Audited website commit: `8f62ba7c616ee3839404ced773dbb81da255ed01`.
- Result: not applicable to deployed backend; local Python browser-test checklist reviewed, no demonstrated defect requiring change.

## Actual architecture

The full, non-truncated Git tree contained 139 website blobs, exactly one Python file (`tests/browser-smoke.py`, `50474617dacf7a7b7f51d3299e5afdec088cc84d`), no API/server/backend directory, and no authored Next route handler. `next.config.ts` explicitly sets `output: "export"`; `package.json` runs Next/TypeScript/ESLint, not a Python service; Vercel configuration supplies response headers only. The README's Python http.server command is a loopback-only development convenience for inspecting the exported files, not a deployed application.

## Applicable local test checks

- Read the whole Python smoke script. Its local copy matched the immutable blob; an AST-only parse succeeded (957 AST nodes, zero function declarations, zero try/except blocks, one `with sync_playwright()` context). No test or installation command was executed for this review.
- The test uses environment configuration for URL, screenshot output and optional Chromium executable, with a local default. It has no credential, embedded secret, DB connection, runtime request client, retry layers, API input/ORM types, application business logic or async function to which the corresponding checklist entries apply.
- Browser contexts and browser are explicitly closed on successful completion, with the Playwright context manager surrounding the run. Errors and HTTP responses >=400 are collected, not silently swallowed; assertions fail the smoke check. Stopping at the first failed assertion is appropriate for this fail-fast test runner, rather than reporting a successful production batch.
- This is direct browser integration, not over-mocking. It checks 1440/390/320 widths, three OS selections, exact pinned command digests and copied bytes, expanded command wrapping, keyboard synchronization, three output modes, four benchmark values, narrow menu, named navigation, image decoding and visible overflow. It deliberately does not execute Slay, probe its filesystem operations or infer backend behavior.
- The loop variable `os` shadows the imported module after its last actual use. It is a minor readability concern, not a currently demonstrated runtime fault; keep this separate from the backend checklist instead of generating unrelated churn. No authored public Python APIs or collections with exposed type contracts to annotate.

No API/retry infrastructure, settings library, Pydantic/ORM, Python runtime dependency, service or new framework is justified by the actual site. Core Blood/Python installers, benchmark scripts outside `website/`, and a review of test-harness hardening are outside this skill's authorized website scope. The static build did not need rerunning because there is no source change.
