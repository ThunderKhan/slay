# better-typography

- Category: 03-typography-color
- [Pinned skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/03-typography-color/better-typography/SKILL.md), read completely; relevant spacing/sizing, wrapping/punctuation, variable fonts/OpenType, reporting and CSS cheat-sheet read.
- Measured baseline: `9482ee7988815eada5c7272b714fca473f1ba357`; candidate hues/copy coordinated on the shared branch at `d68f7fe0ba4a9ebdc91fbc27a6e6a4b6874f03c6`.
- Verdict: scoped HIGH typography defect fixed and verified.

| Severity | Location | Before | After | Why |
| --- | --- | --- | --- | --- |
| HIGH | `website/src/components/hero.tsx` hero lede; `website/src/components/install.tsx` closing lede | Fluid rem-clamped body font with fixed 28px line-height. At 200% root, 34–35.25px font on 28px leading; successive text rectangles overlap 14–15px. Visible overlap at narrow phones. | `max(28px,1.47em)` line-height, matching the existing semantic lede-leading ratio with a 28px lower bound. At 200%, 49.98–51.81px leading gives 7.98–8.81px separation. | Wrapping body copy must not overlap on enlarged text. Relative leading respects font size; the lower bound preserves the existing Prized paragraph geometry exactly at ordinary root size. A universal unitless change would alter the approved normal composition, so the measured relative bound is the deliberate exception. |

### Verification

Before/after in real Chromium, 100% and 200% root size at 320, 390, 768, 1440px, for both paragraphs (16 cases). At 100%, font sizes remain respectively 17/17/17.715/18.992px and leading stays exactly 28px, with identical line counts and paragraph heights. At 200%, neither paragraph's measured text rectangles overlap; preceding/following content can reflow naturally. Inspected `slay-type-before-hero.png`, `slay-type-after-hero.png`, `slay-type-before-closing.png`, `slay-type-after-closing.png` from actual rendering. Compiled both Tailwind class changes in an isolated Next production build; compile, TypeScript, static export and actual compiled-browser measurements at all four widths/two root sizes passed. Closing lede class change was coordinated with the separate installer-copy owner.

Existing hierarchy is intentional: desktop display H1 70px, ordinary H2 approximately 56px, card H3 24–28px; normal body face is locally loaded Zalando at weight 400, display at 500. The enlarged editorial closing display is a deliberate source-specific closing treatment, not a subordinate body heading. Existing local mono/code and illustrative component faces remain; no font swap. Embedded examples use their compact role and the previously repaired workflow code font remains ≥13px. Semantic heading markup and contrast belong to their separate accessibility/color skills; no blanket changes to existing measured spacing, pending benchmark numeric alignment or installer structure. No unverified claim of complete type-system conformance; this record identifies and verifies the substantive overlapping-text repair only.

**Integrated single-command follow-up:** New closing instructional example was 7.14px on 320px phones due fit-to-width formula. Use rem-scalable 13–15px clamp and safe wrap. Exact content unchanged. Actual build and 12 Chromium 320/390/600/768/1024/1440 × normal/200% cases verified all 155 non-whitespace glyphs inside panel; normal desktop 15px/150px height unchanged, enlarged 26–27.35px. No clipping, no installer or clipboard logic change.
