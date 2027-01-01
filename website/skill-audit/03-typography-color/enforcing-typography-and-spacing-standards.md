# Enforcing typography and spacing standards

- **Source:** Dua Studio `.agents/skills/03-typography-color/enforcing-typography-and-spacing-standards/SKILL.md`, pinned commit `c2fc3c756c7ecfb97a51db1412050cfadb475b69`, skill blob `a1543aa3f73eb2e7168f03e160b9b58f9837e256`. Read all guidance and the bundled examples and FAQ. Its relative parent method is absent from the pinned tree; no `.hamster/` in SLAY, and no external service was called.
- **Baseline:** shared website `d68f7fe0ba4a9ebdc91fbc27a6e6a4b6874f03c6`; actual local production export verified matching the website runtime/config/assets/test blob hashes except the two separately verified `better-typography` lede line-height candidates. No UI code was changed for this skill.
- **Finding (process, not visual defect):** the existing comprehensive `website/design.md` defines font faces, roles, sizes, weights, leading, tracking, surface colors, content/gutter variables and section rhythm, but `website/AGENTS.md` had only the generated Next.js compatibility note, so future coding agents were not directed to the design standards. The skill's goal is durable, checkable rules. Use the existing path-scoped agent instruction file as the local enforcement point rather than duplicating the full design system or adding a third-party method dependency.

## Actual typography and spacing evidence

From real Chromium DOM/range measurements at 100% text (320, 390, 768, 1440px viewport widths), all 25 headings use Zalando, including 500-weight editorial headings and compact 600-weight illustration/footer labels. The 20 visible paragraphs of at least 40 characters use Zalando or Ubuntu Mono, weight 400, with body 13–16px and ledes 17–18.992px. The actually loaded local faces were Zalando, Ubuntu Mono and appFace. No horizontal document overflow at any tested viewport. The source-defined editorial role tokens and existing 14px/15px text rhythm are deliberate.

| Width | H1 size/leading | Primary H2 size/leading | Hero lede size/leading | Hero line lengths (characters, trimmed) | Output band / setup top padding |
|---:|---|---|---|---|---|
| 320 | 40 / 40.6px | 34 / 34.68px | 17 / 28px | 28, 29, 29, 32, 25 | 59.43 / 64px |
| 390 | 40.01 / 40.61px | 34 / 34.68px | 17 / 28px | 35, 41, 33, 35 | 59.43 / 64px |
| 768 | 50.81 / 51.57px | 41.91 / 42.75px | 17.72 / 28px | 67, 79 | 71.91 / 77.44px |
| 1440 | 70 / 71.05px | 55.99 / 57.11px | 18.99 / 28px | 67, 79 | 104.00 / 112px |

At 1440, supporting marketing lede lines top out at 79 characters, the regular paragraph measure remains bounded, and the long source prerequisite caption reaches 102 characters rather than losing required technical details. Desktop band tops range 104–132px and setup card spacing uses its established 20–26px gaps. At 320–390 widths, short lines follow available space rather than artificially enforcing a minimum character count. The existing `--s-band-y` clamp and section-specific ratios provide distinct group spacing. The separate Better Typography result addresses a real enlarged-lede overlap; do not duplicate that patch.

## Applied

Append a succinct `Typography and spacing` section to `website/AGENTS.md`, outside and byte-for-byte preserving the Next.js-generated block. Link the single design source and actual CSS tokens; spell out preserved local font roles, heading weights and token usage, reasonable desktop line measure with explicit narrow/mobile and technical exceptions, real viewport/doubled-text and WCAG2.2 text-spacing verification, contrast targets, and evidence for deliberate spacing exceptions. Keep the shared source composition, no foreign face/scale, no arbitrary redesign, no new runtime dependencies.

The change is instructions only; browser baseline checks are evidence for the rules, not a claim that every possible text-spacing override or control meets WCAG. The category's other agents own runtime changes and final integrated validation. No generated files, external publication, application core, branch or terminal UI changed.
