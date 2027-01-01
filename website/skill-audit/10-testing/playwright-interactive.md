# playwright-interactive

- Full pinned skill: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/10-testing/playwright-interactive/SKILL.md`; all workflow, functional/visual sign-off, viewport, cleanup and examples read. No separate linked references. Its optional JS REPL setup, package installation, and sandbox-disable instructions were not executed; the authorized existing Python Playwright/Chromium local test environment supplies the equivalent actual browser interaction.
- Exact audited website: `ThunderKhan/slay@f8983588bd01f0d61245ed851ac0116bb0439bce`; app runtime unchanged from independently built `3f2eb28b`. Original smoke blob `7164ba4812b7298cf335f333af1d589298e0ac3a`.
- **Durable QA gap fixed; no application runtime change.** Existing committed smoke checks ordinary copies, OS selection, output/benchmark, local links and mobile click navigation. Previously tested keyboard/menu/clipboard denial behavior was only separately recorded evidence. Add one focused narrow-viewport regression after normal controls, not a second test tool/framework or duplicate build.

## Functional and visual inventory

| User-visible claim | Actual check |
| --- | --- |
| Mobile disclosure works by keyboard | Open with Enter, real Tab focuses first Preview link (visible focused row); Escape closes and restores menu-button focus. Screenshot at 320×700. |
| Both OS selectors stay coherent | Closing group Home/End/left/right selects correct rendered position, keyboard focus follows, upper installer selected label agrees. Existing 3-width happy-path copy and platform loops stay. |
| Output controls are usable by keyboard | End selects JSON stream, focus moves to selected tab, Tab reaches named panel, Home returns Terminal. |
| Clipboard denial is understandable and recoverable | Synthetic isolated browser writeText NotAllowedError, genuine user action clicks compact and long copy. Compact exposes read-only selectable `slay -p`; click selects entire value and native Ctrl/Meta+C copies exact string. Long installer displays failure and View full command; actual mouse drag spans complete rendered command and native key copies exact bytes. Screenshot shows failure state and visible recovery guidance. Restore original write method in finally, retry both real clipboard actions, assert failure guidance disappears and collapse long command. |

Normal screenshots and all existing checks remain. The extra narrow screenshot review confirmed visible keyboard outline around the first navigation link, readable copy failure and clear full-command control, no overlap/hidden actionable labels. Actual source-preview commands stayed inert and only touched isolated browser clipboard; no external navigation.

## Real candidate verification

Executed the isolated candidate smoke on actual immutable 3f2eb28b static export (byte-identical app runtime at f8983588) using deterministic 1440×900, 390×844, 320×700 viewports. Normal desktop and mobile passed; narrow added all keyboard cycles, synthetic denial, actual manual selection/clipboard writes and retry. Initially the pre-existing generic overflow scan reported its known 1px screen-reader-only transient “Copied” region as overflowing after the extra compact success check; this was harness timing rather than visible overflow. Wait precisely for transient success feedback to settle before existing global overflow scan. Final run all three viewport PASS messages and separate narrow interaction confirmation, no page/network errors. Screenshots are in disposable QA evidence, not newly invented imagery. Browser context/clipboard override restored/closed.

Peer reviews own different source hunks (installer main-loop exact copies/guide href and stale asynchronous ordering), and another worker owns independent image-failure testing. This patch is insert-only before existing fragment-link scan; do not replace their changes. No new dependency, JS REPL, external service, permission change, core/source installation, or website redesign. Root combines accepted QA hunks and reruns the exact candidate.
