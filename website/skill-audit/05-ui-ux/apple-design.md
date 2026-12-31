# apple-design — native press feedback without a redesign

- Full repo-local guidance: [Dua Studio pinned `c2fc3c756c7ecfb97a51db1412050cfadb475b69`](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/05-ui-ux/apple-design/SKILL.md), blob `a25a8a3c9e5712373a42665b595362b5f23a1e0e`. Related motion/performance/gestures covered by the already-supplied exact runtime ledgers; no example script or motion library was imported.
- Exact baseline `10862f6caa8539f4b696c927178a628ad3f8da16`; installer `9d07952433d150513ea4cfdfaad52798d27ea3b7`. User-approved Prized layout, local type, SLAY's solid-surface crimson/graphite hierarchy, native scroll and one-command source preview remain.

## Finding and bounded fix

The own design guide already specifies pressed/hover primary action feedback with pressed wine crimson #85182B, but the two shared installer Copy buttons use only hover, which is not a pressed state. Apple's response/craft/agency guidance calls for visible immediate press feedback without committing on touch-down.

`website/src/components/install.tsx` shared full command Copy class only:
```
bg-site-cobalt text-white hover:bg-site-cobalt-press
→ bg-site-cobalt text-white hover:bg-site-cobalt-press active:bg-site-cobalt-press
```
Candidate blob `96a151987e8f694bf45f252a10f2110a16665933`. CSS applies the existing token to native :active only, not PointerEvents interception, click timing changes, a custom pressed state, transform/spring, or a false Copied state. Idle and hover styles, geometry, literal command bytes, guarded async feedback and color contrast are unchanged. Pressed wine on white text is the already-designed higher-contrast state. This specifically realizes a native pressed cue for inputs/browsers that expose :active; it does **not** assert every touch browser exposes this pseudo-state before release.

## Actual verification

Baseline and candidate independently passed production lint, typecheck, static export. Local Chromium, 320px normal motion and 390px reduced motion × both installers (4 trusted touch cases each baseline/candidate), 1440px reduced motion mouse and keyboard.

- Trusted CDP touchStart triggered real pointerdown; in both baseline and candidate Chromium's touch emulation did not expose :active, so both measured resting crimson RGB(165,29,53) after 200ms. No motion or false copy status on held touch. No claim of held-touch color improvement on this browser/device. Do not add bespoke JS state/gesture handling merely to force emulation color.
- Actual touchCancel issued trusted pointercancel, returned normal state, emitted no click, left sentinel clipboard untouched. A subsequent touchEnd triggered trusted click and copied the exact displayed 917-character command, SHA-256 `bee9d6795ca804e7a0d03995a6646ab27f5b43a09f5939d4fdef728e68f4c01a`. Before release the sentinel remained; reduced-motion Copy remained static. Mobile resting/touch targets remain 44×44; ordinary existing success pulse only after real copy.
- Native desktop hover/press/release behavior remains wine on hover and mouse down; clipboard unchanged until pointer-up, exact text thereafter.
- On candidate export at 1440px, moving the pointer away and holding the keyboard Space on focused Copy produced `:active=true, :hover=false`. With active utility removed only for comparison, measured unchanged crimson; restoring actual candidate class changed pressed background to RGB(133,24,43), no animation or geometry shift (110.109375×42). Exact clipboard remained sentinel until Space release, then real bytes copied; fill returned to crimson. No false successful clipboard action on pressing. This is the actual measurable improvement on the native pressed affordance independent of hover.
- No physical handset or 120Hz rendering verification. Existing earlier forced-color, touch cancellation/swipe, keyboard/race/disclosure, native install checksum, and 200% zoom evidence cover unchanged functionality; don't claim comprehensive new conformance.

## Applicability limits

Keep purpose, familiar OS choices, explicit View full command and exact copy, real prerequisites, current-shell-only PATH, local source preview truth, actionable denial and immediate keyboard focus. The site performs no deletion or installation itself, so no confirmation bureaucracy or device permission prompt is introduced. Prior native touch scroll uses browser cancellation, not custom drags; no springs, haptics, audio, momentum projection, rubber-banding, blur/glass/materials, SF typography, native Apple components or Apple branding are justified. Solid surfaces avoid reduced-transparency risks; reduced motion remains as verified. Clarity and craft apply to the existing design, not replacing it.
