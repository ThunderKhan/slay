# analytics — measurement discipline without new tracking

- Source: [pinned full skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/21-product/analytics/SKILL.md) and [event library](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/21-product/analytics/references/event-library.md). Applied decision-first measurement, explicit definitions, independently reconciled values, matching observation windows and privacy minimization. Did not invoke implementation/provider setup examples or account tools.
- Reviewed [exact `3ee59b8`](https://github.com/ThunderKhan/slay/tree/3ee59b8f5db9b3b341bfa518fea7e414808e1ccd/website), audit-index-only checkpoint after accepted observability. No optional product-marketing context file found. Product goal is a truthful, easy-to-understand native cleanup source-preview landing page, not a lead form, ecommerce checkout or telemetry application.
- **Partial applicability; no source change.** Numeric evidence communicates measured native CLI behavior, not visit analytics. No authorized live visitor, conversion, attribution, account or cohort dataset. No tracking integration, remote provider or private data collection.

## Existing numerical evidence

Recomputed the exact displayed two-decimal medians independently from the four named data rows in [widgets.tsx](../../src/components/widgets.tsx), rather than treating different revisions/hosts as one observation window:

| Selected run and revision | SLAY (ms) | npkill (ms) |
| --- | ---: | ---: |
| Current `720ff8f` | 2.56 | 213.54 |
| Prior build `f31fe51` | 4.51 | 227.43 |
| Study 1 `828bc63` | 2.81 | 237.02 |
| Study 2 `912551c` | 2.75 | 227.12 |

Current and prior rows reconcile to the independent pinned [current study report](https://github.com/ThunderKhan/slay/blob/33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md). It records 480 prespecified CLI invocations and 52,480 validated candidate observations across defined strata; the displayed primary condition is **20 matched pairs**, 64 disposable projects, Linux full-stat warm-repeat scans including startup. The report says raw observations were independently reproduced earlier, including descriptive statistics and paired intervals. This review did not rerun CLI experiments or re-read the raw archive. The UI intentionally uses within-run medians, separate hosts and revisions, links to each evidence report, and explicitly disclaims universal/cold-device claims. Do not infer a causal improvement across hosts or equate a ratio of rounded medians with the independently computed median paired ratio. Previous actual browser checks verified selector changes and paired values/links together.

## Tracking boundary

The established [package](../../package.json) contains the static Next/React UI, not an analytics SDK dependency or data endpoint. Actual guarded browser evidence includes zero off-origin requests during defined scenarios. The operating-system choice cookie is UI preference, not an analytics identity. These source/local facts do not establish what infrastructure or provider logs exist at a hosted deployment. No real-user denominator/window or event stream was inspected or collected.

The two install CTAs copy a source-preview command. A copy, docs link, platform tab choice, or GitHub visit is **not** an installed product, completed checkout, purchase, signup, active user or verified cleanup. Do not fabricate a funnel or conversion rate from browser smoke tests or native benchmark samples. In this private preview no published collection/pixel, marketing UTM campaign, session replay, fingerprinting or conversion event is needed.

If actual public-product analytics are requested later, first name the decision and eligible observation window; define an optional minimum coarse event such as an already-authorized source-preview command copy outcome with controlled platform/placement/outcome fields, no raw clipboard text, unique visitor ID, paths, filenames, scan output or personal information. Clearly distinguish a copy from installation and verify privacy/consent requirements before any implementation. Match closed numerator/denominator windows; use documented event definitions and retention, with real-user validation, not a guessed conversion rate.

No analytics provider provisioning, outbound traffic, tracking scripts, data export, source code, dependency, instrumentation, public indexing, deployment or native changes.
