# coverage-analysis — close a demonstrated browser-test blind spot

**Review:** complete with focused test-only improvement. Read the full pinned Dua Studio `10-testing/coverage-analysis/SKILL.md` (blob `7e171db0ccb636a40c7ae3683f91fee1c6a91272`) at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. No bundled reference file; linked native LLVM/GCC/fuzzer docs concern tools not used by this website. The skill is specifically coverage-guided fuzz-corpus analysis, not a reason to instrument the Blood core or claim arbitrary JS line coverage. No fuzzer, corpus, compiler instrumentation, or new coverage library is appropriate for this static Next export; those metrics were not run or claimed. The transferable principle is to identify genuinely unexercised meaningful behavior and verify that a strengthened harness distinguishes a good result from a bad one.

Baseline exact shared website `f8983588bd01f0d61245ed851ac0116bb0439bce` (tree `53a0181a046bff22bcb077619426d066ec53a5b7`), `website/tests/browser-smoke.py` blob `7164ba4812b7298cf335f333af1d589298e0ac3a`. Runtime source/config/assets unchanged since verified `3f2eb28b2a5383c2a981248ec2cdcf514d8a7357`; the intervening engineering changes were documentation and ledgers.

## Actual missing durable coverage

The previous smoke tested the hero install code's exact digest and clipboard, and whether the second selector changed. It did not verify the second panel's own label/association, literal command digest or exact review URLs, and never asserted the footer's shared immutable preview guide. Category 08 fixed the stale footer link, and an independent scratch browser acceptance exercised both panels' exact guide URLs; that behavior deserves durable regression coverage. A visitor should see the same reviewed source-preview documentation from both install panels and footer, not a different moving-branch distribution guide.

Add only the following checks in the existing browser smoke, no extra framework or runtime changes:

- For the footer, assert the accessible Install guide link's exact `e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md` URL.
- Require exactly two installer tablists. For each selected Windows/macOS/Linux tab, check each panel's ARIA ID and label relationship, selection, literal command against the independently pinned existing digest, and translation protection.
- Check each panel links the matching exact reviewed launcher (`i.ps1` for Windows, `i.sh` for Linux/macOS) and the full commit's preview guide. Compare literal hrefs; **never navigate to them or run a command**. Actual copy/sentinel cases belong to the separate coordinated e2e-testing skill; no overlapping copy-action change.

Proposed isolated harness blob `fe32c919a451f2ef95bd41d08b06edae9ad93d08`: two insert-only hunks around the existing installer loop, compatible with other workers' distinct test changes.

## Verified difference in actual browser

Used the exact local production export from the prior independent verified category-08 build; source identity above verified. Fresh normal enhanced smoke passed at 1440/390/320px (3 groups, 6 actual PNG captures). Both test-only stale-guide mutations were made on separate disposable copies by changing *only* one href in generated HTML and its respective actual client JS expression, so hydrated website behavior reflects the controlled error. The generated export's unchanged content manifest was confirmed after all runs. All browser network routes were allowlisted to the local static origin; there were zero external requests. The previous and strengthened actual smoke scripts ran separately against these same fixtures:

| Actual fixture | Existing harness | Strengthened harness |
| --- | --- | --- |
| Good exact production export | Previous verified acceptance | PASS all 3 viewports |
| Footer alone points to older branch-based DISTRIBUTION.md | PASS all 3 — missed regression | Correctly fails `desktop, footer pinned preview guide` |
| Only closing installer guide points to older branch-based DISTRIBUTION.md | PASS all 3 — missed regression | Correctly fails `desktop, placement 1, Windows, pinned preview guide` |

All five planned cases behaved as expected, run exit **0**; the expected assertion rejections are the measured detection, not platform site crashes. No broken href was followed, no SLAY command executed, no app/asset/build artifact in the actual repository modified, no dependency installed. Python test syntax checked. No percentage claimed for the entire application, fuzzing coverage, mutation score or untested states. This is one narrow, reproducible improvement to the durable browser harness, with the original source, terminal presentation and release gates held fixed. Combined category acceptance must rerun the integrated harness after coordinated test patches.
