# site-architecture — existing single-page preview

- Source: [pinned full skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/17-seo/site-architecture/SKILL.md) and [navigation patterns](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/17-seo/site-architecture/references/navigation-patterns.md). Checked tree for product-marketing context; none of the skill's optional context filenames are present. Existing user requirements/design documentation establish a single Prized-derived install-first landing page, not a new site structure or repository.
- Reviewed [exact `f39ab98d`](https://github.com/ThunderKhan/slay/tree/f39ab98d0b06d77522fdd6167a33b567e0e2877c/website). Only the audit index changes from the freshly verified accessibility candidate `d46fde6`. Reviewed source page composition and extracted actual rendered anchor graph from its exact local Next 16.5.3 static export, without following external links.
- Disposition: **applicable, no change**. Preserve the flat route, established labels, meaningful next actions, existing URL anchors and preview indexing boundary.

## Current hierarchy (not a proposed sitemap)

```text
/   SLAY install-first preview
├── #main-content   keyboard skip target
├── #install        source-preview command
├── #outputs        terminal / JSON / NDJSON examples (in-page content)
├── #workflow       local workflow
├── #platforms      supported platform information
├── #preview        native terminal / review example
├── #benchmarks     measured comparison
└── Closing         second source-preview entry
```

The only independently authored page is `src/app/page.tsx`. CSS, layout, the favicon and generated 404 handling are not additional product pages. A visitor can reach the primary install action, preview, workflow and benchmarks by one direct header or footer anchor; on mobile the three header links are one disclosure then one link, while install remains exposed. Documentation lives in the actual GitHub repository, rather than duplicate site content. The terminal capture is a locally served SVG with a meaningful full-size link, not a new landing page.

| Existing layout/navigation | Observed destinations |
| --- | --- |
| Header home and rightmost Install preview | `/` and `#install` |
| Four Main links | Preview `#preview`, Workflow `#workflow`, Benchmarks `#benchmarks`, Docs (repository README on integration branch) |
| Ten Resources links in footer | Quickstart, Native terminal, Workflow, Benchmarks, pinned Install guide, CLI guide, GitHub, Progress, Platform support, License |
| Legal | Real MIT license |
| Contextual | Exact pinned launcher/guide, reference contract, current measured benchmark report and full-size terminal capture |

## Concrete acceptance

Parsed the initial exported HTML (not simulated link labels). It contains 39 anchor elements, of which 13 link to same-site targets: ten fragment anchors, two home links and one actual local terminal-capture URL. Every fragment resolves to exactly one ID; both home links and terminal capture resolve to existing export files. No duplicate IDs. All thirteen have descriptive visible text or an accessible home label. Remaining 26 are repository/evidence links, not invented site routes. Mobile menu is a disclosure over the same primary navigation, not an extra route.

The previous committed browser acceptance at all three viewport widths verified meaningful local links, both named home links, header navigation and mobile keyboard behavior; earlier focused navigation acceptance verified actual anchor focus/scroll and Back/Forward. The rendered accessibility review verified skip-to-main, menu and target focus behavior. No hidden SEO-only navigation, orphan product page, external route migration, multi-level hierarchy or actual breadcrumb trail exists to fix.

Do not add generic pricing, blog, use-case, company, sitemap/breadcrumb schema, fake pages, automatic public indexing or extra service based on the skill's example templates. Preserve the current `noindex, nofollow` preview safeguard and approved structure. If a future release adds authored pages, evaluate navigation depth, stable routes and redirects at that time. No repository/core changes; no external link navigations or live indexing claim.
