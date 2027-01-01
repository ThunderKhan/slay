# accessibility — actual keyboard, target sizing, axe and visible focus

- Full pinned [accessibility skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/16-accessibility/accessibility/SKILL.md) (blob `22a244430f890fe44cbd7a50590d5cbf8528c77b`), [WCAG.md](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/16-accessibility/accessibility/references/WCAG.md) (`a0bd65fa7494eda0147c6d7bf82bd57e7f5e72ce`) and [A11Y-PATTERNS.md](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/16-accessibility/accessibility/references/A11Y-PATTERNS.md) (`6d500efb3eb2c714565e8a39be86feecfcda9ad5`) read completely. Reviewed exact SLAY `1291fb20d269805266a14c6531a9ddcec6d41637`; connector comparison from accepted final performance `b48606c4d88b2341bb20c85ceca1031d3776568c` changes only audit tracker.
- Disposition: **applicable; one localized named keyboard-scroll region and visible inset focus correction, plus measured manual/automated audit.** Genuine actual browser, not a mockup or WCAG certification.
- No Lighthouse CLI/DevTools audit exposed. The existing pinned lock already includes locally installed axe-core 4.14.1, so ran actual local axe with WCAG2/2.1 A/AA, WCAG2.2 AA and best-practice tags, without installing a tool or sending the page externally. Chrome's accessibility tree, keyboard and actual pixels supplement automated checks; no physical screen-reader or Safari/Windows high-contrast device claims.

## Baseline actual audit

Guarded loopback-only static Next 16.5.3 production export, Chromium 158.0.8127.0; fresh contexts, reduced-motion preference, 320×700, 390×844 and 1440×900 CSS px; local exact preview/security headers emulated. Eight full forward/reverse keyboard traversals (all three widths at 100% and 200% root-size; 320/1440 at normal size with forced colors), 942 reached focus events (57–61 each direction depending on width). Hit-tested visible portion of each focused control and computed keyboard focus styles: **zero entirely obscured nodes, zero missing computed focus indicators**, no viewport horizontal overflow, page errors or attempted off-origin requests. This is a bounded check of overlap/style, not proof every computed ring is visibly rendered; the targeted dry-run example raster exposed the difference below. Actual axe target-size passes at each width. Some link rectangles are <24 px high, but are text links or have spacing exceptions; do not shrink or redesign the source geometry to chase a blanket 44px guideline. Existing semantic skip link, landmarks, keyboard tabs, live failure/retry behavior, reduced motion and literal manual/copy alternatives reinforced by prior exact [web-quality-audit](../15-performance/web-quality-audit.md) and [performance validation](../15-performance/fix-layout-shift.md).

| Exact baseline axe result | 320 | 390 | 1440 |
|---|---:|---:|---:|
| Passed rules | 55 | 55 | 55 |
| Violation rules (not number of nodes) | 3 | 2 | 2 |
| Incomplete rule requiring human review | 1 | 1 | 1 |
| Inapplicable rules | 36 | 36 | 36 |

- `label-content-name-mismatch`: same three output rail buttons at all widths. Inspected actual full Chromium AX tree: primary bold visible titles **Terminal**, **JSON**, **JSON stream** are the exact button names; distinct quoted explanatory lines are explicit separate descriptions (“Review candidates locally”, “Read structured results in a script”, “Read matches one at a time”), with correct pressed states and decorative ordinal/icons excluded. Prior chosen concise title/description semantics deliberately retained rather than duplicating explanatory text in the name merely to silence a generic rule. This automated warning remains reported, not called a passed rule; speech-control/real AT verification remains outside local capability.
- `landmark-unique`: two install-command scrolling regions share an identical accessible name. Sent exact nodes and recommendation to the separate screen-reader-testing owner, who is working on the installer panel boundary/region naming; not a fix by this source patch.
- `scrollable-region-focusable`: at 320 the real Security dry-run literal horizontal code region lacks explicit tabindex and programmatic name. In modern tested Chromium only, browser automatic keyboard focus does reach it (Tab 38 despite DOM tabIndex -1), and ArrowRight can reveal the 68px remainder. At 390/1440 this auto Tab stop is absent because text fits. Do not claim a current Chromium keyboard failure: reliance on automatic focus and missing explicit region identity are the concrete portability/semantics issue. A targeted real focus raster also proved the existing external outline clipped completely inside this card's overflow-clip, despite computed 2px focus CSS.
- `color-contrast` incomplete on 8 nodes at 320/390 and 7 at 1440 (obscured code, non-text glyphs and actual overlap cases). No failed contrast rule was returned; forwarded exact affected selectors/reasons to the separate WCAG reviewer for manual contrast review rather than asserting these passed.

## Exact narrow repair and verification

Single [bands.tsx](../../src/components/bands.tsx) hunk, base `f1727ce1412d7950b211794220b336b55b112a58` → `1e6be3e18bda86a46d9f3c519de284d019aefd33`: add `tabIndex={0} role="region" aria-label="Dry run safety example"` to the already scrollable read-only Security pre; use the existing inset `focus-visible:outline-offset-[-4px]` pattern on that specific pre. Preserve existing literal, card, typography, color, size, other controls, actual art and source composition. No new script/dependency/animation. The intermediate attributes-only build cleared the axe scroll rule but focused/idle whole-card PNGs at 320 were pixel-identical, proving the outer cue had clipped. The final inset candidate passed full `npm run check` (lint, typecheck, Next static production build), then fresh actual local browser tests at 320/390/1440 against saved baseline captures.

| Actual before/after condition | 320 | 390 | 1440 |
|---|---:|---:|---:|
| Client / scroll width unchanged, px | 280 / 348 | 350 / 350 | 640 / 640 |
| Candidate actual Tab step | 38 | 38 | 42 |
| Candidate ArrowRight horizontal progress, px | 68 | 0 (content fits) | 0 (content fits) |
| Tab exits to next Linux control, Shift+Tab returns | Pass | Pass | Pass |
| Named region in computed AX tree | Pass | Pass | Pass |
| Inactive example crop pixels identical before/after | Pass | Pass | Pass |
| Focus cue actual visible inset card raster (2px cream outline) | Pass | Pass | Pass |
| Targeted axe scrollable-region-focusable after change | No violation | No violation | No violation |

The final 320 focus/idle card diff covers (2,41)–(278,209), 1,754 changed pixels; examined actual rendered screenshot showing clear full inset outline. The other viewport actual focus rasters visibly changed too; candidate computed offset -4px and 2px cream outline all three. Command text remains read-only; no shell execution. The other two baseline axe rules remain in the isolated candidate, as documented and coordinated above. No off-origin requests or page errors, no unrelated layout/brand/core/ref or deployment changes. Exact integrated revalidation still required. Not a complete WCAG conformance, physical AT, target spacing survey for all browsers, or live-hosted audit.
