# State machine — production mobile disclosure transitions

Reviewed the complete pinned Dua Studio `.agents/skills/05-ui-ux/state-machine/SKILL.md` and `switcher.md` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. This is explicitly a throwaway visual workbench, not a mandate to add application states or a new state-machine framework. The user requested an audit of the real single-page UI, not a persistent mock route/switcher. Use the applicability gate: identify one real component's reachable states and exercise it in the production page via actual browser input, without inventing account, loading or error modes.

## Scoped state inventory

Header mobile disclosure: ordinary destination links and a local boolean `open`, rendered in the sticky header; links come from the existing single route config. Reviewed current `63fb5aca35e3fcc1515aee279ef5fe8cd4a9cab2`; chrome blob `e7ec7940c2401647c4c923a02f5ebcf514671309` is identical to the independently built and verified source-fidelity candidate used here. The unrelated installer, evidence example, output panel and benchmark changes in the shared tree are outside this change.

| State / transition | Real invariant |
| --- | --- |
| Initial closed, and desktop | No visible/focusable mobile disclosure; trigger reflects false when present. |
| Closed → open (pointer/keyboard) | Menu visible, expanded state true, actual nav links remain ordinary links. |
| Open → selected anchor, header Home or Install | Native destination followed, menu closed, no leftover overlay intercepts controls. |
| Open → outside pointer or focus departure | Menu closes without stealing focus; a later Escape with menu closed must not hijack another control. |
| Open → Escape | Close and explicitly restore focus to its own trigger. |
| Open → desktop → narrow | Existing breakpoint listener closes state; returning narrow does not resurrect it. |
| Open → native history / direct fragment | Destination changes without a menu link click, so stale disclosure must still close. |
| Closed → any subsequent trigger | May reopen normally; listeners are scoped to the open lifetime. |

These are the only relevant states. No asynchronous remote data, flags/account tiers, loading/empty fixture, mocked provider or alternate visual state is present. The installer has synchronized OS-selection and exact-command-scoped idle/copied/failed responses, already exercised at prior integrated checks; benchmark selection is one existing selected run driving displayed evidence. Neither needs a speculative new state or switcher under this narrowly scoped review.

## Actual finding and targeted correction

Native browser Back and Forward reproduced an invalid transition at 320px and 390px: activate #install, open mobile menu, traverse Back to the root; the hash changes but menu remains expanded and mounted. Reopen and Forward to #install likewise leaves an overlay that should close on navigation. Actual baseline screenshots and four history observations demonstrate the stale state, distinct from the short-height menu geometry assigned to mobile-native.

In the existing effect that is active only while the disclosure is open, close on native `popstate` and `hashchange`; unregister both listeners with the existing effect cleanup. Do not add router state, XState, delayed transition, external library, fixture route or forced focus. Other viewport, Escape, outside-dismiss and link handlers remain unchanged. The short-height max-menu calculation stays a separately coordinated hunk to avoid editing the same state architecture twice.

## Verification

The isolated actual chrome candidate passed npm lint, TypeScript, and optimized static build. Chromium at 320 and 390px, normal and 200% root sizing (four configurations), repeated two real browser Back/Forward cycles each from open state: all 16 history transitions close the disclosure, preserve destination/hash and leave focus on the already-focused trigger rather than forcibly moving it. Direct fragment change and normal Preview and Install anchors close correctly. Escape while open still closes/restores trigger; focus leaving to the footer stays there and Escape while closed no longer steals it. Back with disclosure already closed and immediate subsequent reopen both work; no page/network errors, no external destination activated. Exact baseline and candidate screenshots preserve the failure and corrected state.

**Disposition:** single localized history transition repair verified. No persistent workbench/fixture or fake state introduced; retest coordinated aggregate with the independent menu-height change before delivery.
