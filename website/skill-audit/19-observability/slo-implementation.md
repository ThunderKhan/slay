# slo-implementation — distinguish local quality gates from service reliability

- Source: [pinned complete skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/19-observability/slo-implementation/SKILL.md) and [additional patterns](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/19-observability/slo-implementation/references/details.md). Reviewed user-facing SLI, objective/contract distinction, error budgets, multi-window alerting and review requirements.
- Baseline: [exact `9a97120e`](https://github.com/ThunderKhan/slay/tree/9a97120e92ad1156f7f823b97a56b45ee4a77500/website), only audit index changed from accepted DevOps revision. Existing static, protected, noindex source-build preview, without an approved production service target or observed real-user request denominator.
- Result: **not applicable as a production SLO implementation; retain useful pre-release quality gates.** No fabricated availability/latency percentile, reliability score, contract, error budget, alert, instrumentation or monitoring deployment.

## What is actually verified

- Website lint/TypeScript/static optimized Next.js 16.5.3 export on the exact latest metadata runtime; 33/33 build/runtime/config/QA input identities, no assets or core changes.
- Previously accepted actual browser smoke at 320/390/1440: local document/links/assets, 36 exact clipboard copies, async success/failure order, delayed denied-copy geometry and manual recovery, keyboard/navigation and wordmark fallback. Latest metadata-only build paired at 390/1440 has identical body text and pixels, new truthful metadata, preserved noindex and no page/off-origin errors.
- Separate [Core Web Vitals](../15-performance/core-web-vitals.md) documents bounded local synthetic observations including variability, not field p75 or a production service latency indicator.
- The [DevOps status review](../18-devops/gh-fix-ci.md) observed an external Vercel deployment rate-limit status. It is a build/deployment blocker, not a measured user-request error, published-site availability result, or reason to create a new service objective.

## Why a service-level objective is deferred

The website has a single static export; it does not operate an API, authenticated account flow, database/write durability path or application telemetry collector. Deployment-protected access is intentional. No real production request denominator, window, latency samples, eligibility rule, agreed target, paging responsibility or incident policy was established. A successful local test count is a discrete release-quality gate, not the proportion of successful user requests over 28 days. No-data and intentional protected responses must not automatically become either success or service outage. A failed deployment is likewise separate from user-facing request availability.

Once a public release is actually approved and operated, a separately authorized reliability review could define valid document/critical-asset fetch success among eligible requests, and a measured user-perceived latency distribution under stated device/network conditions. Define exclusions, time window, target and minimum sample before calculating an error budget; never count preview auth or malformed requests blindly. Use observed signals and ownership before choosing multi-window alert thresholds. Do not collect command clipboard contents, native scan paths, secrets or unrelated user data to measure a static page.

For this audit preserve the verified local build/functional/preview-security gates and the release noindex protection. No Prometheus/Grafana, instrumentation, telemetry service, external data collection, quota retry, deployment, dependency, native core or source change.
