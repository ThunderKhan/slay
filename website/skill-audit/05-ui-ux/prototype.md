# Prototype — applicability and real-flow validation

- Read complete pinned Dua Studio `.agents/skills/05-ui-ux/prototype/SKILL.md` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69` (blob `f077c5c1d8456595b5aa4b37c0a2627272195873`), full `PICKER.md` (blob `f61186257d9b9f7a4ccd672754be030de6e1aec4`), MIT license (Copyright 2026 Emil Kowalski) and upstream/local-adaptation metadata. Upstream `emilkowalski/skills` at `82d613b20ae1ef6e8c1951232d8f8edabf784f95`. No example markup, script, library or picker imported.
- Shared checkpoint `5afd29b39cdb2cd84b874a2daeee57e094516101`. Inspected exact tree/installer source: no prototype route, picker or variant asset in the website. Current `install.tsx` blob `6e212e1cf86a8a6fc0276e1edca708dc04dc2b35` differs from already built verified local affectUI candidate `541832e1524fdcf50092a95307e934fbf6ca14f4` only by the separate Copy `active:bg-site-cobalt-press` class; state, cookie, panel relationships, commands, disclosure and copy handlers are byte-identical. Reused that candidate's production export for the installer-specific test; later changes to other website components and the Copy pressed color are outside this narrowly described test, not falsely claimed as part of this artifact.

## Decision

The skill is a *divergent design exploration* procedure, not an existing-UI review. This task is the latter: the user already selected an exact Prized source-derived landing, crimson SLAY identity and the now-real native terminal artwork. Three alternate designs or a live picker would repeat a choice already made, distort the approved project and add non-product controls to the public website. The skill's isolation rule explicitly forbids production prototype edits without a variant choice. Do not make a fake CLI/dashboard, new speculative hero, mock install/scan/progress action or global number-key shortcut. Existing stack is Next.js/React/Tailwind with local brand tokens; no prototype dependency or second app needed.

Transfer the meaningful validation principles instead: one real control/flow at realistic scale, genuine literal command data, truthful status, immediate selection, preserved existing context across reload, every interaction functional. The approved UI is a working website, not a variant awaiting promotion, and the source-preview install is clearly a local action performed outside the browser. The separate affectUI/animate-expo audits already verified actual keyboard/AX, clipboard failure/retry, copy and reduced-motion states; no redundant fake comparison or arbitrary visual alternative.

## Distinct real-flow check — installer choice survives reload

Actual Chromium at 390 and 1440 CSS px with reduced motion and isolated browser storage. Choose a platform from one of the two existing installers, verify both selectors and their associated accessible panel names, reload the page (new JS app state), verify both still select it and their commands match byte for byte; then use the live Copy button after reload. Three real cycles passed:

| Width / originating installer | Selected | Both after reload | Clipboard bytes (characters) | SHA-256 of exact displayed/copied UTF-8 command |
| --- | --- | --- | --- | --- |
| 390 / closing | Windows | Windows, Windows | 1439 | `8f931e877ba73b299b6c8fcb9b6bc5e3845ccce8983a2230e4cb273bce687680` |
| 1440 / hero | macOS | macOS, macOS | 917 | `bee9d6795ca804e7a0d03995a6646ab27f5b43a09f5939d4fdef728e68f4c01a` |
| 390 / closing | Linux | Linux, Linux | 917 | `bee9d6795ca804e7a0d03995a6646ab27f5b43a09f5939d4fdef728e68f4c01a` |

The local `slay_install_platform` cookie held the exact selected name, and clearing cookies in this *disposable test context only* restored automatic Linux default on reload. The same existing preview string is deliberately shared by Linux/macOS; Windows has its distinct PowerShell string. No external requests, page/console errors, progressbar, prototype variant picker or dead comparison controls during the test. Copied to isolated browser clipboard only; never downloaded, installed, ran code or invoked SLAY, never read user data. Actual preceding integrated ARIA/geometry tests remain the evidence for those features. Native platform installation success and other browser/AT combinations are not inferred from a browser clipboard test.

**Disposition:** prototype generation/picker and promotion phases not applicable; no user-requested divergence, so no implementation or provisional artifacts. Transferable real-interaction/persistence verification passed. No redundant production build, new route, fake state, source change, external service, core/main/ref update or user-choice override.
