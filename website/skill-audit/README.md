# SLAY website skill audit

Scope: existing Prized-source SLAY website in `website/`, not a new design or core engine rewrite. Source catalogue: [ThunderKhan/dua-studio @ c2fc3c7](https://github.com/ThunderKhan/dua-studio/tree/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills). Six parallel reviewers, one skill each; categories processed sequentially; shared branch only. Each record identifies applicable guidance, actual finding, targeted fix/evidence or reason no change. No external services or unreviewed executable instructions; no forced changes for unrelated technologies.

Current checkpoint: **40 / 256** skills individually reviewed; design category verified `12a843751c8e740f83eef280dbf505b10b48139c`, anti-slop verified `9482ee7988815eada5c7272b714fca473f1ba357`, typography/color verified `0455379fb1350817963a4bb5c2e242ba2ff885d2`. Exact website blob check, build, 31 integrated cases + smoke on `9e00640`, 12 final typography cases and exact clipboard retests. The original Prized structure, SLAY identity and truthful product claims remain authoritative. Separately requested [one-command preview](one-command-preview.md) and [matched benchmark](install-preview-benchmark-consistency.md) verified; not additional catalog skills.

| Category | Skill count | Review status |
| --- | ---: | --- |
| 01-design | 21 | 21 — verified; [individual records](../design-audit/) |
| 02-anti-slop | 11 | 11 — verified; [individual records](02-anti-slop/) |
| 03-typography-color | 8 | 8 — verified; [individual records](03-typography-color/) |
| 04-motion | 18 | 0 — in progress |
| 05-ui-ux | 21 | 0 — queued |
| 06-frontend | 17 | 0 — queued |
| 07-backend | 16 | 0 — queued |
| 08-architecture | 6 | 0 — queued |
| 09-engineering | 15 | 0 — queued |
| 10-testing | 13 | 0 — queued |
| 11-debugging | 7 | 0 — queued |
| 12-code-review | 11 | 0 — queued |
| 13-security | 13 | 0 — queued |
| 14-database | 5 | 0 — queued |
| 15-performance | 7 | 0 — queued |
| 16-accessibility | 5 | 0 — queued |
| 17-seo | 6 | 0 — queued |
| 18-devops | 12 | 0 — queued |
| 19-observability | 6 | 0 — queued |
| 20-documentation | 11 | 0 — queued |
| 21-product | 15 | 0 — queued |
| 22-agent-workflows | 12 | 0 — queued |

A category is complete only after each skill is recorded and combined changes verified. A no-change or inapplicable skill review must state why. The core remains separate and native deletion/refusal limits unchanged. Main is not updated until website-only result is verified and ready for review.
