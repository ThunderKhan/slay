# 17 — Layout composition

[Pinned skill](https://github.com/ThunderKhan/dua-studio/tree/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/01-design/layout-composition) read in full. Canonical website/design.md supplies context. No rearrangement of original Prized composition.

**Applied:** All four miniature cards had clipped content/labels at normal and enlarged root sizes. Change fixed 156px height to min-height, wrap keyboard key strip, refine Results line height (19→17px, unchanged 11px text) and Age & size padding/gap. These are separate from flexible workflow grid and functional theme changes.

**Verified:** Actual isolated Next build/typecheck, Chromium 320/375/768/1100/1440 × 100%/200% root (10 cases, 40 cards). Normal sizes all exactly 156px and original widths, scrollHeight=clientHeight. Enlarged intrinsic heights 197–275px, no inner/outer card clipping. Before/after viewed; original artwork, copy, and order preserved.

**Integrated reflow follow-up:** At 200% root text, benchmark/safety headings and metric label clipped in narrow viewports. Added min-width-zero and anywhere wrapping to h2s; benchmark value/label flex row wraps when constrained. Normal heading/metric rects and individual text lines identical at 320/390/768/1440; all targeted 200% cases contained, production compile/types passed. No reduced font size.

**Integrated root-size follow-up:** Hero ecosystem list and search scope 20-mark visualization exceeded containers at 320/390 with 200% root text. Bound grid items to tracks and wrap labels; keep decorative gaps physically stable and allow scope captions to reflow. At 320, hero 313→280px and scope 188→176px; 390 hero 352→350px. All eight 320/390/768/1440 × 100%/200% browser cases passed with contained marks/labels. All eight normal-size target screenshots pixel-identical. No font reduction.
