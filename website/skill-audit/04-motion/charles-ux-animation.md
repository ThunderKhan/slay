# Charles UX & animation — header/disclosure review

Source: Dua Studio `.agents/skills/04-motion/charles-ux-animation/SKILL.md` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69` (full skill plus applicable recipes and techniques: curves, exits, dropdowns, presses, interruptibility and performance). Audited actual compiled Slay `0455379fb1350817963a4bb5c2e242ba2ff885d2` in desktop and narrow layouts. Scope is header and footer navigation; the installer feedback, benchmark, reveal and output transitions are separately assigned. No external site/scripts used.

## Interaction inventory

- Announcement link: occasional pointer hover, activation opens the native integration progress link. Existing child-arrow motion is narrowly scoped to a real hover; keyboard/link activation must remain instant.
- Mobile disclosure: occasional pointer/touch or keyboard toggle; five ordinary destinations, a Home/logo and Install preview action in its header. Must close on navigation and focus withdrawal; Escape intentionally restores focus to its trigger. No modal, click trap or multi-step sequence.
- Footer native resource links and in-page anchors: occasional navigation, no delayed transition. No fabricated progress/optimistic state.

| Severity | Principle | Where | Before | After |
| --- | --- | --- | --- | --- |
| broken | Can people finish? Occam, staging, unobstructed primary action | `src/components/chrome.tsx` Header | On a real 390px browser, opening Menu then activating header Install preview navigated to #install while overlay remained open. Installer was y≈80–400px and mobile menu y57–317px, hiding tabs and copy. Header Home had no dismissal either. | Close disclosure on Install and Home activation. Keep native link semantics and approved sticky-header clearance. |
| friction | Jakob, keyboard instant response, interruptibility | same | Tabbing past final mobile menu item into the page left the overlay open; Escape could unexpectedly move focus back to the header. Desktop resize merely hid it, leaving stale open state. | Close when focus leaves the header without moving focus; ordinary pointer-outside and Escape behavior preserved. Close on desktop breakpoint so narrow round trip cannot resurrect a stale menu. |
| friction | Reduced motion has same end information without movement | announcement ArrowRight | The transition was motion-safe but hover translate was not. Actual baseline hover moved 2 CSS px even under reduced motion. | Gate the translation itself behind the existing motion preference variant. Normal 2px hover, unchanged; reduced hover, zero movement. |

The original disclosure shows and hides immediately. Do not layer a decorative entry/exit, stagger, spring, press bounce or a new animation framework onto this simple source navigation; no traveling object, async operation or celebratory moment exists here. Keep existing normal pointer hover and preserve closed state removal from the tab order. The 34px header control remains the approved visual and exceeds the 24px absolute WCAG target floor; 44px touch hit optimization (and adjacent CTA geometry) can be reviewed together under target-size guidance rather than alter the source header in this motion patch.

## Validation

Isolated candidate (`chrome.tsx` only) passed npm lint, TypeScript and optimized static build. Real Chromium before/after at 320 and 390px, normal root with default motion and 200% root with reduced motion: pointer menu/Install/Home, repeated toggle, forward keyboard tab-out, Escape with focus restored, in-page Preview navigation, desktop/narrow round trip, click outside and focus outside with no focus theft all passed. Installer top clearance respectively ~80px against 56px sticky header and ~136px against 112px at 200%, no page horizontal overflow. Desktop 1440px hover before/after: normal 2px/2px; reduced 2px/0px. All four comparison and four menu-flow observations passed; actual before/after captures demonstrate the removed obstruction. No wrapper code, commands, UI shell geometry, approved vector/TUI or unrelated transitions modified.
