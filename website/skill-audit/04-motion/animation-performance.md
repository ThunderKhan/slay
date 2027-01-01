# Animation performance

- **Source:** Dua Studio `.agents/skills/04-motion/animation-performance/SKILL.md`, commit `c2fc3c756c7ecfb97a51db1412050cfadb475b69`, blob `c7dd441dde8d597c877e851ed9f9601249351591`; read completely. No bundled references beyond the upstream metadata. No external scripts, service, library or telemetry.
- **Exact baseline:** `0455379fb1350817963a4bb5c2e242ba2ff885d2`; all 29 website source/config/test/asset blob hashes verified against the immutable production export used for comparison.
- **Scope:** actual site animation properties, real browser behavior and runner-local DevTools tracing. Preserve the imported visual hierarchy, katana identity, measured benchmark values and 28-second shimmer motif. Not a claim of mid-range device frame rate or comprehensive cross-browser acceleration.

## Animation inventory and findings

| Motion | Original driver and properties | Finding / disposition |
| --- | --- | --- |
| Benchmark proportions | CSS transition, flex-grow, 300ms ease-out | Layout on each transition frame. Replace with translated dotted right overlay over a solid left region clipped to the same row. Keep the four strata, actual values, labels, same 0.25rem separator and 300ms ease-out. |
| Hero/closing pixel wings | CSS shimmer keyframes, mask-position, 28s infinite | Paint work while visible; both wings' clocks ran continually even when offscreen. Preserve visible effect and initial motif; only pause out of viewport or when document hidden. |
| Setup-card reveal | One-shot IntersectionObserver; CSS opacity/translate, 700ms | Compositor-friendly properties; no frame-by-frame React state, reveals once. No change. |
| Installer Copy feedback | CSS scale keyframe 300ms | Composite-friendly; actual copy feedback preserved. No change. |
| Link arrows | CSS transform 200ms | Explicit small transform transition; no change. |
| Reduced motion | CSS overrides and motion-safe variants | No active animation / transition under reduce. Retained. |

The baseline local Chromium normal-preference 1.2-second visible-hero interval recorded 20 Paint and 107 RasterTask events, yet no such activity under reduce in the same scripted interval. The baseline four shimmer animations used mask-position rather than transform. Retaining its exact visible animation means its active paint cost remains; do not convert it to unrelated pulse or claim compositor-only shimmer. Avoid unnecessary motion in unseen regions. The baseline benchmark Current→Prior selection recorded 22 layouts (32.606ms of Layout trace duration) vs one layout under reduced motion. The original flex-grow property was the diagnostic cause, not a guessed device or cosmetic concern.

## Implemented changes

1. In `widgets.tsx`, keep the 1.75rem-high bar, colors, dots, exact values and spacing. A crimson base is uncovered left of the translated dotted overlay; its 0.25rem white border preserves the original gap. Offset is exactly share × (total drawable width minus 0.25rem), not share of the wrong total. The gap uses rem, so normal 4px and enlarged 8px match the old flex layout. Use transform-only transition and mark the purely graphical strip aria-hidden; separate text labels still communicate the data.
2. New `wings.tsx` is a tiny client enhancement on the original wing div, with an IntersectionObserver and a document visibilitychange listener toggling one attribute; no timers, frame-loop state updates, animation reset, external services or new library. Start with the original static pattern and paused clocks even before hydration, in no-JS mode and when IO is unavailable. Under no-preference existing original mask-position keyframes and 28s duration remain; only CSS animation-play-state toggles. Below 640px original wings stay hidden. Reduced motion still disables animation.
3. `hero.tsx`, `install.tsx` swap the decorative div for Wings with the same class/aria-hidden markup. `globals.css` adds pause/run state within the existing no-preference block, leaving all original silhouette, mask, animation keyframes and reveal unchanged.

## Real verification

- Candidate production compilation, TypeScript and static export passed.
- Compared actual baseline and candidate graphic row rectangles at 320/390/768/1440px × 100%/200% root text × all four benchmark strata (32 checks). Max difference across row widths, original left width, separator location, right width and height was **0.0077px**. At 320 Current row width 246px, base 2.8594px solid/6.8594px start of dotted baseline vs 2.8640/6.8640px candidate; 1440 Current row 636px, 7.4844/11.4844px vs 7.4795/11.4795px. Real 320/1440 Current/Prior cropped screenshot comparison retained the same red/white/dotted visual treatment (79.0–79.5% exact pixels reflecting subpixel antialiasing of the dot raster; not a pixel-identical claim). Exact data and labels unchanged.
- Actual rapid interrupted selections Current→Prior→Study1→Current in consecutive requestAnimationFrame intervals showed running CSS transform transitions, selected states and correct final settled transform (no animation left); reduce disables it. No fake performance benchmark data was created.
- Candidate local DevTools trace on a real Current→Prior user click (normal preference, both wings offscreen) recorded one Layout (0.862ms) vs baseline 22 (32.606ms) in sampled trace. 1.2s settled offscreen idle recorded zero layout, style recalculation, paint or raster events; both wings' animation objects remained paused. These are runner-specific observations, not universal timing or a phone/GPU claim.
- Actual page starts with hero running at duration 28s and closing paused clock 0; hero mask and both clocks freeze when scrolled to benchmark. Scrolling back resumed from approximately 1583.26ms to 1599.93ms within 35.4ms elapsed, not reset. Closing runs only when its section is in view. Visible actual mask position progresses; paused mask position stays exact. Actual headless secondary tab remained visibilityState=visible, so a controlled hidden visibilitychange event fixture separately verified pause and resume (not a claim of physical-device tab lifecycle). Mobile hides wings; reduced motion no animations; no-JS and IO-unavailable keep static initial motif with paused time 0 and no reveal hiding. No changes to application core, approved terminal, release boundaries, branch or deployment.

Remaining limitation: true mid-range mobile/Safari compositor throughput and physical OS tab visibility were not measured. The on-screen original decorative shimmer intentionally retains its mask-position paint cost; no will-change promotion or unsupported universal FPS promise.
