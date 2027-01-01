# to-tickets — existing audit tracker and blocking edges

- Full pinned skill: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/09-engineering/to-tickets/SKILL.md`. No linked auxiliary reference files.
- Exact inspected website: `ThunderKhan/slay@d447cb9a6fa42d78fd89f0274f3a78ff6621e464`.
- **Reviewed the already-approved work breakdown; no new tickets, trackers or runtime changes.** User requested a complete 256-skill website audit using six reviewers, one skill each and sequential categories in a shared branch. That is an existing explicit work breakdown, not permission to generate duplicate GitHub issues, establish a tracker externally, or expand native T013/T014 work.

## Existing tracer-bullet work units

Each catalog skill is the smallest named, independently reviewable task. Its individual ledger records the actual requirement, precise source, concrete finding or justified N/A, and a verified change if necessary. An applicable fix delivers a whole website experience (visible control/meaningful result, its relevant client-state and accessibility behavior, and regression evidence) rather than only an isolated styling/API layer. An irrelevant backend/database/agent technology is reviewed honestly without invented infrastructure or fake output. There is no schema/API layer when the actual static page has none.

The existing `website/skill-audit/README.md` is the authoritative progress tracker. At this checkpoint 118/256 skills and categories 01–08 are verified. The remaining 138 skills occupy the following existing category acceptance gates, with **workflow** dependency edges (user-requested order, not invented code dependencies). Each category's current six-worker frontier contains distinct skills not already completed; independent skills within it may proceed in parallel. Source hunks touching the same behavior are coordinated before integration. Category acceptance is blocked by every assigned skill's ledger and the combined runtime/QA verification.

| Existing category gate | Remaining skills at checkpoint | Blocked by | End-to-end acceptance |
| --- | ---: | --- | --- |
| 09 Engineering | 15 | 08 verified (satisfied) | Preserve approved scope; identify actionable implementation/QA gaps, verify fixes and evidence. |
| 10 Testing | 13 | 09 accepted | Verify real browser/behavior and adversarial regression tests; strengthen only genuine gaps. |
| 11 Debugging | 7 | 10 accepted | Reproduce observed issues with clear failure evidence and verified narrow repairs. |
| 12 Code review | 11 | 11 accepted | Review integrated changed behavior, contracts, maintainability and regressions. |
| 13 Security | 13 | 12 accepted | Review actual static/client/launcher trust boundary and documented affected Next version with first-party evidence and tested remediation if justified. |
| 14 Database | 5 | 13 accepted | Verify no hidden database requirement; avoid creating storage/services not used by this page. |
| 15 Performance | 7 | 14 accepted | Measure actual browser/runtime costs and relevant responsiveness; preserve honest pinned benchmark conditions. |
| 16 Accessibility | 5 | 15 accepted | Verify meaningful content and interactive modes, keyboard/focus, contrast/reflow and assistive semantics. |
| 17 SEO | 6 | 16 accepted | Correct actual metadata/link structure while respecting intentional development noindex until authorized release. |
| 18 DevOps | 12 | 17 accepted | Review build/deployment evidence and existing independent site root; no unsolicited publication. |
| 19 Observability | 6 | 18 accepted | Verify actual errors and diagnostics; avoid unsolicited telemetry/data collection. |
| 20 Documentation | 11 | 19 accepted | Align instructions with exact preview commands, prerequisites, output/evidence and unsupported limits. |
| 21 Product | 15 | 20 accepted | Validate working user journey and truthful outcomes, not arbitrary added features. |
| 22 Agent workflows | 12 | 21 accepted | Verify safe, scoped review process and final integrated handoff. |

Acceptance per skill: full pinned skill/reference read, actual applicable mechanism investigated, minimal patch independently verifiable or explicit evidence-backed no-change, source/ledger blobs delivered to root, combined category exact Git/build/browser checks performed where applicable. No dependency gets counted twice. The final website-only review/handoff is blocked by all 22 category acceptances; it is not permission to publish artifacts, merge main, or certify unrelated native release/deletion gates.

## Decision

The existing per-skill ledger/ordered category index already solves the tracker requirement and is more precise than creating a second plan from a general skill. The user approved granularity and sequencing directly; no duplicate questionnaire or tracker setup is needed. Do not publish issues, label or close parent tickets, or create parallel local scratch ticket files. Exact source runtime is unchanged from prior accepted category; no redundant build. Root alone integrates the shared branch and keeps the authoritative count current.
