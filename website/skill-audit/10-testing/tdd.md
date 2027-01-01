# tdd — one durable missing-artwork regression

- Full pinned skill: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/10-testing/tdd/SKILL.md`, `tests.md` and `mocking.md`.
- Exact starting website `ThunderKhan/slay@f8983588bd01f0d61245ed851ac0116bb0439bce` (app runtime byte-identical to accepted 08 `3f2eb28b`). Existing reviewed smoke: `7164ba4812b7298cf335f333af1d589298e0ac3a`.
- **Keep one narrow durable behavior-derived test.** Root and peer agreed the browser seam is valuable: on a genuine local logo asset request failure, people should still see SLAY's name, retain accessible home navigation and use installer/terminal evidence. No new testing framework, internal-component spy, or extra runtime implementation within this skill.

## Red/green proof and scope

A peer's `break-ui` exploratory audit aborted actual local wordmark.svg (and separately terminal.svg) in Chromium. The original page kept alt semantics, geometry and controls, but the real visible logo was lost in the browser's broken-image rendering. The user expects the brand identity and original art to be clear; the approved correction uses text fallback **only on genuine image error**, not fake terminal captures or a general redesign.

The peer's exact minimal candidate `chrome.tsx` blob `751523fcddb99954e26e5592e61adc330f986080` independently passed lint/typecheck/static export and paired actual 320/390/1440 browser checks: all nine healthy brand rasters pixel-byte-identical to baseline, all three actual failed images replaced with bounded visible SLAY text, accessible home links and standalone name, no overflow or secondary UI errors. This is complementary to existing normal asset smoke and the peer's individual ledger.

Retain the behavior as a single separate 320×700 Playwright context after the current normal viewport loop. Mock only the public external-to-component browser network seam by aborting the exact local wordmark.svg request. Observe the user's actual visible link text and semantic role, not React state/event call counts:
- both distinct SLAY-home links display visible text and retain actual `/` destinations;
- lazy large footer wordmark has visible accessible SLAY text, text geometry contains the glyphs, and page retains no horizontal overflow;
- changing OS in one installer still updates the other; actual terminal capture still loads and its full-size destination remains real;
- only the expected image request failures are accepted, no page/HTTP errors.

Executed the exact proposed QA block in separate local contexts. **Red:** original immutable 3f2eb28b page failed waiting for visible SLAY fallback inside the first named home link (5-second timeout, real asset failure). **Green:** exact approved 751523fc fallback build passed all assertions and captured fallback in actual Chromium. The source runtime had already been independently fixed/proved by the peer, so this is a durable red/green regression demonstration, not a claim that the committed test historically preceded that independent fix. Existing production smoke continues to require real images and fonts on the normal path. The new test does not execute any installer, navigate external pages, or replace actual terminal art.

Existing tests from earlier work use the same public behavior pattern: malformed OS cookie restoration, clipboard denial/manual recovery, missing/corrupt font, and optimized QA false success. Keep those rather than add duplicative white-box unit frameworks. The root/other workers integrate a common local-origin request guard and isolated output setup; this new context must reuse that guard and reject out-of-origin requests, retaining the single intentional local wordmark abort. Combined exact final smoke will verify all coordinated hunks.
