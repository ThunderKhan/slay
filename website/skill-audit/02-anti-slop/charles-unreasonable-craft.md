# charles-unreasonable-craft

- Category: 02-anti-slop
- Source: [pinned skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/02-anti-slop/charles-unreasonable-craft/SKILL.md), read completely, plus `references/verification.md` and `references/critique.md`.
- Audit baseline: `12a843751c8e740f83eef280dbf505b10b48139c`.
- Verdict: verified localized craft fix; not an award-jury assessment or a redesign.

## Observation → impact → correction

The actual imported workflow card “Start with a dry run” scaled literal CLI instructions down to fit instead of allowing them to reflow. At 320px the 7.63px type was visibly too small to read. A technical product should not hide its main interaction in miniature type. Considered retaining the forced fit (reject: unreadable), horizontal scrolling (reject: hides instructions), and preserving command content at a readable floor with natural wrapping (chosen). The existing 13px example-code size family is the lower bound; the original 14.5px upper bound, leading ratio, monospaced face and existing card/section rhythm are retained. Change only the pre's classes in `website/src/components/bands.tsx`. Comment lines may wrap; command strings, comments, colors and product evidence are unchanged.

| Viewport | Original font size | Revised |
|---|---:|---:|
| 320px | 7.63px | 13px |
| 360px | 9.11px | 13px |
| 390px | 10.22px | 13px |
| 768 / 1100 / 1440 / 1920px | 14.5px | 14.5px |

## Verification

Isolated Next.js production compile, TypeScript and static generation passed. Real Chromium tested seven widths (320, 360, 390, 768, 1100, 1440, 1920px), plus doubled root sizing at 320/390/1440. All ten cases retained the literal text exactly; each pre's scroll and client dimensions matched, and the full pre remained within its card. Desktop height stays 231.75px and original widths and 14.5px type remain identical. Phone height grows only to make readable wrapped lines fit. Inspected captures: `slay-craft-before-320.png` and `slay-craft-after-320-100.png`; also captured 390 and 1440. Normal and reduced-motion site behavior were not changed by this static layout fix.

## Scope and prerequisites

The approved Prized-derived composition and established SLAY system take precedence over starting a new visual direction. No new asset, animation, invented evidence, color or typography family was needed. The skill's referenced sibling `interface-craft` is not present in the pinned Dua Studio tree. No external generator, credential search, package install, or third-party script was performed; verification used the already-authorized local build and Chromium. This is a focused self-critique and verified repair, not a fresh award-jury critique, full animation-by-animation assessment, or claim that the website meets an award bar. The six concurrent audit workstreams are preserved.
