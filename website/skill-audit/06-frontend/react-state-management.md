# react-state-management

- Full pinned skill: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/06-frontend/react-state-management/SKILL.md` plus `references/details.md`.
- Audited current `4822a5c` installer source (exact blob `0de20539be633669078aeb82164090b4a8acbafb` identical to verified 05 export at `4ebd3fae`.
- **Local bug fixed:** exact cookie matching, gracefully handle browser `SecurityError` where storage is denied. No new provider/store/dependency, no launcher or UI changes.

## Finding and scope

The current page uses local React state for disclosure/output/copy/visual examples; only the OS preference shared by two installer instances uses `useSyncExternalStore`. The snapshot is a scalar index, the detected OS orders the tabs, and the selected OS determines command/prerequisite content. This is appropriately scoped; Redux, Zustand, Jotai or a query cache would solve no observed server/global-state problem.

The existing `document.cookie.includes("slay_install_platform=windows")` accepted substrings of both unrelated cookie names and invalid values. On actual local Chromium with a Linux user agent:
- `unrelated_slay_install_platform=windows` incorrectly restored Windows in both groups.
- `slay_install_platform=windows-invalid` incorrectly restored Windows in both groups.
- No cookie, valid preference, normal selection synchronization and reload otherwise worked.

The store now parses exact cookie entry/name/value against the three allowed platform values, uses the explicit in-memory selection first, and falls back to detected OS for absent/invalid/denied cookie reads. If browser cookie writes throw `SecurityError`, it still publishes the chosen OS to both current-page subscribers. Unexpected other errors are not suppressed. Persistence continues where available; it is not promised when browser storage is blocked.

## Verified candidate

Separate disposable candidate built with exact existing runtime plus the narrow store patch. `npm run check` passed lint, TypeScript, Next production build and static export. Actual Chromium against local static output, non-local requests blocked, exercised ten cases: absent cookie; exact Linux, macOS and Windows; unrelated-name collision; invalid suffix; unknown value; synthetic native-shaped `SecurityError` from getter only, setter only, and both.

All ten passed correct initial OS, cross-panel explicit selection, three platform switches from both panels, **60 real exact clipboard writes** (six per case), and reload. Valid persisted choice restored Windows, invalid/unrelated entries fell back to Linux, denied reads fell back to Linux, denied writes retained previously persisted macOS after reload while current-page explicit choice stayed synchronized. Instrumentation confirmed exactly four `install-change` subscribers (two hooks per installer) throughout switching/reload, zero page errors. Both command SHA-256 values unchanged. No install commands executed, no core/launcher modifications.
