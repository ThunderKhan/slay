# vercel-optimize — bounded static-preview review

- Skill: [pinned full instructions](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/15-performance/vercel-optimize/SKILL.md). Read the observability-first doctrine, data-collection prerequisites, Observability Plus limitation, and recommendation/voice guidance.
- Scope: [exact website baseline `5f0d48d5`](https://github.com/ThunderKhan/slay/tree/5f0d48d5ea06199a339aeb8b97ad93abc1aa0737/website). This is the existing local static-preview audit, not a request to alter billing, link a worktree, or investigate a live deployment.
- Applicability: **partial; no change recommended.** Traffic- and cost-ranked Vercel optimization is not evaluated without scoped production signals, a 14-day route window and the deterministic candidate gate. No project metrics, Observability Plus entitlement, usage, contract or cache-result data were collected; no claim that telemetry is unavailable at the account itself. No external collector scripts, CLI linking, deployment, paid feature, or settings change.

## Relevant traffic-independent facts

- [`next.config.ts`](../../next.config.ts) has `output: "export"`; [`package.json`](../../package.json) locks Next.js **16.5.3**, React/React DOM 19.3.1. All exact build, runtime, asset and QA input blobs are unchanged from the verified security build.
- Inspected that retained clean local static export: 34 files, **1,343,470 raw bytes** in total; the HTML output is `index.html`, `404.html`, and `_not-found.html`. No API route path or source-map/native binary artifact. The home document resolves local hashed Next JS/CSS chunks, preloads the local Zalando and Ubuntu fonts and wordmark, and uses the local 78,672-byte terminal capture. These are artifact sizes, not actual transferred bytes, speed, bills or user measurements; they do not justify a Vercel cost recommendation without production signals.
- [`vercel.json`](../../vercel.json) contains six narrow preview/security headers including `noindex, nofollow`; it has no blanket cache-duration override. Do not mark the unversioned HTML, local logo, capture or font filenames immutable across source changes; no evidence warrants custom cache TTL here. Do not infer actual CDN cache results from the local Python test server.
- Prior exact clean lint/type/static build and three-width local browser checks are retained; these verify function and asset loading, not field LCP, INP, cache hit rate or runtime spend. Relevant shell/terminal operations remain outside the website scope.

## Result

No metric-backed candidate was launched or ranked. Server-function duration, ISR, origin-data cache, cold-start and middleware optimization are not established opportunities for this static preview. Retain the reviewed Vercel security/preview configuration and the approved Prized-derived design. A separate authorized live optimization audit would first need exact project/team scope and route-level signals; only then compare latency, cache, traffic and cost observations to a candidate. No speculative runtime services, caching, dependency changes, or savings claims.
