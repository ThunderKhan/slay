# improve-animations — read-only motion plan triage

- Full skill: [Dua Studio pinned `c2fc3c756c7ecfb97a51db1412050cfadb475b69`](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/improve-animations/SKILL.md), plus complete AUDIT.md and PLAN-TEMPLATE.md.
- Shared branch checkpoint: `a3bcbbada7ab53f15c058ee96033a731d5764697`. The runtime installer, chrome, CSS and benchmark widget hashes are unchanged from exact production checkpoint `0455379fb1350817963a4bb5c2e242ba2ff885d2`: installer `4402f0ae08b131529e9a3a0ce4b64a58abe6cade`, CSS `aecde0fb98c375def04f1eacfc21af05fe5aa3de`, chrome `c6e44dc96e59a8f1aee298a10bdb8cb6e084afb0`, widgets `6a40753601ee0e13765ffbc856f8131c041c0c92`.
- This advisor skill explicitly does not implement source fixes. It inventories, vets and plans only distinct findings; no new plan is created merely to repeat other agents' scoped corrections.

## Recon

Actual stack Next.js 16 / React 19, Tailwind CSS 4 / CSS keyframes and an IntersectionObserver source reveal. No motion dependency or gesture library. `website/design.md` explicitly documents the restrained technical editorial motion language: 200ms link arrows, 300ms proportional benchmark selection and copy confirmation, 700ms/16px first-view reveal, 28s linear decorative shimmer and reduced-motion reset. There are no measured interaction-frequency analytics. Plausible repeated interaction tier: OS and output tabs, benchmark selection and keyboard navigation. Occasional: inspect/collapse literal source command, copy/retry and mobile menu. One-time: setup grid reveal. Ambient: decorative wing loop, separately reviewed.

## Eight-category prioritized scope check

| Category | Finding/disposition |
| --- | --- |
| Purpose/frequency | Instant routine OS/key navigation and command disclosure serve a factual installation flow. The one-shot success pulse is occasional feedback, not an opening/loading state. |
| Easing/duration | Installer's deliberate 300ms ease-out CSS keyframe is the source convention; no slow `ease-in`/long menu or keyboard animation. No new easing token plan. Other authored timings documented in the design guide. |
| Physicality/origin | No scale-from-zero, trigger-origin popup, drag, sheet or floating tooltip; none needed for the two terminal-like installer panels. A second press scale would duplicate existing successful-copy feedback. |
| Interruptibility | `install.tsx:49–90,134–177,254`: copy's incrementing attempt id, timer cleanup and platform-keyed panel prevent stale async response from entering a different command. Expand/collapse instantly wraps the same code node, without non-interruptible height/keyframes. Failure status stays near the action and actionable, not a transient animation. Clicking Copy again clears the older status before the next result; no new artificial motion recommended. |
| Performance | Installer's single scale keyframe is local and compositable; no layout-property animation on the long command reflow. Benchmark `flex-grow` and ambient loop are separate performance/ambient owners, not duplicate plans. |
| Accessibility | Original scale pulse is gated by `motion-safe:` with global reduced-motion reset, retains distinct static check / error icon, announced copy success, actionable manual-selection error text. Previously identified header arrow reduced-motion and mobile menu closure concerns belong to chrome owner, not a second proposed patch. |
| Cohesion/tokens | Explicit existing documented source timings and crisp flat technical language, no arbitrary spring/bounce/new library. Infrequent confirmation stays intentionally distinct from static repeated tabs. |
| Missed opportunities | None survived criteria. A large animated disclosure could move the copy/read target and delay exact text; error indication must be immediate and persistent; duplicate staged entry or a second press effect supplies no new information. |

No new prioritized finding or plan within installer scope. Previously identified cross-surface concerns remain with their named motion owners. The actual source motion and prior browser observations supersede a generic wishlist. No source edit, new dependency, native/Expo/GPU/gesture code or build triggered under this read-only advisor skill.

Verification reference: exact-runtime `04-motion/animation-vocabulary.md` verifies actual keyboard, copied feedback in normal/reduced motion and desktop/mobile, `04-motion/find-animation-opportunities.md` records real 390px/1440px command reflow and keyboard reversal on the same byte-identical source, `04-motion/better-motion.md` records the sampled 390px success pulse at 10% playback and exact-state interruption evidence. The already-integrated one-command preview verification also covers both installer panels, synchronized OS, clipboard failure/race/retry and literal content at all recorded widths and doubled font size. No claim that this read-only plan pass independently repeated those entire tests.
