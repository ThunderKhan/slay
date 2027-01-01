# Mutation testing — bind selected benchmark to its evidence

- Skill: full pinned [mutation-testing](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/10-testing/mutation-testing/SKILL.md) (`f4e993352968b9b188feb991e7e38a81372d2be3`); configuration, bug-hunter, analyzing-results, equivalence, severity, report template and input-format guidance reviewed at the same pin.
- Exact candidate: `f8983588bd01f0d61245ed851ac0116bb0439bce`. All runtime/config/assets/test blobs in the known local export match the exact tree; the two local differences are documentation-only (current README and SOURCE_IMPORT).
- Scope: one high-value manual, non-equivalent source mutant in a disposable build, not a comprehensive mutation score or mewt/muton campaign. No new test framework, production mutation, Git branch, installer execution or external navigation.

## Mutation and classification

Location: `src/components/widgets.tsx`, Estimate's "See measured results" destination. Original `href={run.report}` binds the selected row's report. Deliberate mutation `href={runs[0].report}` always links Current evidence; selected historic run labels, revisions, medians and chart remain apparently correct. Exact original widget blob `09141b73d93abac8acef1f4135100a4947f592cd`; disposable mutant blob `cede2ad1ca0fe68dd2db21809ddfc3c3289c39f3` built successfully with actual Next production export. The changed expression is the sole runtime source difference and was never published.

This mutant is not equivalent: selecting Prior build is reachable and selects a different record whose immutable report differs. The href is consumed by the user's anchor navigation. An observable distinguishing assertion on the selected href separates the behaviors. The original source already does the right thing; this is a Tier 3 functional integrity gap in the test (correct scientific provenance per selected run), not an observed vulnerability/bug in the original application.

The previous browser smoke exercises all four selectable runs and asserts selected state, displayed medians and only the final Current revision, yet doesn't observe the link. It reports benchmark success while readers would be sent to an unrelated study. The user's request for scientific comparison with durable evidence makes this a meaningful priority. Previous intentional font/heading/optimized-assertion negative tests and the parallel install-link/dual-panel coverage are separate and not double-counted here.

## Independent known expectations

Fetched the three immutable report files and verified the actual full-runtime revision prefixes, stated medians and the two historical study section headings:

| Selected run | Runtime | SLAY / npkill median (ms) | Exact evidence revision and target |
| --- | --- | --- | --- |
| Current | 720ff8f | 2.56 / 213.54 | `33c31b01deb503d9884087199810944cb2e53577`, docs/evidence/T014_STUDY_CURRENT.md |
| Prior build | f31fe51 | 4.51 / 227.43 | `1ac3ad12e51cd686d436b60c7e9c1498ebb7f07d`, docs/evidence/T014_STUDY_INTEGRATED.md |
| Study 1 | 828bc63 | 2.81 / 237.02 | `a491fd4b7fbc7973a43972bf1c0298813acc130d`, docs/evidence/T014_STUDY_RESULTS.md#first-run-conditions-and-provenance |
| Study 2 | 912551c | 2.75 / 227.12 | same historical report, #replication-on-a-second-linux-runner |

Report file blobs respectively `6e2b7fe504cd8ae97bee19b15bbac7d2a5e55b96`, `60a1f5fadbfe737408cbc6944f8852d3d9a5b8e5` and `44bd6669f5986bca756341d78c8e72ff4c1ac15c`. This is an independent expectation set, not a test importing the app's own `runs` array. No claim changes; each is still the particular full-stat warm 64-project stratum, not universal performance.

## Reproduced survivor and killed regression

Exact previous smoke `7164ba4812b7298cf335f333af1d589298e0ac3a` versus proposed benchmark-only body change `dd5117f9b53fad2e8574211bbf329547f1b4c1e3`. Run the same actual Playwright Chromium smoke through loopback HTTP static servers, using disposable screenshot directories. Inspect links without following them. Test change checks default Current report href, then every selected run's revision in its existing live output and its exact immutable report href alongside the original state/median assertions.

| Candidate / test | Actual result |
| --- | --- |
| Wrong-report mutant / original smoke | Exit 0 at 1440, 390, 320; all reported PASS benchmark despite wrong link |
| Wrong-report mutant / improved smoke | Exit 1 at desktop, specific assertion `('Prior build', 'benchmark report href', 'https://github.com/ThunderKhan/slay/blob/33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md')` |
| Unchanged exact static export / improved smoke | Exit 0; all three widths and original interactions passed, selected report/revision assertions passed |

One manually generated mutant, one observed real survivor before, zero after; zero equivalent, skipped, timeout or inconclusive cases in this bounded experiment. Raw kill rate 0/1 → 1/1 only for this designated mutation; not a suite-wide adequacy estimate. The runtime widget remains unchanged. Only the smoke's benchmark loop is proposed, disjoint from the parallel installer/footer-guide tests. No additional application source changes or deploy.
