# better-accessibility

- Source: [pinned skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/16-accessibility/better-accessibility/SKILL.md), blob `e882d3cb0aee1ed4beb2f8f85a03b8ed79aedd9b`. Read the complete skill and all seven local references: reporting, semantics/ARIA, focus/keyboard, hit areas, forms, motion/zoom, screen readers. No skill scripts or external audit services ran.
- Reviewed website at `1291fb20d269805266a14c6531a9ddcec6d41637`: its runtime/QA is byte-identical to accepted 15 build `b48606c4d88b2341bb20c85ceca1031d3776568c` (only audit tracker differs).
- Disposition: **Applicable, one localized CSS correction.** The category's separate keyboard/AX/contrast reviewers cover their own domains, rather than claiming redundant or untested assistive-technology coverage here.

## Finding

| Severity | Location | Before | After | Why |
| --- | --- | --- | --- | --- |
| High, resolved in candidate | [Global stylesheet](../../src/app/globals.css), hero display heading, four workflow-card headings, closing heading | At a 320 CSS px viewport with 200% enlarged root type and the WCAG 1.4.12 text-spacing override, meaningful text ran past the viewport or existing clip boundaries. Hero “Keep what matters.” extended from x −34.39 to 354.42; closing heading x −20.78 to 340.78. Four workflow-card headings also clipped. | Apply max inline-size and emergency word wrapping only to the hero/closing display heading and hero inline spans, plus emergency word wrapping for setup-grid h3. The original balanced layout and words remain unchanged when they fit. | 1.4.12 Text Spacing / 1.4.4 Resize Text / 1.4.10 Reflow stress combination must not lose content. Each threshold separately is not claimed to fail; combined stress demonstrates actual clipping rather than a preference. |

No blanket word-break, font size, copied-command, component, branding, asset or layout redesign. No change to focus tokens, motion, loading/disclosure/clipboard semantics or release claims.

## Verification

Used the verified actual local static export, Chromium, a disposable loopback server applying the exact security-header emulation, service workers blocked and origin guarded. Added user stylesheet in disposable browser contexts: line-height 1.5 times font size, letter-spacing .12em, word-spacing .16em and paragraph end margin 2em, with both 16px and 32px root font sizes (200% root-text proxy, not a claim of browser-universal or true OS text scaling). Inspected actual text range rectangles against viewport and ancestor clip boundaries, excluding intentionally concealed/decorative text and user-scrollable code surfaces, and same-region overlapping control text.

| CSS viewport | 16px root + spacing clipped diagnostics | 32px root + spacing clipped diagnostics | Candidate |
| --- | ---: | ---: | --- |
| 320 | 0 | 9 (6 headings, duplicate viewport/ancestor reports) | 0 at both |
| 390 | 0 | 0 | 0 at both |
| 768 | 0 | 0 | 0 at both |
| 1440 | 0 | 0 | 0 at both |

Candidate stylesheet rule tested on the actual accepted static app before final combined compilation. All eight resulting document widths match their viewports; no meaningful clipped text, same-region control-text collisions or controls extending outside the viewport. Full-page normal-state raster captures before/after the exact CSS hunk, same loaded app, were pixel-identical at all four widths (dimensions respectively 320×12214, 390×11388, 768×9863, 1440×8551). Both zero clipping and normal-state equality tested, not inferred.

Actual baseline interactive flow at all eight spacing/root-size combinations: keyboard OS End and synchronized selected tabs, Space expansion/collapse, full command wraps inside scroll region without lost command payload, Enter copy in both hero/closing and exact real clipboard contents (166 bytes in exercised Windows selection), output mode End/Home, benchmark Space, narrow disclosure menu Enter/Tab/Escape and focus restore. Synthetic denied Clipboard API in both panels showed real visible recovery guidance, full literal inspection and actual successful retry; no commands executed. No outside requests or browser errors during these tests. Existing installed command verification is unchanged.

Previously uncovered genuine asset failure at **768 CSS px**: aborted only the actual local wordmark asset, separately at ordinary 16px and enlarged 32px root + spacing; both home link fallbacks and footer brand remained visible, their actual text ranges contained in the fallback boxes. Synchronized Windows choice, exact real clipboard Copy, full-size terminal capture destination and successful native capture decoding passed. Only the intentionally aborted local wordmark request failed. This extends prior committed narrow fault-only smoke evidence to tablet-size viewport.

Not verified here: actual VoiceOver/NVDA/JAWS announcements, real Safari/physical devices, full live hosted response, automated third-party accessibility score. Native HTML/control semantics, live status and full keyboard traversal are addressed by separate category reviewers; no claim of comprehensive WCAG conformance. Final combined build/QA still required for the category.

Changed [stylesheet](../../src/app/globals.css) blob `21567ee0860377296b70ad97ea2b7ea1f35a1829` → `4e7899d38e331734334532c06394e47b2f286eaf`. No native/core, dependencies, main, deployment, or release edits.
