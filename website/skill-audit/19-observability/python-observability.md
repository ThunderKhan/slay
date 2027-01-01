# python-observability

- Catalog pin: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/19-observability/python-observability/SKILL.md` (5d3b9c844469926164d349be4f91fa80d6e3d927); full skill and `references/details.md` (3cc3a05c93c72a1e5bba98ef0078229b710a337e) read.
- Exact website baseline `9a97120e92ad1156f7f823b97a56b45ee4a77500`; 32 checked runtime/config/test/assets/header inputs unchanged from previously accepted SEO candidate ed82584e.
- Disposition: applied diagnostic/context principles to the only website Python file, `tests/browser-smoke.py` (baeb8ff867101871c3d9e644474b3515fd3a118c). Existing local observability adequate for the current tested scope; no new telemetry, dependency or code change.

## Actual applicable evidence

The website is a static Next export. Python serves the locally built export for optional QA, and Playwright runs a finite, intentionally browser-local smoke test. There is no persistent Python service, request chain, database or production user telemetry. The current 474-line script already emits a unique run screenshot directory (local correlation without a user/session ID), explicitly flushes async clipboard ordering, per-viewport layout/font diagnostics and PASS statements, reports selected viewport and failure context for network errors/failed requests, and asserts on local fragment and image failures. The local-origin guard reports bounded resource type and normalized origin rather than indiscriminately logging external URL path/credentials. Normal browser page errors, HTTP 4xx/5xx, failed requests and unexpected origins fail assertions; intentional clipboard rejection and local wordmark failure are separately verified and not treated as unexpected production errors. Assertion traceback serves a developer running the test; output evidence is per-run and isolated. Existing README accurately states local/trusted browser requirement, no-sandbox and clipboard permissions, and the origin guard's redirect reporting limitation (not a security sandbox).

The existing category 16 full committed smoke and subsequent SEO acceptance are the verified positive baseline; no duplicate build. Additionally ran five actual negative configuration invocations of the exact script (Git blob independently checked), using synthetic values, no browser start, data/network access, or screenshot output. Every case exited 1, empty stdout, single expected stderr line:

| Negative input | Exact diagnostic |
|---|---|
| Synthetic URL username/password | SLAY_SITE_URL must be an HTTP(S) loopback URL without credentials. |
| Scoped IPv6 literal | SLAY_SITE_URL must be an HTTP(S) loopback URL without credentials. |
| Empty screenshots parent | SLAY_SCREENSHOTS must be an existing writable directory. |
| Empty Chromium override, valid temp parent | SLAY_CHROMIUM must be an existing executable file. |
| Python optimized (-O) | Browser smoke requires Python assertions; run without -O or PYTHONOPTIMIZE. |

Credential-like test values were not echoed in the diagnostics. Existing 10-category negative fixture evidence also distinguishes 503 failures, isolated screenshot evidence and unexpected direct origin/redirect behavior; no fresh external or injected failure run was needed here.

## Pattern disposition

- Structured logging/severity: human-readable local run information and contextual assertion failures fit a finite developer smoke job, with expected simulated faults explicitly separate. No demonstrated log-parsing or cross-process correlation problem warrants Structlog or a new schema.
- Correlation/bounded cardinality: unique screenshot child and known finite viewport/scenario names provide run context. No user IDs, arbitrary metric labels or distributed request chains are collected.
- Golden signals (latency, traffic, errors, saturation): actual finite QA error/resource/layout evidence, and separate category 15 local performance observations. No live Python service means there is no production service latency/traffic/saturation dataset to invent or monitor; do not conflate benchmark fixture results with live production metrics.
- Tracing/metrics/timed operations/alerting: no distributed Python service or operational telemetry need established. Adding Prometheus, OTLP exporters, JSON log collection, dashboards or alerts would expand dependencies and expose new data/service paths without a demonstrated problem.
- Verification: use exact approved static artifacts, existing smoke exit/assertion invariants and per-run evidence; distinguish expected injected negative outcomes from health checks. No guarantee that every future failure is diagnosed, and no field or production observability certification.

No provider, telemetry exporter, network calls, new dependency, credential or sensitive-data collection, change to runtime/test code, native command or core work. If a live Python backend is explicitly added in the future, re-evaluate safe logging fields, bounded metrics and correlation/tracing at its actual service boundaries.
