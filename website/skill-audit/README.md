# SLAY website skill audit

Scope: existing Prized-source SLAY website in `website/`, not a new design or core engine rewrite. Source catalogue: [ThunderKhan/dua-studio @ c2fc3c7](https://github.com/ThunderKhan/dua-studio/tree/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills). Six parallel reviewers, one skill each; categories processed sequentially; shared branch only. Each record identifies applicable guidance, actual finding, targeted verified fix/evidence or reason no change. No external services or unreviewed executable instructions; no forced changes for unrelated technologies.

Current checkpoint: **189 / 256** skills individually reviewed and fifteen categories verified. Design21 `12a8437`, anti-slop11 `9482ee7`, typography/color8 `0455379`, motion18 `10862f6`, UI/UX21 `4ebd3fae`, frontend17 `77f74db3`, backend16 `a9ba481`, architecture6 `3f2eb28b`, engineering15 `d3f89532`, testing13 `31c58d7`, debugging7 `55fa1fd`, review11 `9497c05`, security13 `47c5f09`, database5 `097cb80`, performance7 exact `b48606c4d88b2341bb20c85ceca1031d3776568c`. Performance acceptance: exact lint/TypeScript/Next16.5.3 static build, 36-copy complete browser smoke, independent 3-width focused browser + local headers. Removed 63,625 redundant RSC body bytes in repeated passive visits; navigation intact. Delayed clipboard-denial retry position now stable (6 of 6 combined cases, zero rect/scroll delta), real manual recovery, durable baseline failure versus candidate pass. Scoped local 12-trial vitals measured, not field grades or universal speed claims; small initial hydration/lower reflow honestly retained. 232 website blobs, 71 nonwebsite unchanged. Security dependency/header fixes retained. Accessibility next.

| Category | Skill count | Review status |
| --- | ---: | --- |
| 01-design | 21 | 21 — verified; [individual records](../design-audit/) |
| 02-anti-slop | 11 | 11 — verified; [individual records](02-anti-slop/) |
| 03-typography-color | 8 | 8 — verified; [individual records](03-typography-color/) |
| 04-motion | 18 | 18 — verified; [individual records](04-motion/) |
| 05-ui-ux | 21 | 21 — verified; [individual records](05-ui-ux/) |
| 06-frontend | 17 | 17 — verified; [individual records](06-frontend/) |
| 07-backend | 16 | 16 — verified; [individual records](07-backend/) |
| 08-architecture | 6 | 6 — verified; [individual records](08-architecture/) |
| 09-engineering | 15 | 15 — verified; [individual records](09-engineering/) |
| 10-testing | 13 | 13 — verified; [individual records](10-testing/) |
| 11-debugging | 7 | 7 — verified; [individual records](11-debugging/) |
| 12-code-review | 11 | 11 — verified; [individual records](12-code-review/) |
| 13-security | 13 | 13 — verified; [individual records](13-security/) |
| 14-database | 5 | 5 — verified; [individual records](14-database/) |
| 15-performance | 7 | 7 — verified; [individual records](15-performance/) |
| 16-accessibility | 5 | 0 — in progress |
| 17-seo | 6 | 0 — queued |
| 18-devops | 12 | 0 — queued |
| 19-observability | 6 | 0 — queued |
| 20-documentation | 11 | 0 — queued |
| 21-product | 15 | 0 — queued |
| 22-agent-workflows | 12 | 0 — queued |

A category is complete only after each skill is recorded and combined changes verified. A no-change or inapplicable skill review must state why. Core remains separate, native deletion/refusal limits unchanged. Main is not updated until website-only result verified and ready for review.
