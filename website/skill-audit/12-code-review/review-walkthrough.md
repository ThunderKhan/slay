# Review walkthrough — exact branch scope without an unsolicited artifact

- Full pinned [review-walkthrough](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/12-code-review/review-walkthrough/SKILL.md) (`fff168a0e0edd2d80843a07e516c749e11da7b1e`); read its complete bundled renderer (`d525a2f0981650507341c9844214c4461944d435`) as text. It requires a complete verbatim captured unified patch, each file diff exactly once, supported finding anchors and null PR metadata when no associated PR. No renderer, template or external comment command executed.
- Exact website audit head: `155e3a651ca6c77d70683578dccd870161d2ef58`.
- Result: applicable scope/comprehension discipline; no separately requested interactive HTML review, no source or test change.

## Actual branch scope

GitHub repository metadata identifies its default branch as main, not an assumption. The exact default branch ref resolves to `c82927c01642f0461a3d6be70cfff81f1a94590c`, the original actual Prized import. Read-only exact SHA comparison reports that same merge base, 105 commits ahead, zero behind, 174 changed paths. All paths are under website/. No core/runtime outside the landing, no lockfile, native terminal art/image/font asset or Vercel configuration change in this review range. Previous exact branch PR/head checks find no associated PR; no PR metadata/comment-export target can be supplied. This is the committed remote scope, not a claim about an unavailable local user's uncommitted work.

The actual comparison lists 16 non-ledger paths (all with text hunk data) and 158 evidence/index paths. Grouped by dependency and user-facing intent, rather than 105 commit titles, the review reading order is:

| Step | Actual files in branch comparison | What to review against existing evidence |
| --- | --- | --- |
| Design and page composition | `src/app/globals.css`, `src/app/page.tsx`, `design.md`, `AGENTS.md`, `SOURCE_IMPORT.md` | Local font/color/spacing tokens, static focus/motion/skip-link and enlarged-text behaviors; original import provenance remains historical and canonical current design constraints stay explicit. |
| Header, hero and install journey | `src/components/chrome.tsx`, `hero.tsx`, `install.tsx`, `wings.tsx` | Existing navigation/brand, scoped wordmark failure fallback, deterministic skyline/motion, OS state, two real entry points, exact reviewed literal launcher and copy/manual recovery. |
| Workflow and measured evidence | `src/components/bands.tsx`, `demo/index.tsx`, `ports.tsx`, `widgets.tsx` | Accurate sample scope, real terminal capture/inspect action, selected output modes, truthful warm-run medians and immutable reports, platform support labels; no invented native capabilities. |
| Build and verification | `package.json`, `README.md`, `tests/browser-smoke.py` | Static export-compatible commands, local QA instructions, independently pinned values, actual failure/copy/keyboard/asset checks. |
| Review evidence | 158 changed/added design-audit and skill-audit paths | Existing [central index](../README.md) and categorized individual evidence, including separately counted follow-up records. Do not mistake number of changed files for number of completed skills. |

File paths above are relative to website/. The 10 runtime source files, five docs/package files and one test file are all represented once; the existing central audit index is the right detailed navigation. Current actual index reads 153/256 skills, eleven verified categories, code review next. It retains exact build and independent browser acceptance, including measured 200% fallback behavior and explicitly unresolved scope limits. This is a logical reading map, not a replacement for current code-review findings or a complete new formal review.

## Why no HTML export, comment command or new action

The imported skill is specifically an interactive branch-diff artifact when explicitly called. The user's ongoing request is to apply the catalogue to the existing website, one skill at a time; no new interactive HTML walkthrough or PR action was requested. A GitHub comparison listing and per-file patch field are not the renderer's independently captured complete verbatim Git diff; do not fabricate that input or claim renderer validation. No need to install dependencies, run tests solely for a walkthrough, duplicate 158 already linked evidence files, or ask the user to review imaginary inline comments. No generated HTML, PR comment, review submission, new branch, core/action or ref update. Retain the exact scope and existing actual evidence; other independently assigned code-review skills address specific reproducible defects.
