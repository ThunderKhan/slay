# seo-audit

- Catalog pin: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/17-seo/seo-audit/SKILL.md` (8e969c81b41f5ebc820de2ecd51a7c8ab85847c0), version 2.2.10; full skill plus `references/title-tags.md` (5d5eac8002179ac5288f3b4bbd2aa35b3a409a42) and `references/ai-writing-detection.md` (cb67ece4135f4153575bbbdfbf722364babff61d) read. The writing reference is a stylistic checklist, not an authorship detector. International, local-business and existing rankings workflows do not apply to this single English private preview.
- Exact SLAY website baseline: `f39ab98d0b06d77522fdd6167a33b567e0e2877c`. All 32 runtime/config/test/assets/header input blob hashes matched the accepted immutable d46fde6 static export. No dedicated product-marketing context file in the tree; established product scope in project README, website README and actual UI.
- Disposition: technical SEO reviewed, current release gate is intentional, no technical route/indexing/source or configuration change. Companion SEO skill handles separately approved metadata copy improvement on the shared branch.

## Executive finding

SLAY's current site is a single native developer-tool preview, not an indexable production release. It presents actual install-preview commands, explicitly describes platform and deletion limits, provides disposable terminal examples and links measured evidence. The intentionally double-layered index exclusion is appropriate. No actual crawlability fault for the intended preview scope. Public traffic, competitors, target-query demand, backlinks, search positions, Search Console coverage, live hosting/TLS/redirects, field CWV and search snippet behavior are unmeasured. Do not infer results or change indexing merely to score an SEO checklist.

## Technical and on-page audit

Local actual production HTML and Chromium 158 at 390×844 and 1440×900 JavaScript enabled and 390×844 JavaScript disabled. Disposable loopback HTTP, off-origin request guard, service workers blocked, no external pages or native installer actions, no Google Search Console access or public crawl. All three returned home status 200 and passed the following:

| Area | Observed exact baseline | Decision |
|---|---|---|
| Indexability | One `<meta name="robots" content="noindex, nofollow">`; source `website/vercel.json` (6ca6c562f754277d523e0ba24bb66e81a7e55716) has matching X-Robots-Tag across routes. README explicitly says noindex until release approval. | Preserve both. Static local Python server does not implement Vercel headers; prior category 13 emulation is not live assurance. |
| Site structure | One real content route `/`, static index.html, framework 404.html/_not-found.html and favicon, plus static assets. No query/facet/session path tree. | No orphan application pages, pagination SEO or crawl-budget problem in this scope. Production 404 and redirects not measured. |
| Robots / sitemap | Neither robots.txt nor sitemap.xml in the actual export; current site intentionally not indexable. No approved canonical public production hostname. | Do not add a blocking robots file that would prevent crawlers from seeing the existing opt-out; no sitemap of excluded preview URLs. Revisit at explicitly approved release. |
| Canonical / localization | No canonical, hreflang or alternate link. One English page with `lang=en`; no locale routing. | No invented hostname, cross-locale canonical or alternate links. |
| Title and description | Baseline title "SLAY — Find what takes up space"; description "A native developer cleanup tool written in Blood. Scan, review and preview cleanup locally." Exactly one of each, real content aligned. No Open Graph tags. | Existing preview title could be more category-explicit; companion approved metadata improvement is separate. No speculative CTR/snippet/social-image claim. |
| Semantic content | Exactly 25 headings with one H1 "Find what takes up space. Keep what matters." and logical forward hierarchy at all three contexts; visible page anchors and content available without JS. Viewport meta present and no horizontal overflow on both normal sizes. | Preserve actual user-approved product composition. |
| Links | 13 same-origin anchor elements in DOM: six fragment targets (#main-content, #install, #preview, #workflow, #benchmarks, #platforms), root home, actual existing /assets/terminal.svg full-size capture. All local named links resolved. 26 external links (9 unique) all HTTPS GitHub. No off-origin requests or page errors in tested contexts. | Link shapes and local targets verified; external destinations were not visited, not a backlink/authority or live status audit. |
| Images | Five actual img elements, all have nonempty alt, including two recently improved substantive descriptions tied to the actual terminal fixture; local wordmark and lazy terminal SVG. Existing local full-size terminal asset present. | No replacement artwork or meaningless keyword-heavy alt. |
| Structured data | Rendered DOM check `document.querySelectorAll('script[type="application/ld+json"]').length === 0` with JS on/off in all three contexts. | Not merely inferred from a text fetch. Absence is not a release-preview blocker; no unsupported SoftwareApplication offers, reviews, or product availability claims. Separate schema skill may review future needs. |
| HTTPS/security | All external destination strings HTTPS; local assets and navigation stay on same loopback origin; configured security/robots headers previously audited. | Local HTTP is test-only, actual HTTPS cert/redirect/HSTS, deployment header enforcement not verified. No live host claim. |
| Performance | Category 15 measured deterministic prefetch reduction and other resource/mobile diagnostic evidence, not production p75; category 16 verified accessibility and reflow. | No retroactive ranking/CWV grade from local timings; field data unavailable. |

## Content and action plan

Current proof is real repository source, pinned install and review instructions, disposable examples and separately attributed measured comparisons, including platform caveats. No fake authority, endorsements, press, awards, released packages, universally safe removal, search rankings or user metrics. Specific product wording and proof links are more useful than keyword stuffing. No generic blog, location, locale, comparison or programmatic landing pages warranted for the current scope.

Priorities:
1. Now: preserve current index/preview boundary. Companion metadata-only candidate may improve clarity but must retain robots opt-out and evidence-based copy. No technical edits needed.
2. At explicit release authorization after actual native/release gates and domain decision: coordinate removal of both noindex mechanisms only for genuinely approved production content, use real canonical HTTPS host/URL, decide a small sitemap if appropriate, keep excluded previews out of it, verify actual redirect/status/header behavior and no accidental robots block.
3. Only with an authorized live production scope: inspect actual URL/origin coverage, field metrics and search demand/CTR/links, then prioritize based on evidence. This local audit does not predict ranking, traffic or snippets.

No external crawler, API, Search Console, analytics, integration, production deployment, indexing request, account access or native/core changes were performed. Existing accepted build reused; no redundant rebuild for this documentation-only audit.
