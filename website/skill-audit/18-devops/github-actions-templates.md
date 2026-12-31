# github-actions-templates — website build boundary

- Source: [pinned complete skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/18-devops/github-actions-templates/SKILL.md), including test/build, pinned action versions, dependency caching, least permissions, reusable workflows and release approval patterns. Template commands were not executed.
- Baseline: [exact `0b7edc98`](https://github.com/ThunderKhan/slay/tree/0b7edc986db8454af5e38bab3bcddc5bec1fdf28). Existing standalone `website/` in the native Blood repository. Read-only review, not a mandate to create GitHub Actions infrastructure.
- Result: **applicable principles, no change**. Existing native workflow and already repeatable website check serve different scopes; preserve the user's separate native release acceptance.

## Actual workflow and website contracts

The exact root [.github/workflows/ci.yml](https://github.com/ThunderKhan/slay/blob/0b7edc986db8454af5e38bab3bcddc5bec1fdf28/.github/workflows/ci.yml) (blob `69397de8`) is the sole workflow in this branch. It triggers on pull requests and pushes to main, has `contents: read`, Ubuntu 24.04/15-minute timeout, checksum-verified Blood 0.0.26, native checks/tests plus adapter install/test with lifecycle scripts disabled. It does **not** run website scripts or the website browser smoke. No modification, trigger, or new native acceptance claim.

The website [package scripts](../../package.json) independently specify Node **24+**, locked Next 16.5.3, `npm run check` = lint + typecheck + static optimized build. It has no generic `npm test` entry. Its [README](../../README.md) defines the static export serving and separate Playwright/Chromium smoke, including loopback-only and trusted local context constraints. Clean lock-based install without lifecycle scripts, exact build, and actual browser acceptance have already been performed on reviewed revisions. The exact SEO change retains all runtime/QA inputs except metadata and produced identical body/visuals.

The separate [CI status review](gh-fix-ci.md) found zero GitHub Actions runs for this branch/commit, no open PR, and an external Vercel rate-limit status; extra CI does not undo deployment provider quota. Do not describe local verification as hosted CI or Vercel acceptance.

## Future boundary, not an implementation request

There is genuine room for a website-scoped automated check if the user requests it: restrict paths to `website/`, use reviewed immutable action revisions and a supported Node 24 runner, use the website lockfile for any dependency cache, run clean audited installation plus the existing `npm run check`, and optionally a controlled local browser fixture (not executing installer commands, not a hosted deploy). Use `contents: read`, no write credentials or default secrets, and no unreviewed artifact upload. Keep native tests separate and obtain approval before altering shared root CI or release gates. The example GitHub Actions templates' Node 18/20 matrix, generic test/coverage command, Docker, cloud credentials, deployment, scanners, notifications and self-hosted runners are not automatically applicable.

No workflow, dependency, core, deployment or source changes; no new service, action execution, billing workaround, PR, ref updates or universal CI-pass claim.
