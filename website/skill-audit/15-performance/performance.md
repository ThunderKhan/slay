# performance

- Catalog pin: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/15-performance/performance/SKILL.md` (913a36c6ad869d530053f20fd05698804cb24e3e), version 2.0; full skill and measurement workflow `references/MEASUREMENT.md` (1b15702d186016b9f0cf8e77cdff2c2d836e2313) read. No production telemetry requested; no external measurement/provider.
- Baseline: exact `5f0d48d5ea06199a339aeb8b97ad93abc1aa0737`. Matched all 31 runtime/build/test/asset input Git blob hashes against its verified immutable Next 16.5.3 export.
- Disposition: one measured resource-delivery fix, awaiting shared integration; no design, native core, dependencies, deployment, cache, or telemetry change.

## Measurement conditions and baseline

Actual static export served from a disposable HTTP loopback Python server; Chromium 158.0.8127.0 headless through Playwright/CDP; fresh context and disabled cache per trial, blocked service workers/off-origin requests. Public static page with no account or consent state. No native installer, remote URLs or user data were accessed. Three baseline and three candidate navigations each for mobile viewport 390×844 with 4× CPU throttle, 200,000 B/s download/upload and 150 ms latency, and desktop 1440×900 with 1× CPU/no network throttling. Periodic wait after load and fonts-ready (1.2 seconds), then scroll to footer and preview and wait (0.5 + 1.3 seconds) without clicking any navigation. Results from navigation/resource timing and source files; not a browser performance-trace or Lighthouse score. Companion Core Web Vitals work uses separate diagnostic lab trials; field data unavailable, hosting/CDN behavior and production p75 unverified.

All six baseline runs downloaded the following resource bodies (after equivalent idle/scroll, no actual user navigation):

| Signal | Baseline | Candidate | Evidence |
|---|---:|---:|---|
| Unrequested own-route RSC data, all six | 63,625 B | 0 B | `/__next.__PAGE__.txt` 63,336 + `/__next._tree.txt` 289; fetch initiator, not user click |
| Resource/document entries incl. no-body route probe | 17 | 14 | Resource Timing after scroll; all runs |
| Total body bytes after idle/scroll | 1,081,949 B | 1,018,049 B | All six each; includes small generated CSS/JS differences, not solely attributed to prefetch |
| JS body / estimated gzip level 9 | 521,141 / 157,557 B | 521,293 / 157,601 B | Files + local uncompressed response |
| CSS body / estimated gzip level 9 | 45,596 / 10,408 B | 45,169 / 10,348 B | Files + local uncompressed response; no source CSS change |
| Font bodies | 201,160 B | 201,160 B | Zalando 38,368 B, Ubuntu 21,184 B, Inter 141,608 B; JetBrains unloaded |
| SVG bodies | 81,024 B | 81,024 B | Wordmark 2,352 B, terminal asset 78,672 B only once despite two lazy images |
| HTML body | 169,403 B | 169,403 B | Navigation response |
| External resource requests | 0 | 0 | Local-origin guard, no blocked attempts |

Actual Python server responses are uncompressed; gzip numbers are separate file-content estimates, not observed CDN transfer. Estimated gzip for total requested bodies was 468,191 B baseline and 456,107 B candidate; RSC data estimated gzip 12,069 B baseline. Body figures exclude per-request HTTP overhead. Baseline mobile at load+1.2s was 1,018,324–1,018,613 B (RSC page piece arrived after scroll); desktop already had 1,081,949 B. Candidate had 1,018,049 B at initial and post-scroll on all six. The 1.5 MB overall, 300 KB compressed JS and 100 KB compressed CSS starting guardrails are met in this bounded comparison; not a universal performance score. Font total exceeds the 100 KB starting target: Inter is used in lower sample/demo panels; no proof that changing or subsetting the approved fonts improves the measured text LCP, and the original typography is a user requirement. Do not replace them based on bytes alone. LCP imagery is not demonstrated as a bottleneck; terminal image is lazy with explicit width/height; logo is small and already preloaded. Existing local variable WOFF2 faces use font-display swap; duplicate font preload markup resolved to one fetch per loaded font. No remote font, third-party scripts, database, or distinct internal next destination.

Navigation load-event durations were variable: baseline mobile median 5,576 ms [5,508–6,070], candidate 7,076 ms [5,942–11,869]; desktop baseline 944 ms [861–2,804], candidate 770 ms [634–1,032]. Shared runner timing is noisy even after coordinating runs, and the timestamps do not establish speed improvement or regression attributable to the change. This is a deterministic resource-delivery reduction, not a latency or user CWV claim.

## Cause and fix

One actual route `/` contains existing Next Link instances for the same root and the page's own anchors. During the passive baseline test they prefetched the already displayed route data (desktop initial idle, mobile by idle/scroll), plus a no-body root probe. The installed Next app-router Link implementation only observes visible links when prefetch is enabled; `prefetch={false}` also skips pointer/touch prefetch intent. There is no useful next page to warm in advance.

Change only `src/components/chrome.tsx` (base 751523fcddb99954e26e5592e61adc330f986080 → candidate f6cb827e26837fdbe510e880d327d588dcb6c7bd): set `prefetch={false}` on the existing Brand root link and install fragment CTA, conditionally for hash destinations in desktop/mobile nav and footer Next Links. The existing native #platforms anchor does not receive the prop, and external GitHub links retain their previous behavior. No href, content, focus handler, class, component, font, artwork, native command, or dependency changed. No speculation/prerender, service worker, CDN changes, or arbitrary lazy rendering.

Isolated candidate with exact source inputs and existing dependency versions passed `npm run check` (lint, typecheck, static Next production export). Equivalent six cold navigations plus passive scroll all showed **zero** route-data requests; every requested image/font body unchanged. Focused actual keyboard navigation on both baseline and candidate at 390 and 1440: header Install preview → #install, mobile disclosure (closed after selection) or desktop main nav Preview → #preview, footer Benchmarks → #benchmarks, header SLAY home → empty fragment and scrollY 0. Each link was explicitly focused, Enter activated it, then target visible below sticky header. Target top coordinates before/after were identical (390: 79.875, 79.984375, 79.90625; 1440: 80.09375, 80.296875, 80.359375), with no page errors or off-origin requests. Both named SLAY home links remained. Exact shared revalidation remains required.

The existing motion-performance improvements are unchanged: previous measured transform-only benchmark bar and paused offscreen/hidden Wings shimmer, reduced-motion behavior (04 animation-performance audit); no new runtime animation. Static same-route prefetch was the isolated reproducible resource issue. No RUM/CrUX, live host protocol, response compression/cache/edge hit rate, or universal device claims.
