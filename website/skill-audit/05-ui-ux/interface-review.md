# Interface review — branch change, not a fresh redesign

**Skill:** [interface-review, pinned complete source](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/05-ui-ux/interface-review/SKILL.md) `5430aa6f297faca3c61cf85feac9475dded515e0`; scope-resolution and removed-signals references, plus [better-interface](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/05-ui-ux/better-interface/SKILL.md) orchestration and review-format read. Loaded the seven owning better-* domain skills at the same pin; used the existing domain-specific audit evidence and targeted current-revision checks. The review itself is read-only.

## Scope

| Field | Value |
| --- | --- |
| Target | Remote shared website branch change `main...356250b1` (exact SHA, not moving ref) |
| Base / merge base | Repository default main at `c82927c01642f0461a3d6be70cfff81f1a94590c` |
| Head | `356250b1d9c10b55f1ab349a1faed56b9dab703b` |
| Commits | GitHub compare: 60 committed, 0 behind; no uncommitted files in the remote immutable revision (not a claim about user-local worktrees) |
| Files in scope | 78 changed, 65 audit/verification records treated as evidence rather than rendered surfaces; 9 rendered source files, 3 project convention/docs, 1 browser regression test. Read the complete substantive endpoint diff, including both removed and added sides. |
| Excluded | 65 added audit-record files (not new UI); no changed lockfile, generated output, fixture binary/media or vendored source in this compare. The authored image consumers were inspected; terminal capture bytes did not change. No native runtime/other repo scopes in this range. |
| Surfaces expanded | Sole route `src/app/page.tsx`, one layout/global token consumer, hero/header/footer (chrome), paired installer instances/shared Copy incl terminal-workflow chips (bands), output examples (ports), benchmark/platform/reveal (widgets), native capture/miniatures, safety/closing. All actual landing sections included; no further independent app routes or omitted distinct package. Nine modified runtime sources inspected; unchanged demo consumer checked for known issue below. |
| Stated intent | Commit subjects and website design.md, AGENTS.md and README: preserve original Prized-derived page and actual SLAY identity, verify targeted design/anti-slop/type/motion fixes and exact checksum-pinned source-preview, retain honest platform/support/benchmark limits. |

Next/React/Tailwind local static export with native semantic controls; no new library or layout requested. This is a branch-risk check of changes already made, not every future possible desktop/mobile/AT configuration.

## Coverage

| Domain | Evidence / owning review | Result |
| --- | --- | --- |
| Accessibility | Global focus alias/forced-colors, skip-to-main, deleted checkbox replaced static named list, target/reveal rules, tab IDs and keyboard handling, real named installer panels and AX tree. Prior keyboard/forced-motion and actual touch cancellation evidence. | No new blocking semantic/name regression in checked paths. Partial visible compact-copy recovery below. Physical assistive-reader/device and exhaustive criterion audit **Not verified**. |
| Layout | Source minmax rows, supported width/wrap changes, anchor clearance, two installer/benchmark/outputs; 24 output states and four widths at 100/200% verified. | Clear for changed checked output/layout paths; existing demo caption predated this scope. Other locales/RTL not verified. |
| Writing | Removed build instruction replaced pinned one-paste source-preview with explicit dependencies/architecture/download/PATH/release caveats; safety boundaries retained, report links/revisions separate, command error/confirmation; no CMS/locale catalogue in sole static page. | One incomplete new visible failure variant below. |
| Typography | Existing local font roles/section hierarchy, removed break-all changed argument-bounded wrapping, title/frame source, 100/200% output glyph containment, prior typography audits and actual exact docs. | Clear of introduced/regressed truncation in inspected changed output states; prior caption issue listed separately. |
| Colors | New green corrected, contextual ivory/crimson focus token vs prior fixed crimson, selected geometry in forced colors, unchanged palette and earlier exact-pair contrast evidence. | Clear of new contrast/state loss in changed audited roles; exhaustive all-pairs remeasurement not claimed. |
| UI polish | Real terminal/capture, native support list, semantic workflow icons, actual pinned benchmark widget. Earlier better-ui proof and exact static asset review. | One incomplete feedback recovery variant (writing), existing title geometry separately tracked. No replacement art or shadows. |
| Motion | New visible/offscreen shimmer pause, focus/reveal fallback and reduced-motion hover gates, proportional transform, immediate selectors, nav Escape/focus. Prior integrated exact-runtime evidence. | Clear of introduced motion regressions in reviewed rules; physical 120Hz, all engines not verified. |

## Removed-signal check

