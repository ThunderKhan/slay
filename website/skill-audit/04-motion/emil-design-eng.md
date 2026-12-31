# emil-design-eng — predictable focus and interrupted input

Source: complete Dua Studio `.agents/skills/04-motion/emil-design-eng/SKILL.md`, pinned `c2fc3c756c7ecfb97a51db1412050cfadb475b69` (blob `5155a4bf33e99028645dbdad4c049a3d209b1f21`). Reviewed its animation decision framework, interruption and press feedback, transform/scrolling, keyboard and touch accessibility, component defaults, and review checklist.

Scope: the output-mode component in exact `0455379fb1350817963a4bb5c2e242ba2ff885d2` production export (identical runtime in subsequent audit-only commits). The approved source composition, static terminal art, exact code samples and existing animation system stay unchanged.

| Before | After | Why |
| --- | --- | --- |
| Terminal and JSON stream skipped their tabpanel on Tab at every measured width; JSON also skipped on desktop. At narrow widths Chromium instead focused the overflowing inner PRE. | One explicit focusable tabpanel for all three examples; JSON's panel is the native horizontal scroll viewport, not a second nested focus stop. | Users can inspect the selected example with a predictable focus order and scroll code with the keyboard, without extra or inconsistent focus stops. |
| The clipped preview shell would clip an ordinary outward outline, and the terminal surface needs a light ring. | Inset 2px focus-visible outline using existing cream on the dark terminal and crimson on the white output surfaces; forced colors can supply the system ring. | Visible focus without changing unfocused layout or overriding accessibility preferences. |
| Native click selection already occurs on release; repeatable keyboard switches are immediate. | Retained, no new pressed-state transformation or animated indicator. | Cancellation is already correct, and movement would delay a frequently repeated keyboard action. |

### Evidence

Baseline actual Chromium at 320/390/1440: 7 of 9 modes/widths skipped their output area and landed on the next unrelated `$slay -p` widget; two narrow JSON cases focused the overflowing `PRE` instead of the associated panel.

Rebuilt the exact isolated candidate with `NEXT_TELEMETRY_DISABLED=1 npm run check`: ESLint, TypeScript and production static build passed. On the real rebuilt export, all **36** combinations of widths 320/390/1440, root fonts 16/32px, normal/forced colors, Terminal/JSON/JSON stream passed keyboard traversal in reduced-motion mode: Tab from selected roving tab reaches its associated tabpanel; next Tab goes directly to the subsequent widget; two Shift+Tabs return through the panel to the selected tab. JSON's panel scrolls to the full right edge with ArrowRight (85px at 320, 15px at 390) and back to zero with ArrowLeft, without JS interception. At desktop no unnecessary horizontal scroll/extra focus stop. Every focus outline was visible 2px, -4px offset, matching existing light/dark palette or forced system color; representative real screenshots inspected. No page overflow, animated focus, or browser exceptions. Native pointer-down/move-off/release cancellation verified in all six viewport/color contexts, followed by a successful ordinary click. Existing panel dimensions unchanged for normal text (280×288, 350×288, 780×320).

No new motion, source imagery, framework or dependency. This implements the invisible-correctness principle with only the existing output component changed; other motion-specific surfaces audited separately.
