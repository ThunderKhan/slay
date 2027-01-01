# Design system: SLAY website

- **Project identity:** SLAY, a native developer cleanup tool.
- **Repository:** ThunderKhan/slay, one public-facing homepage in website/.
- **Source:** The actual ThunderKhan/prized-clone landing implementation at 16b1208a4bfeea3652be8dced0ea29298fb3b90e; see the [file-level source migration audit](SOURCE_IMPORT.md).
- **Audit checkpoint:** 53b5de6f (the imported homepage after the algorithmic-ridge correction), with coordinated refinements verified through 9215d610 and the skill 15 hue correction described below. The baseline geometry measurements retain their stated checkpoint; later verified interactions, sizes and semantic roles are reconciled in the component guidance.

## 1. Visual theme and atmosphere

A restrained, technical editorial site, not a dashboard: a spacious white opening, crisp near-black typography, carefully measured rails and a dark, terminal-led core. The crimson katana identity provides one distinctive visual accent. The transition from pale surfaces to dark bands mirrors the move from product introduction to actual terminal use. Layers derive from surface contrast and thin rules, not heavy shadows, glass effects or generic floating cards.

Preserve the real imported page's compositions, typography, grid, hierarchy and sequence. Adapt the content to SLAY's purpose, not the layout to another reference. The existing SLAY wordmark, katana favicon and real native dry-run capture are the visual truth; no invented product dashboard or replacement artwork. Avoid decorative effects competing with the command panel or evidence.

## 2. Color palette and roles

The authoritative variables live in [global styles](src/app/globals.css). Semantic names describe their current purpose; the historical site-cobalt name deliberately remains to preserve imported classes. It is crimson, not blue.

| Descriptive role | Exact value and source token | Purpose |
| --- | --- | --- |
| Clear white paper | #FFFFFF (white) | Light hero, navigation, workflow bands, reporting surfaces |
| Graphite-black ink | #171419 (site-ink, site-graphite) | Primary light-surface text and dark editorial bands |
| Warm blackened charcoal | #211B1E (site-graphite-2) | Raised command and dark panels |
| Deep burgundy graphite | #34292E (site-graphite-3) | Selected OS tabs, dark command chips and stronger dark surfaces |
| Soft warm mineral ink | #685F60 (site-ink-2) | Secondary text on light surfaces |
| Dusty shell grey | #C7B6B2 (site-grey, site-pale-3) | Secondary text and metadata on dark surfaces |
| Muted mineral grey | #867A7D (site-dim) | De-emphasized decorative symbols; don't rely on it for small meaningful text without checking contrast |
| Warm pale paper | #F0E8E2 (site-pale) | Neutral hover surfaces, light command chips and the approval-sequence summary |
| Soft ash-rose hairline | #E3DAD4 (site-rule, site-pale-2) | Light separators and outlined controls |
| Dark rose-charcoal hairline | #493139 (site-rule-dark, site-line-dark) | Dark section rules and frame borders |
| Muted rose rail marks | #BCABAA (site-mark); #755960 (site-mark-dark) | The imported square alignment marks and decorative structure |
| Deep crimson action | #A51D35 (site-cobalt) | High-priority command copy, links, selected accents, closing section |
| Pressed wine crimson | #85182B (site-cobalt-press) | Darkened hover or pressed primary action |
| Blade crimson | #F04A55 (site-crimson) | Reserved brand/artwork token; physically present in approved mark and wordmark, suitable as limited bright dark-surface accent |
| Warm blade ivory | #F5E9DE (site-cream) | Blade artwork, dark-surface focus indication and accessible copy-recovery text |
| Restrained verification green | #31583B (site-ok) | Currently only read-only JSON/NDJSON labels; not a blanket claim of safety |

Use one crimson action family instead of multiple unrelated accent colors. Keep the brand color, decorative symbols and semantic warnings distinct; prioritize readable scope labels over color-only meaning. The real terminal's colors are part of its capture, not a site CSS theme to change.

### Contrast and state requirements

Measured flat-color pair ratios at the checkpoint (relative luminance, rounded): graphite ink on white **18.25:1**, secondary mineral ink on white **6.19:1**, white on deep crimson **7.43:1**, white on pressed wine **9.71:1**, pale grey on graphite **9.35:1**, pale grey on raised charcoal **8.68:1**, and pale closing-copy on crimson **5.39:1**.

