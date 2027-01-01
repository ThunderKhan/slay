# using-git-worktrees — existing isolated verification workspaces

- Source: [pinned complete skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/18-devops/using-git-worktrees/SKILL.md). Its central rule is to detect existing isolation before creating a worktree, prefer platform-managed tools, retain a clean baseline, and not defeat workspace controls.
- Scope: [exact audit checkpoint `0b7edc98`](https://github.com/ThunderKhan/slay/tree/0b7edc986db8454af5e38bab3bcddc5bec1fdf28/website), one shared integration branch `edith/slay-design-audit` as requested. No change to the user's project checkout, main, native tickets or deployment.
- Result: **isolation principle already satisfied; no new worktree or source change**.

## Evidence

Verified the actual four retained independent build roots for security `47c5f09`, performance `b48606c`, accessibility `d46fde6` and SEO `ed82584`. All have separate directory identities, mode 0700 and independent retained static output. Read-only `git rev-parse --git-dir --git-common-dir --show-superproject-working-tree` reports not a Git repository (exit 128) at each root; no `.git` metadata there. These are deliberately isolated materializations of exact connector-fetched Git blobs, **not** native or detached linked Git worktrees, submodules, or a checkout of the user's files.

- Baseline/candidate inputs include lock and build/test configuration; the final three candidates were verified against **all 33** applicable exact Git input blob identities before accepting their independently built exports. The security candidate used 31 exact runtime/QA inputs and a separately verified static hosting-header configuration.
- The exact isolated dependency pair remains Next.js/ESLint config 16.5.3 with a clean ignore-scripts install and reviewed lock. Prior snapshots are retained (not overwritten), and each subsequent scratch candidate used a separate copy of those dependencies and exact changed source blobs.
- Build/export and local browser verification happened in these generated roots; scratch directories remain outside the tracked project tree. The latest isolated SEO build has the exact expected metadata but 2,092 initial body tokens and public assets/fonts are unchanged from the already verified accessibility runtime. The audit index is the sole change at `0b7edc98`.
- Workers provide exact blob identities/individual ledgers to the coordinated branch owner, rather than concurrently switching a common checkout or independently updating shared Git references. Local tests neither change the user's workspace nor imply GitHub/Vercel CI success.

The skill's manual worktree creation step is for a normal Git checkout when isolation is missing; it is unnecessary here. Preserve existing separate output roots, branch coordination, approved sandbox permissions and exact revision evidence. Do not run the fallback worktree command in a non-repository, add ignore rules speculatively, switch the user's branch, discard worktrees or caches, remove files, bypass workspace restrictions, or substitute generic npm install/test commands for the established website check.

If later asked to make changes directly in an attached project checkout, first detect its actual worktree/submodule state, honor the user's worktree preference and platform-managed isolation; then reproduce the baseline with exact lock-based setup. No such additional checkout creation or cleanup is part of this review.
