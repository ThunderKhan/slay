# monorepo-management

- Full pinned skill: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/08-architecture/monorepo-management/SKILL.md` plus `references/details.md`.
- Exact audited repository: `ThunderKhan/slay@0be15b6009eb8dafd327f26225bf970e297593fa`.
- **Applicable architecture reviewed; no runtime change.** Existing co-located website/native/adapter boundary already matches the product's actual build graph. No speculative package-workspace migration.

## Actual package and release boundaries

- Exact Git tree has distinct `website/package.json` and lockfile, and `adapter/package.json` and lockfile. No repository-root npm package manifest, shared pnpm workspace, Nx or Turbo config. Website is a private React/Next app with Node 24+; adapter is a separately built private Node module with RxJS. Blood native compilation is separate. Avoid coupling unrelated runtimes or forcing one dependency version across different product surfaces.
- Website owns its TS/ESLint/PostCSS/Next config, static asset directory and `.gitignore` (node_modules, .next, out, local environments, logs and test captures excluded). Vercel configuration and README describe the independent website project root and noindex development-preview boundary. The native CI builds Blood and exercises the adapter within `adapter/`; the site has its independent documented build and browser QA. No requirement for a new package publishing/release service or remote build cache.
- Source imports stay inside the website for UI composition and local assets. CLI compatibility is represented by literal reviewed pinned launcher strings, published benchmark report links and terminal evidence, not by importing the native compiler/adapter or running Slay on the site.
- On the exact verified website source, inspected all .ts/.tsx/.mts/.css module imports: external imports `lucide-react`, `next`, `react`, `tailwindcss` all declared by manifest, zero escaping relative imports, no lockfile workspace-link records, package root name matches lockfile. The `@/*` tsconfig mapping resolves within `website/src/*`.

## Verification and decision

Independent prior static build was assembled from only the 139 website blobs at 77f74db, without Blood or adapter source in that scratch package. Lint/typecheck/production export, compact exact command copies and 12 browser test groups passed. The intervening 07 candidate a9ba481 changed only QA/docs/audits, all 57 other website production/config/design files identical. Git compare a9ba481 to exact current 0be15b6 changes only audit index. 07 integrated QA (13/13 groups) also passed on unchanged static export. Thus package isolation is empirically verified, not merely assumed from directory names.

Turborepo/Nx/pnpm graph, shared package extraction, remote caching and Changesets would solve no observed dependency/build problem at this size and would introduce a new release/build configuration for the Blood project. Keep the current package-local lockfiles and pinned external contracts, preserve independent build/QA, and revisit only if genuine shared package dependencies or measurable cross-package build bottlenecks emerge. No package installs, remote cache, publishing, core edits or unnecessary rebuild.
