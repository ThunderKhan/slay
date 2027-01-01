# 01 · Algorithmic art

- Guide: ThunderKhan/dua-studio, .agents/skills/01-design/algorithmic-art/SKILL.md at c2fc3c756c7ecfb97a51db1412050cfadb475b69.
- Upstream reference: anthropics/skills at 719bc4d770751e89b8937629f83a2f87bcdef070; Apache-2.0; repository-local partial static guidance.
- Website baseline: c82927c01642f0461a3d6be70cfff81f1a94590c.

**Applicability.** The full guide is about generative rather than static art: deterministic parameters, deliberate composition, color harmony, reproducibility and efficient rendering. The existing imported pixel ridge is already algorithmic: a bounded 180-column interpolation of a fixed profile. It neither needs random seed variation nor a new gallery or p5.js dependency; those would interfere with the actual imported layout and approved SLAY identity. The omitted templates, Anthropic-branded canvas UI and remote script examples were not used. Existing hero shimmer and the reduced-motion override remain untouched.

**Finding and minimal change.** The generated ridge used 180 separately painted SVG paths. At narrow widths, anti-aliasing along adjacent same-color rectangles produced visible vertical hairlines down the otherwise solid dark transition. Join the exact same subpaths into one compound SVG path with the same paint. This preserves original coordinates, interpolation, silhouette, viewBox, responsive dimensions and aria-hidden decorative treatment; it reduces the path element count from 180 to 1 and eliminates those seams. No new imagery, palette or interaction.

**Verification.** Clean npm ci and npm run check (lint, typecheck, static production build) passed. Chromium rendered the original and candidate static exports at 1440, 390 and 320px with reduced motion. In every case, the concatenated path coordinates and element bounds were identical; the reduced-motion computed pseudo-element animation was none. Screenshot differences are reported rather than described as pixel-perfect:

| Width | Changed pixels | Max 8-bit channel delta |
| --- | --- | --- |
| 1440 | 191 / 208,800 (0.0915%) | 1 |
| 390 | 2,285 / 37,830 (6.0402%) | 46 |
| 320 | 1,842 / 31,040 (5.9343%) | 46 |

Visual inspection at 390px confirmed that the differing pixels are the rasterized joins: the prior narrow ridge had faint vertical seams and the joined path is solid underneath the same dotted silhouette. This is a focused craft correction, not new generative artwork or a new theme. No runtime, approved terminal artwork, commands, benchmark claims, sections, or website navigation changed.

**Result:** candidate fix for integration; independent combined review pending.
