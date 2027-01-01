# React view transitions — navigation and state audit

**Skill:** [react-view-transitions, pinned complete source](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/react-view-transitions/SKILL.md), blob `665db73fe55b2504d1123857f14606472cdefd0a`. Read implementation audit workflow, Next.js integration, CSS (including interactivity/reduced-motion) and pattern references at the same pin. Runtime checkpoint `0455379fb1350817963a4bb5c2e242ba2ff885d2`; immutable production export. Actual source hashes and exact package/config blobs verified: Next 16.4.6, React/ReactDOM 19.3.1, `output: "export"`; no view-transition configuration. Those are source facts, not a claim about the availability of every API/browser version.

## Step 1: Navigation and pattern map

The sole authored App Router page is `src/app/page.tsx` with `layout.tsx`, globals and favicon. The production export also has framework-generated not-found/404 artifacts, not a second product view. Searched all links, routes, `useRouter`, router pushes/replacements, explicit Suspense/loading boundaries, deferred state, shared image/card pairs, and persistent chrome.

| Real navigation or state | Where | Relationship / continuity | Decision |
| --- | --- | --- | --- |
| SLAY logo / | Header/footer brand (chrome) | Same landing/home | Native link; no forward/back or shared-element morph |
| #preview, #workflow, #benchmarks, #install, #main-content, #platforms | Desktop/mobile header, skip link, footer resource links | Same-document anchor navigation | Immediate scrolling/focus and persistent DOM, not a route transition; no page-level snapshot |
| External GitHub project, license, PR, docs, contract, pinned benchmark reports, installer guide | chrome, hero, bands, widgets, install | Different origin, not an owned destination view | Normal link; no cross-document transition or fabricated intermediate page |
| Terminal / JSON / JSON stream examples; OS tabs | ports, install | Lateral local state, not a deeper route | Immediate accessible selected state and exact corresponding literal content; no directional slide, no default crossfade |
| Benchmark run selector | widgets | Fixed list of distinct observations, selected detail | List identity unchanged; existing scoped proportional change reviewed separately. Keep exact values/host/report immediately synchronized, no shared snapshot, reorder or count-up animation. |
| Mobile menu, full command disclosure, clipboard feedback | chrome, install | Immediate local state/disclosure/confirmed outcome | Clear selected/expanded/live text; existing CSS/native behavior is sufficient. No Suspense, route, async fetching or layout morph needed. |
| Setup reveal | widgets, CSS | Scroll-visibility reveal of content already present in static HTML | Not Suspense/data loading. No ViewTransition/revalidation. |

All five prioritized patterns considered: (1) no list-to-detail/shared-element relationship; (2) no authored Suspense fallback/content pair to animate; (3) no list reorder/filter requiring keyed animated identity; (4) local state changes exist but are immediate purposeful readable controls and have no unmet spatial-continuity need; (5) no authored multi-page/hierarchical or sequential route navigation. A lateral state does not justify directional movement, and the main skill explicitly permits `default="none"` for lateral cases. The reference's view-transition snapshot interactivity caveats matter especially to copy and fast keyboard selectors; no browser snapshot should freeze them merely for visual decoration.

No persistent-element isolation names, layout wrapper, CSS `::view-transition` pseudo-elements, additional dependencies, experimental flags, `startTransition`, or hydration requirements added. No new view-transition reduced-motion override is necessary without active view transitions; normal existing CSS reduced-motion suppression remains in place.

## Step 7: Browser verification of the chosen no-transition paths

Actual local production export, Chromium with an instrumented call-count wrapper on the native `document.startViewTransition` (supported in this browser, wrapper forwarded any invocation; count stayed zero). Browser served only local assets, no external navigation requests.

- 390px normal motion (mobile menu) and 1440px reduced motion (desktop navigation): Preview → Workflow → Benchmarks navigated to exact same-document hashes; header and main DOM node identity remained unchanged, one document navigation entry, all three destinations retained approximately 80px top clearance (390px: 80.219, 79.984, 80.141; 1440px: 79.953, 79.875, 80.016). Mobile menu closed after selecting each link. Install preview → browser Back → Forward restored the two hashes without replacing header/main or navigating a second time.
- Keyboard Windows selection updates both actual install tab groups, output End/Home activates JSON stream then Terminal, prior benchmark selection displays the f31fe51 report link. Native view-transition calls = 0, computed named view-transition participants = 0, main/header identity preserved. No page errors or failed local assets in either case.
- JavaScript-disabled 390px static page: workflow heading/initial dry-run content remains present and readable with opacity 1, footer Workflow anchor changes hash to #workflow. No new JavaScript-only navigation or appearance requirement introduced. Interactive client controls still require JavaScript, not an assertion that they operate without it.
- Prior exact-runtime gesture/opportunities audit already verifies literal Windows command wrapping, copy cancellation, actual clipboard bytes and output keyboard state without animation.

**Disposition:** no source edit. Neither route transitions nor React ViewTransition dependency/config/feature changes serve this one-page, install-first landing right now. Existing transition implementation is appropriately scoped to its functional effects. Record the actual route/state map and evidence, not unsupported API/browser claims or blanket compatibility certification. If a future real list/detail, async view or multi-page flow is added, reassess the pattern and actual installed React/Next/browser versions using the skill's implementation + CSS workflow then.
