# Gestures — native touch and cancellation audit

**Skill:** [gestures, pinned complete source](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/gestures/SKILL.md), blob `71fb5af14cf57ce9b052bfbf22dad8e4c71e3ac1`. Runtime checkpoint `0455379fb1350817963a4bb5c2e242ba2ff885d2`; same immutable production export and byte-matched source used in animation-vocabulary and opportunities audits.

## Applicability

The page offers regular navigation, buttons, native scrolling, disclosure, tabs, and a selected benchmark record, not a custom dragged surface. The actual native terminal is a static capture and literal installer command is selectable/scrollable code; the website neither executes the command nor alters a filesystem. There is no sheet, swipe-to-dismiss, reorder, drag handle, drag-driven dismissal, hold-to-delete, purchase, or live destructive action. No custom track/release phase, CSS pointer capture, continuous pointermove React state, velocity estimation, linked overlay values, spring, Vaul or custom rubber-banding is justified. The skill's native drawer/gesture prescriptions therefore do not require adding a widget or motion dependency. Its linked library-choice guide is not applicable because no custom gesture/library is needed.

The relevant source behavior is `InstallerCommandPanel` and `Copy` in install.tsx, the menu disclosure in chrome.tsx, the existing selector controls in ports.tsx/widgets.tsx, and browser scrolling. The command pre has native horizontal overflow in its collapsed form and a visibly labeled full-wrap alternative. Default `touch-action: auto` is deliberate: it lets the browser arbitrate horizontal code-scroll, vertical page-scroll and pinch zoom instead of stealing gestures. Copy is an ordinary click/tap handler, not pointerdown or a hold gesture. No mandatory function depends exclusively on hover. Hover classes offer color/arrow cues rather than hidden controls; the compiled Tailwind hover rules and the prior dedicated hover/reduced-motion work keep visual effects separate from critical touch interaction. The successful copy scale keyframe is confirmation after an ordinary click, not a directly manipulated element.

## Browser verification

Chromium touch emulation with mobile viewport, `hasTouch` and CDP `Input.dispatchTouchEvent` providing trusted touch-pointer events, not mouse drags or synthetic DOM `dispatchEvent`. No external network requests, no installation executed. Browser media actually reported coarse pointer, hover false, one touch point and matching viewport. Touch copy button was measured **44 × 44 CSS px** on both mobile sizes; the checked scope does not claim every desktop or compact target is 44px. The existing installer target improvements and other target measurements are preserved, not counted twice.

| Case | 320 px normal motion | 390 px reduced motion |
| --- | --- | --- |
| Vertical finger swipe starts on Copy | Document scroll 217 → 362 px; trusted pointerdown, pointercancel, touchend; **zero click/copy** | Document scroll 134 → 279 px; same trusted cancellation and zero click/copy |
| Horizontal finger swipe starts inside collapsed command | Native pre scrollLeft 0 → 95 px; document Y stays 217; trusted pointercancel, no click/copy | Native pre scrollLeft 0 → 95 px; document Y stays 134; same cancellation |
| Touch tap Copy following scrolling | Exact SHA-256 stated below; actual clipboard content matches displayed Windows command | Same exact bytes |
| Touch tap View full command | Wraps inside 173px client/scroll width, 1356.25px high, no horizontal overflow; collapse works | Wraps inside 243px client/scroll width, 1015.625px high; collapse works |
| Other touch controls | OS tab synchronizes both installers; tap mobile menu open/close, JSON stream and prior benchmark select/report link all work | Same |

The sentinel clipboard remains unchanged during both drags; the subsequent deliberate tap writes the literal command whose SHA-256 is `8f931e877ba73b299b6c8fcb9b6bc5e3845ccce8983a2230e4cb273bce687680`. No commands were executed. The selected benchmark report and example state remain real and immediate. No browser errors or failed local asset requests in either passing case. This confirms cancellation and native scroll behavior without custom interception and without using data or motion as the sole feedback. Earlier keyboard checks remain valid; normal and reduced motion retain direct manipulation.

## Disposition and limitations

No source edit. Native browser scrolling is the appropriate gesture implementation here, with deliberate touch controls and full-code disclosure rather than an invented swipe or drag API. Do not suppress native gestures, animate a scroll track, add a risky hold-to-install/deletion control, or make a swipe the only way to navigate. Emulated touch does not replace the skill's real-phone recommendation: a physical handset, multi-touch pinch and 120Hz rendering were **not** verified, so no claim about physical-device tracking quality, friction/velocity, bounce or frame rate. This audit verifies trusted browser touch cancellation and scroll routing in the tested viewport/motion cases, not comprehensive target-size/accessibility certification.