Removed old `[id] scroll-margin-top` is equivalently replaced by sticky-header-aware root scroll padding; global outline kept with appropriate surface focus token. Platform label/input/Highlight ARIA intentionally removed with faux nonfunctional toggle behavior; actual static named support list/focus anchor replaces it. Copy visible `aria-live` was moved to stable feedback span/status, not deleted. Output pre overflow transferred to its own named/focusable tabpanel with native `overflow-auto`; keyboard roving and labels added. Removed colored decorative underline does not remove a link (it was static scope text), and removed arbitrary folder-histogram illustration replaced real labeled sample table. Placeholder pricing-style variable names and earlier report summary replaced exact revision/host/report values; no old scope or release warning removed. Original off-screen reveal CSS hidden unenhanced static content; enhancement gate improves no-JS reading and focus. Reviewed every actual runtime hunk and removed side against signal table; no unmatched removed accessible name/alt/focus/reduced-motion requirement on inspected changed controls.

## Findings

| Severity | Domain | Status | Location | Before | After / recommended follow-up | Why |
| --- | --- | --- | --- | --- | --- | --- |
| MEDIUM | Writing / UI feedback | Introduced (incomplete new failure state, not loss of an existing error mechanism) | `website/src/components/install.tsx:90–130`, compact `Command` consumer in `website/src/components/bands.tsx:391–401` | Base silently returned on denied clipboard. Change adds failure X icon, title and sr-only polite retry/manual guidance, but `command=true` branch still always displays only raw command text + icon; full installer already shows visible recovery paragraph. | Add compact adjacent visible retry/manual selection only after actual copy failure, a usable exact-command manual-copy path, stable single live announcement; leave idle/success geometry and full installer unchanged. Coordinate separate focused implementation without touching new installer tab associations. | Sighted coarse-touch reader sees unexplained X on literal command; recovery wording is only 1×1 clipped live text and a title whose hover is unavailable. Not the HIGH "no way to recover" case since a retry/manual explanation exists semantically and normal retry is possible; incomplete visual parity is meaningful. |

### Pre-existing (not caused by this range)

| Severity | Domain | Location | Issue |
| --- | --- | --- | --- |
| HIGH | Layout / writing clarity | `website/src/components/demo/index.tsx:9–15` (same blob on base and reviewed head) | Factual “disposable projects” caption clipped and dots overlap at narrow 320/390 and 200%. Separate better-ui review reproduced and verified a header-only correction (proposed blob `4be2122b5279ca8a8959ba19136569efa70c87da`) for coordinated integration; actual terminal art untouched. It is **not** an introduced regression at this exact reviewed commit. |

Menu overscroll chaining was not reproduced and is not a finding in this review.

## Verification

- Read-only GitHub compare/main/head and exact source hashes, no checkout/writable-user-tree changes; build an isolated exact-revision source export with `npm run build && npm run typecheck`, both passed. Existing prior native installation evidence is linked in README (all three actual paste tests); no shell commands run in web review.
- Chromium 320/390/768/1440 at 100/200% root text, three modes each = 24 cases. Checked literal command stripe glyph rectangles and associated selected output panel, no clipped glyphs/vertical text outside panel in tested cases, no page horizontal overflow. JSON 320/390 uses actual focusable native horizontal scroll (365px content in 280/350px panel); JSON stream wraps, terminal image remains static. Original exact command bytes and example states retained, including nulls. 
- Both actual OS groups have unique ID references to a real panel, selected panel named by selected tab; copied Windows command matches exact pinned SHA-256 `8f931e877ba73b299b6c8fcb9b6bc5e3845ccce8983a2230e4cb273bce687680`, verified clipboard bytes without executing. Output keyboard End then Tab reaches selected pane. Chromium CDP AX tree found no unnamed exposed button/link/tab/checkbox. All same-document targets resolve. Prior benchmark select retains pinned f31fe51 values 4.51/227.43ms and exact integrated report. No page errors or failed local assets during passing interaction checks.
- 390px coarse-touch failure test injected denied `navigator.clipboard.writeText` (local synthetic failure, not real system failure). Small dry-run chip tapped → `data-copy-failed=true`, actual X icon and literal command; computed existing recovery live text clip inset(50%), 1×1px, hover false, title carries same wording but not visible inline. Full install failure under same test shows actual visible "View the full command and select it to copy manually, or try Copy again." Distinguishes proven incomplete compact variant from merely imagined flaw.
- No fresh physical-device/real AT readout, full WCAG certification, RTL, arbitrary user text-spacing overrides/reduced/forced matrix for every control, external docs navigation or production release verification claimed. Prior integrated checks documented at their exact runtimes; no speculative new issue.

**Verdict:** Approve the *change-scoped* reviewed paths on the seven inspected domain portions (no introduced/regression HIGH in confirmed scoped tests), with the single MEDIUM compact-failure correction explicitly remaining and the pre-existing HIGH caption already addressed separately. No broad WCAG/readiness or release sign-off. Follow-up implementation and verification must be distinct from this read-only review; only root coordinates source changes.
