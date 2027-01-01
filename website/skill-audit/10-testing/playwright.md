# playwright — exercise an actual isolated browser-session workflow

**Review:** complete, real-browser evidence only. Read the full pinned Dua Studio `10-testing/playwright/SKILL.md` (blob `77c01afb31aa602d0b002ae2438c2b67f0335fcb`) and both references, `cli.md` (`ec0b4e1aca28021a493ba84ce67489bd8ef9e876`) and `workflows.md` (`ffd45c0d8249fe1a3766f9745b75154112d04d87`), at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. Exact shared checkpoint `f8983588bd01f0d61245ed851ac0116bb0439bce`, tree `53a0181a046bff22bcb077619426d066ec53a5b7`. Application source/config/assets match the previously verified `3f2eb28b` production export; intervening engineering changes are docs and audit ledgers.

## Tooling and a separate scenario

Checked prerequisites: `npx` is available, global `playwright-cli` not found. The website already documents its local Python Playwright browser smoke and that environment has Playwright 1.62.0 and Chromium. Do not download a different CLI using a wrapper's npx fallback, install packages, or replace the existing test workflow. Apply the skill's actual-browser, isolated sessions, fresh snapshots after UI change, and console/network verification using the established local browser. This does not claim a playwright-cli run. No external page or launcher link opened.

Other testing skills already address exact command hrefs/copies, failure feedback and timing, menus, benchmark links and asset failure. Independently exercise preference persistence and isolation across real reload, second tab, and fresh session. For each case use a distinct browser context with explicit UA; record fresh accessibility snapshots of both visible installer tablists after each change. Use actual semantic tab clicks, not internal React hooks.

| Viewport | Default OS from explicit emulated UA | Deliberate preference |
| --- | --- | --- |
| 320px | Windows | Linux |
| 390px | macOS | Windows |
| 1440px | Linux | macOS |

In every case: both installers initially select the detected OS without storing a preference; clicking the other OS in the closing installer synchronizes both controls and records the expected persistent local cookie (path /, SameSite=Lax). Actual reload and new tab in that context preserve the explicit preference and both freshly observed accessibility states, while a separately created fresh context selects the detected default and has no preference cookie. Seed an invalid local-only preference cookie in that independent context, reload, verify safe detected default, explicitly select the other OS, and confirm valid cookie replacement. Both real panel commands continue to match their verified SHA-256, ARIA tab-panel association and initial OS ordering remain correct; no actual copy/installer/SLAY execution is needed for this scenario.

## Measured result and disposition

Actual local Chromium run exit **0**, all **3** viewport/UA groups passed, checking both panel accessibility snapshots in six grouped scenario stages per group (**36 grouped selected-state observations**, plus the invalid-cookie replacement observation). Reacquired snapshots on each navigation and tab selection; exact text/role selection and remembered/fresh state verified, no document overflow, browser exceptions, failed local requests or external requests. Browser network routing was allowlisted to the one local static origin; the export's complete file digest manifest remained unchanged. This is browser emulation of UA/viewport, not physical-device or OS installer acceptance.

**Disposition:** no runtime malfunction reproduced; no speculative persistence rewrite or redundant test framework/dependency. Keep this session-flow evidence as a separate skill ledger; coordinated existing smoke additions are owned by their respective skills. Current scope validates session behavior actually present, not a blanket Playwright/cross-browser certification. No source, test or ref change.
