# 08 · spatial-rhythm

- Full pinned Dua Studio skill: `.agents/skills/03-typography-color/spatial-rhythm/SKILL.md` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69` (skill blob `9ad485f1608449f10cf8442f66d77fc4c77144c0`); accompanying MIT license (Copyright 2026 Dragoon) and upstream metadata read. Upstream `Dragoon0x/taste-skills` at `bb8bf6b8bb0b56160ca34846158286855c6f091d`.
- Source checkpoint `bd9a0ebb025d9633f09e968444d74cf030f6ea46`. Reused the immutable production export of exact `9482ee7988815eada5c7272b714fca473f1ba357` plus the independently verified glyph-only better-colors candidate. Compared `website/src` and `website/public`: the only other runtime source delta through `bd9a0eb` is the age-filter graphic in `bands.tsx` (same 22px bar + 10px gap + 18px tick row), which had separate actual responsive verification in [charles-color-analysis](charles-color-analysis.md). The later glyph-only change cannot affect section or chip geometry (118 × 34 actual CSS px in all tested states). No redundant build and no unreviewed script execution.
- Scope: vertical transition and within-section visual grouping; earlier [design-spacing-rhythm](design-spacing-rhythm.md) checks horizontal edges, footer links, resize round-trip and text spacing. Keep the actual Prized composition and SLAY identity. Do not rewrite spacing to force a nominal generic 8px grid.

## Actual section rhythm and density

Measured with Chromium on local production export at 320, 390, 768, 1440 CSS px and both 100% and 200% root text (eight combinations); inspected an eight-band contact sheet at mobile and desktop. All eight section boundaries share a contiguous edge with no accidental gap/overlap, no horizontal document overflow and no page errors. The hero's skyline intentionally meets the first dark band; full-width dark/light alternation and final crimson close provide a deliberate editorial break rather than arbitrary card spacers.

Representative actual normal-text CSS-pixel measurements (rounded):

| Viewport | Hero heading→lede / lede→build panel / installer→metadata / metadata→ecosystems | Interior band padding, top/bottom | Band heading→content | Setup card padding / related-content gap | Capture→miniatures | Closing heading→lede / lede→installer |
| --- | --- | --- | --- | --- | --- | --- |
| 320 | 23 / 39 / 30 / 56 | 59–69 | 27–34 | 22 / 22 | 39 | 22 / 38 |
| 390 | 23 / 39 / 30 / 56 | 59–69 | 27–34 | 22 / 22 | 39 | 22 / 40 |
| 768 | 23 / 39 / 30 / 56 | 72–84 | 33–42 | 25 / 22 | 39 | 22 / 47 |
| 1440 | 23 / 39 / 30 / 74 | 104–121 | 44–56 | 32 / 20–26 | 39 | 22 / 56 |

- The shared fluid band base (`--s-band-y`) and intentional source multipliers are the macro spacing system. Smaller template-specific differences express component proximity, not random one-off card shapes. Headings stay close to explanations, larger groups breathe, distinct editorial bands separate with more whitespace than connected elements. Setup uses its equalized grid rhythm and 1px dividers; five functional cards plus the horizontal capability row at desktop preserve the source. Dense command, output and measured evidence groups are more compact than prose; no new decorative empty cards are justified.
- All four miniatures have 14px frame-to-card-title separation and 4px title-to-caption gap; at enlarged root text these become 28px and 8px. Normal frames retain 156px minimum height; actual intrinsic contents expand rather than compress at 200%. The safety example shares a baseline with its explanatory column at desktop, stacks below it at narrow widths with clear separate spacing. The closing CTA follows the same tighter related-copy / wider action sequence rather than an unrelated extra banner.
- At 200%, the principal inner bands' padding expands to 119–162px, heading→content gaps to 45–59px, setup padding 32px; these are purposeful text-relative increases, not accidental normal-text gaps. No reflow clipping is inferred solely from exterior measurements; scope/age, keyboard and text-specific prior checks provide their own evidence. The actual normal and enlarged measurements preserve group relationships; all eight bands remain readable and contiguous.
- The skill's 40–60% whitespace heuristic is not an area-coverage requirement for this long, device-responsive page. Exterior vertical pad alone is not total whitespace: it excludes side gutters, intra-card space, line leading and intentional negative space in the real terminal image. Do not add empty height merely to hit a percentage. The existing diagnostic has already checked alignment and purposeful visual density; no evidence of a spacing defect requiring a visual redesign here.

**Disposition:** reviewed / no runtime change. No arbitrary token, layout, padding, color, text or TUI modifications. Not a pixel-level clearance or accessibility conformance claim for a new theme or untested viewport; verified vertical rhythm in the stated layout matrix and source lineage.
