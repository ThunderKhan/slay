# remove-animations — subtraction gate

- Full source: [Dua Studio pinned `c2fc3c756c7ecfb97a51db1412050cfadb475b69`](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/remove-animations/SKILL.md), blob `ccd6070c53575a9e96995de805eee9ad7d81bc58`.
- Shared checkpoint `5217adb6dac6302e1cac021c8612e70e8543ec12`: actual CSS and all app/components are byte-identical to previously tested runtime `0455379fb1350817963a4bb5c2e242ba2ff885d2`.
- The user expressly approved the original Prized-derived landing and motion, not a blanket removal or new visual design. Use the subtraction gate to detect concrete gratuitous/delaying behavior, respecting documented design decisions.

## Part 1 — Removed/reduced

None in this workstream. No new code defect requiring subtraction was demonstrated. Source grep already maps the complete CSS/Tailwind motion surface (no motion library, no route transition, no hover-lifting cards, no fake skeletons/spinners, no animated keyboard menu, no countdown/ticker, no `transition: all`). Routine OS/output switches, command inspection, keyboard navigation/focus and mobile disclosure are instant. The website is a technical product landing, not a high-frequency app; no actual visit-frequency telemetry exists.

## Part 2 — Kept

| Existing effect | Deciding branch / rationale |
| --- | --- |
| `install.tsx:183`, `globals.css:150–154` 300ms scale .975 success pulse | Keep: only a successful clipboard write triggers it, occasional confirmation rather than press/loading delay; static Copied/failure feedback survives reduced motion. The timer is feedback visibility, not an animation-completion gate. |
| `widgets.tsx:107` 300ms proportional benchmark selection | Keep explanatory real value-change cue; numeric value/report/host/selection switch immediately, no count-up or reanimation at initial mount. Dedicated benchmark steward handles performance concerns. |
| `globals.css:216–225`, `widgets.tsx:180–211` 700ms Setup first-intersection reveal | Keep documented single editorial entrance (not a repeated every-section scroll reveal). Each group enters once with its lead/support together; no artificial delayed CTA. The hidden pre-reveal start rule is a removal hazard: deleting only the transition would not constitute safe subtraction. The choreograph audit verified re-entry is static and preference changes settle the actual content. |
| `chrome.tsx:67`, `widgets.tsx:145` tiny 200ms hover arrow movement | Keep documented low-amplitude link affordance in ordinary marketing navigation. Dedicated chrome/widget owners are handling reduced-preference hover gating; these are corrections, not license to alter normal approved animation. No repeated hover-lift row effect. |
| `globals.css:198–212` original 28s ambient decorative wing mask | The infinite-loop branch would normally shorten or remove an unmotivated persistent effect. Here the visible decoration is part of the expressly approved source appearance and documented design. Keep visible normal-motion art, retain existing reduced preference/static and mobile hiding, and let the separate performance worker's offscreen pause eliminate unnecessary hidden work. Do not independently remove this effect, duplicate that patch or claim its visible cost is zero. |

Other checked removal hazards: no unmount/visibility/interaction delay conditioned on animation completion, no animation-timed focus, no JS spring/drag lifecycle, no dependency to remove. Setup's observer-hidden start states would need coordinated removal if later requested, not a blanket keyframe deletion. Prior browser evidence at exact still-identical runtime in `better-motion.md`, `choreograph.md`, `animation-vocabulary.md`, `animate.md`, and separately completed `interrupt-ui` verifies static feedback under reduced motion, immediate controls, actual normal-motion copy sampling and mid-pulse disclosure reversal; no new full matrix run for an unchanged surface. Real physical-device perceived-speed review not performed.

## Part 3 — Cleanup/verdict

No orphaned rule, import, dependency or runtime file removed. The original restrained visual rhythm is deliberate, with genuinely repeated controls already instant. The only candidates requiring further attention (ambient offscreen work, reduced-motion hover movement, benchmark proportional implementation) are already scoped to separate reviewers; do not count them twice. The explicit large-scale animation-removal operation is inapplicable to the user's approved visual direction absent a proven new issue. No new effects, layout shifts, source changes, external calls, builds, native or release changes were made.