Aim for at least 4.5:1 for normal text, 3:1 for large text and visible control-state boundaries. Do not claim the whole site passes simply because its primary palette does. The original small green text on white was 4.04:1. Skill 15 restores the darker verification green (#31583B) for 8.11:1 against white. Skill 08 corrected focus on graphite from 2.46:1 to 15.29:1 with the existing ivory accent; ivory on raised charcoal is 14.19:1, on crimson 6.22:1, and deep crimson on white remains 7.43:1. The inherited site-focus-ring follows the surrounding surface (site-focus-on-light = deep crimson, site-focus-on-dark = ivory; nested white surfaces reset the light alias). The 2px outline and 2px offset remain consistent. Dim grey on white is 4.12:1 and remains decorative only; meaningful labels require stronger foreground contrast. The existing bright crimson on graphite is 5.05:1, while white on bright crimson is only 3.61:1, so it is not a default small-text button background. In forced-colors mode, keep system colors and the independent focus outline; selected tabs and pressed controls gain a 3px bottom border in system ButtonText so selection survives flattened fills. These targeted corrections preserve the approved identity and do not imply comprehensive WCAG conformance. Keep decorative contrast separate from essential text contrast.

## 3. Typography rules

Local, licensed fonts reproduce the source's actual lettering. No remote font calls or replacement system stack for general marketing.

| Role | Family and character | Source size, weight and rhythm |
| --- | --- | --- |
| Display headline | Zalando Sans; clean, compact editorial sans | 40–70px, 500, line-height 1.015, tracking -0.04em |
| Closing headline | Zalando Sans | 42–76px, 500, line-height 1.03, tracking -0.04em |
| Section heading | Zalando Sans | 34–56px, 500, line-height 1.02, tracking -0.04em |
| Smaller section heading | Zalando Sans | 32–48px, 500, line-height 1.02, tracking -0.04em |
| Card heading | Zalando Sans | 22–28px or 20–24px, 500, line-height 1.15/1.17, tracking -0.03em |
| Body and navigation | Zalando Sans; straightforward human-readable labels | Base 15px/21px, 400, tracking -0.01em; navigation typically 14px/19px |
| Lede | Zalando Sans; open supporting copy | 17–19px, regular weight, general line-height 1.47; hero and closing use `max(28px, 1.47em)` to retain the 28px floor while allowing enlarged text to increase line height |
| Terminal commands | Ubuntu Sans Mono; literal, aligned, recognizable commands | 12.5–17px fluid scale, line-height 1.55, ligatures disabled; wrap without changing clipboard content |
| Embedded explanatory UI | Inter (appFace); compact readable labels | Existing source miniatures and frame chrome, near 12–13px; do not substitute into editorial heading hierarchy |
| Code fallback | JetBrains Mono, regular | Retain source local face and notices; prefer the actual site-mono role for installer commands |

Use the original hierarchy's medium-weight headings and generous measured whitespace, not exaggerated boldness or novelty fonts. Supporting copy is readable and direct; labels tell the outcome of the control. Never compress substantive release prerequisites to fit an aesthetic target. The verified preview uses a single logical paste command per shell. It may visually scroll or wrap, but the copied string must match the exact tested bytes.

## 4. Component styling and geometry

- **Navigation:** A white sticky header underneath a dark announcement bar. Flat, compact horizontal text links and quiet outlined, rounded secondary actions; on small screens the original menu button reveals a simple bordered drop-down. Header content height is 48px on desktop and 56px below 768px. The existing desktop link breakpoint is 960px. Use the unchanged logo artwork at the normalized 122×32.09px rendered lockup in header/footer. Only on an actual image-loading error, show plain visible SLAY text in the same reserved small or oversized footprint, retaining the home-link names and standalone footer image name. Below 375px the install action visually shortens to Install while retaining the Install preview accessible name and destination. Preserve keyboard dismissal and focus recovery. First Tab reveals the 44px-high Skip to content control; Enter moves focus to main. Footer resource-link targets are expanded to 44px below 900px, and the View source arrow is a decorative 12px Lucide icon, not an unsupported font glyph.
- **Primary actions:** Compact solid deep-crimson button with white label; pressed/hover state darkens toward wine. A literal action label and clear focus feedback matter more than hover decoration. The hero copy control is 42px high with 10px radius on desktop; its closing counterpart is 40px high with 16px radius. At 7f732c1 both become 44×44px icon-only controls at widths ≤520px while retaining an accessible name. Secondary header buttons use an 8px radius and a light outline. Preserve or improve usable targets if compact inherited measurements prove too small; do not falsely certify all targets as 44px.
- **Installer:** Rounded, terminal-like dark enclosure (18px hero, 26px closing), with 6px inner inset and a darker command field (13px hero radius; 26px closing). Compact OS tabs (34px hero, 36px closing) use subdued grey text, a burgundy selected surface and white selected labels. Selected state and copy success are conveyed in text and accessibility semantics, not color alone. Both OS selectors stay synchronized. Each OS tabpanel contains its full-command disclosure, command and copy control, status, platform-specific prerequisites and links, plus the closing example where present. The top and closing scrollable command regions have distinct accessible names in compact and expanded states. Copy feedback is associated with the exact selected command and most recent request; changing OS or unmounting cannot carry stale copied/failed state into a different command. Failed copy displays a failure icon and accessible manual-copy/retry guidance below the command row so the retry control stays in place. Successful copy has visible confirmation and a polite live-region update; browser AX verification does not establish actual screen-reader speech. Source at 7f732c1 explicitly uses the dark-rule, raised-charcoal surface and secondary-grey prompt tokens in place of stale neutral literals. Keep one exact native-tested short source-preview paste per OS (163-character Bash/zsh, 166-character PowerShell); compact code can scroll, View full command reveals the same wrapped text without changing clipboard content. State architecture, shell, prerequisites, compiler download size, current-shell PATH, pinned HTTPS launcher review and release caveat visibly. The launcher verifies the Python bootstrap and compiler; the guide also offers the stronger first-stage checksum command. No actual installation runs in the page.
- **Cards and panels:** The setup grid is a flat, squared, 1px-rule grid, not an unrelated grid of floating rounded cards. Keep five principal cards and a final full-width capability row at desktop. The six-track desktop grid uses expandable min–max rows (380/300/128px minimums) so 200% root text cannot clip the scope, age, exclusion or capability content. Rounded terminal and output example frames (12px) contain actual product evidence or clearly identified examples. Three output mode tabs stay 34px high; narrow widths size tabs by their actual labels instead of equal clipping widths, with one sequential tab stop, selected-tab panel relationship, arrow keys and Home/End. Four workflow miniature cards use 156px minimum height instead of fixed height, preserving normal geometry and allowing intrinsic height at enlarged text; wrap the keyboard key strip. The benchmark card is a flat two-column light enclosure with hairline boundaries; desktop selectable rows stay 40px, at 390px 44px, at 320px 53px with run metadata stacked at ≤360px and a 16px metric suffix. Preserve their internal roles and measured proportions.
- **Forms and controls:** No sign-in, pricing or data-entry form belongs on this landing. Native OS/output tabs, copy buttons, benchmark selector and mobile navigation are its functional controls. Platform support is a static, named list with accurate support labels and a decorative icon strip; the installer alone provides OS selection. Keyboard, focus and state labels remain operative on actual controls. Use modest rounded controls and restrained borders rather than adding custom form widgets.
- **Depth and motion:** Flat surfaces, 1px rails and dividers, 7px square rail marks, no wide drop shadow stack. Source shimmer 28s, running only when visible/in view, paused offscreen/hidden without resetting; static initial pattern without JS/observer. Setup one-shot reveal 700ms / 16px translation starts only after enhancement is ready; focused/deep-linked cards are immediately visible and stay shown. Benchmark proportional change 300ms uses a transform-driven overlay preserving exact settled values; announcement/link motion 200ms gated to motion-safe. Reduced-motion suppresses animations/transitions and hover translations without impairing controls. Output tabs are immediate, selected tab-panel focus and native JSON scroll accessible. Mobile menu dismisses on navigation, focus departure or Escape/resize. The 180-column deterministic skyline retains its original silhouette and renders as one compound path; no seam-generating duplicate painting, canvas library or random variation.

### Scoped continuous corners, elevation and pointer motion

The Apple-inspired reference supplements the established design without replacing the actual Prized composition. The setup/benchmark grids stay flat and squared; keep the approved artwork, terminal content, compact OS tabs, pills, circle/window dots and rail marks. Passive illustrations are not actions. No global radius, shadow or hover rule.

- **Corners:** Keep the original rounded radius as fallback. Only where shape and radius math both work, opt into squircle and its compensation together. The fixed 1.840896415 multiplier preserves the equal-axis convex corner's 45° inset, not its entire contour or an exact nested offset. The native capture/safety outer frames use 12→22.09px, four workflow miniature frames 10→18.41px and nested Safety inset 6→11.05px. Do not extend to short, circular, pill or deliberately square surfaces. Check rendered dimensions for radius reduction, nested curves and clipping.
- **Elevation:** Only the white mobile navigation overlay gains one static 2px/4px/12px/0, black-at-8% shadow to distinguish it from the white page. Keep its existing border, positioning and scrolling even if system colors suppress the shadow. No tinted glow, hover lift or added shadows on passive/dark surfaces.
- **Motion:** Only the existing full-size capture link gets a centered 1.01-scale, 300ms transform using `cubic-bezier(0, 0, .5, 1)`. Gate it to fine pointer + real hover + no reduced-motion preference, excluding focus-visible. It must not reflow or obscure adjacent controls; activation remains native and independent of motion. No disabled interactive cards currently exist. Future disabled actions must refuse activation, not just alter ARIA/CSS, and must not receive hover motion.
- **Access and verification:** Retain existing surface-aware 2px outline/2px offset, the targeted inset outlines on clipped scroll regions, and independent forced-colors selection cue. Shape may clip the artwork edge, never essential content or focus. Verify real pointer/keyboard/touch, reduced motion, forced colors, narrow/wide and enlarged text layouts, supporting shape mode and the ordinary rounded fallback. A local Chromium pass is not cross-browser or physical assistive-technology certification.

## 5. Layout principles and responsive rhythm

Keep the original single scroll and section sequence: announcement, sticky navigation, centered hero, OS installer, ecosystem row, stepped pixel ridge, output-mode band, setup grid, native terminal band and four workflow miniatures, two-column workflow band, benchmark band, safety band, closing installer, footer.

The content column maxes at 1160px. Side gutters step from 20px below 640px, to 32px from 640px, 48px from 768px and 80px from 1280px; rails step from hidden to 24px and 40px offsets at the corresponding desktop widths. Source band padding uses a fluid 64–112px base clamp (section-specific multipliers retained). Hero copy is centered with a 44rem lede limit, 740px installer width and 900px closing installer width. Editorial bands use left-aligned headings and bounded supporting text; the native capture gets the full available width. Do not add filler content or a separate hero graphic merely to fill whitespace.

Actual checkpoint Chromium measurements verify mobile behavior, not just CSS intent:

| Viewport | Content width | H1 / line height | Band H2 / line height | Sticky header | Hero installer |
| --- | --- | --- | --- | --- | --- |
| 1440px | 1160px | 70 / 71.05px | 55.99 / 57.11px | 48px | 740px |
| 390px | 350px | 40.01 / 40.61px | 34 / 34.68px | 56px | 350px |
| 320px | 280px | 40 / 40.6px | 34 / 34.68px | 56px | 280px |

The setup grid uses one track below 760px, two tracks from 760px, and six tracks from 1100px (with source-specific spans). At narrow widths the source grids stack, the menu replaces desktop links, code wraps, and the full-size terminal screenshot scales proportionally. Prior and subsequent reviews should use actual desktop and 390/320px browser widths, keyboard navigation and reduced-motion settings. Prefer the complete original feature set and hierarchy over a new layout system.

## 6. Product and release boundaries

- Single-paste source-preview commands use a reviewed immutable HTTPS GitHub launcher at e11d7ff4 to build verified 720ff8f integration source via the fixed-full-commit checksum-verified Python bootstrap and pinned Blood toolchain. The site links the full launcher source and optional explicit first-stage checksum. They need explicit Git, Python, curl, Clang and platform prerequisites and are not released binary installers. The benchmark defaults to this exact earlier validated build/run, with separate previous revisions, hosts and measured scopes. The website does not scan devices.
- The terminal screenshot is a real native dry-run capture, not a fabricated app. Output examples use version-1 shapes and null unmeasured values.
- On the pinned preview 720ff8f, discovery is supported on three native platforms and removal is enabled only on Linux. The later 57a1b92 native runtime has a distinct practical removal scope on macOS and Windows; do not apply that claim to these installer commands. Do not confuse preview with permission or claim native removal on an unverified platform.
- Benchmark selection reports paired Linux warm full-stat startup/completion of 64 generated projects with separately linked exact-current and earlier evidence, not universal speed or controlled cold-device results.
- Keep only this landing route and native-product documentation links. No cloud console, account, tracking, pricing, remote data or fake integrations.
- Change only what a specific audit demonstrates. Record the source checkpoint, before/after evidence, and any remaining accessibility limitations in the [design audit ledger](design-audit/).
