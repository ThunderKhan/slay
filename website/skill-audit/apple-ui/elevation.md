# Apple-inspired UI — elevation and shadows

- User-supplied `Apple-Inspired-UI-Specifications(1).md`, complete 297 lines read, specifically sections 1 and 7–8. This is a reference recipe, not a universal Apple standard. Preserve the actual SLAY/Prized composition and use elevation only where it communicates a real layer.
- Exact reviewed SLAY website `42a22925b32f73546ea8cb0bac0e6bc54b628135`; comparison to accepted `59381cd23d60a84e684d2b11f46203afd4804c98` changes only the 12 Agent Workflows records and audit index, so the actual immutable Product export is the baseline.

## Surface review and decision

The existing design deliberately uses surface contrast, thin borders and rails instead of floating cards. Source review of CSS/header/hero/install/workflow/miniatures/ports/benchmark sections and actual normal rendered page found **zero** active box shadows. Workflow illustration cards, platform support, code/terminal captures, Setup rail cells, benchmark and output panels are passive or composite surfaces; ordinary small buttons/links already use real semantic actions, fill/hover and independent focus. Do not make those whole panels falsely look clickable, decorate dark graphite with imperceptible black shadows, add stacking shadows, or replace existing crimson focus/contrast.

One real exception has distinct layering: the already functional mobile menu is a white, absolutely positioned overlay below the sticky header. It overlays the white hero rather than pushing it down, but its bottom border alone could visually conflate it with underlying content. The scope is the overlay as a transient light layer, not its individual links or a whole clickable card; the resting recipe applies, not the hover elevation or scale recipe. No desktop header shadow or hover response is introduced.

Approved unique hunk: `website/src/components/chrome.tsx` base blob `f6cb827e26837fdbe510e880d327d588dcb6c7bd` → isolated candidate `3c71ff6942aae3ad2015a59d0c046f287bde6f24` adds only the direct box-shadow class to the existing mobile `menuPanel`:

```text
[box-shadow:2px_4px_12px_0_rgba(0,0,0,0.08)]
```

This specifies one neutral black layer (2px X, 4px Y, 12px blur, zero spread, 8% opacity), not the multi-layer Tailwind shadow preset. Border, overflow cap, placement, focus, close behavior, markup and copy remain unchanged. No transition, transform, hover shadow or new token/dependency. Forced colors may suppress decoration; the actual border and keyboard outline remain independent.

## Evidence

Before source integration, tested the recipe as an exact temporary style-only prototype on the actual immutable page and an actual opened menu, not a designer mock. With reduced motion at 320/390/768 normal CSS px and 390 at 200% text size, the element hit stack confirmed the mobile overlay covers the white hero. Panel rectangles before/after were identical (respectively 320×262, 390×262, 768×262, 390×502), anchored at header bottom. Document width/scroll unchanged. Actual screenshot differences extended only a restrained band around the overlay edges, with visually local layer separation in the 390px paired crop: sample below the border changed white → (242,242,242) at +1px, (245,245,245) at +3px, (252,252,252) at +9px and returned to white by +15px. No image or passive panel changed. Existing underlying lede color #685F60 has normal contrast 6.19:1 on white, 5.53:1 on the observed shadowed near-white, and 5.19:1 even against fully composited 8%-black white (#EBEBEB); existing crimson focus #A51D35 remains 7.43:1 against white. These bounded checks are not an overall contrast certification.

All four normal/enlarged prototype contexts retained real keyboard Tab focus on the first mobile nav link, the same 2px solid crimson outline, and actual Escape dismissal with focus restoration to Menu. At 390px forced colors, Chromium suppressed the shadow entirely, retained black border and independent 2px system focus, and yielded pixel-identical screenshots with/without the temporary style; all five contexts preserved rect/width/scroll and no page errors/off-origin requests. No hover-only interaction or accessibility promise was added.

This worker's receipt is explicitly **prototype rendered verification plus isolated source blob**, not a separate compiled-source or integrated acceptance claim. The root-coordinated single final build must verify the class generates the exact effective shadow, same normal/enlarged/forced behavior and narrow short-viewport scroll/focus containment alongside other approved Apple refinements. No duplicate build or deployment initiated here. No changes to passive panels, palette, native TUI/core, release facts, external service or refs.
