# Improve codebase architecture — keep release guidance at one real seam

- Skill: full pinned [improve-codebase-architecture](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/08-architecture/improve-codebase-architecture/SKILL.md) (`f1eabb568464f03ae79a3346fc1918fdde6d8285`) and HTML scaffold (`e39e8255b8797cf8257d014fb6658fb533f3a399`); shared codebase-design vocabulary (`3f63c8146dd2604b419c929e9876b90c30d410e9`) and deepening reference (`cd94075cfd754d147555c5d747a16431ed4c7dd8`).
- Audited website: `0be15b6009eb8dafd327f26225bf970e297593fa`.
- Result: one strong, concrete documentation-reference locality fix; keep other existing modules, seams and imported design.

## Explore and deletion test

The complete Git tree has no GLOSSARY.md or ADR directory. The actual imported product/design documentation governs language and geometry. Reviewed the latest 70 website commit subjects and 22 relevant commit file sets: installer and Ports changed 4 times each, chrome 3, bands and browser QA 2 each, widget/hero/demo 1 each. Read the exact composition and hot modules. The existing page composes one static route using named sections and Band proportions, not an application needing new routing or a remote service.

- **Install** has a useful deep interface: deleting it moves synchronized OS selection, current-shell commands, cookie handling, tabs, manual copy recovery and pin evidence into two call sites. Existing Copy handles actual asynchronous clipboard behavior and failure; no speculative adapter or extra hook is justified.
- **Ports**' single mode table and selected state produce both output selectors, both command representations and the same example panel. Deleting this locality recreates command/selection drift. Current browser tests cross its user-facing interface.
- **Chrome** already shares the main navigation data between desktop and mobile. **Estimate** binds the selected run, displayed median/host, accessible announcement and durable report from the same immutable run record. **Regions** uses one data set for support labels and responsive decorative marks. These modules earn their keep; no new abstraction merely to reduce source lines.
- The installer metadata currently maps all three tested OSs correctly. Do not introduce an expanded platform registry for hypothetical future platforms or combine independent state machines because their tab markup looks similar.

## Strong candidate: preview install guide locality

The static HTML on the exact runtime has two installer instructions linking to `e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md`, but the footer's **Install guide** goes to the mutable integration branch's `docs/DISTRIBUTION.md`. Read both documents from the repository: distribution rehearsal blob `d42e68bfa5e9462857506b0e888e2d8e84487571` assumes the reader already possesses a trusted OS archive, independently trusted digest and matching installer source and says Python is not required for that binary-only route. The [pinned preview guide](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md) (blob `4bf256ca6a554d06ddef07b059624b36efd6ba72`) actually documents the site's one-paste source preview, Python 3.12+ and Clang prerequisites, exact reviewed launcher generation and trust, temporary PATH, matching uninstall and optional first-stage checksum. There is no public binary archive. This is a demonstrated reference inconsistency, not a prospective style concern.

Before: installer guide constant → two installer links; separate mutable distribution href → footer Install guide.
After: installer guide constant → both installer links and footer Install guide.

Export the existing `installGuide` constant from `install.tsx` and consume it in `chrome.tsx`'s footer link map. Both are existing client modules; no server module import, new dependency, cycle, adapter or new module. The seam is an existing direct reference rather than an invented release registry. This puts the preview-guide pin in one place: leverage for every visitor, locality for the next pin change, no competing installation instructions. The footer label, order, layout and all launcher bytes remain identical.

## Verification

- Actual runtime/config/asset blobs in the immutable baseline match the requested commit; the only two non-ledger mismatches in that existing local tree are the newer README and Python QA file, neither alters production output. Build used exact runtime source plus only these edits.
- `install.tsx` `945d691e6e5820f968a9ecc44ec4eb2d8a2e1886` → `028ca7cb795b2667e00350f17ba1b230227a1726`; `chrome.tsx` `4e98e5cbc25d15dddae80e5e73c107111fb472f9` → `c8a86d7439792f1b1f41855b9d76967c165d0f26`. Isolated `npm run check` (lint, TS, production static export) exited 0.
- Parsed generated index: exactly three relevant guide links, all the same exact full immutable source-preview URL. Real local Chromium at 1440, 390 and 320 clicked all three links using a test-only preventDefault capture; destination and complete click sequence matched, zero external requests, page errors or document overflow. At each width all three OS selectors retained exact pinned command SHA-256 and both installer links retained the same destination. No command execution.
- Reviewed alongside the separate codebase-design worker. The imported skill's separate CDN HTML report and interactive grilling would not serve the current user-authorized full-site skill audit; no outside service was used, no speculative interface proposed. This ledger records the actual evidence, fix and top recommendation instead. No changes to core, release status, deployment or existing approved visuals.
