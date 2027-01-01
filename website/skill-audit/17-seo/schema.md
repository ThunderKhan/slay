# schema

- Read the complete [pinned Dua Studio schema skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/17-seo/schema/SKILL.md), blob `a152e5e59496740caf18ba0f0c74f4ef0e383c39`, and [schema examples](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/17-seo/schema/references/schema-examples.md), blob `014b5292ce46184a5cde223d3a528b3e48397b8f`. Checked conventional root and website product-marketing-context paths; no separate document found. Used actual [website README](../../README.md), product copy and release constraints instead.
- Examined exact SLAY `f39ab98d0b06d77522fdd6167a33b567e0e2877c`: comparison with independently verified `d46fde63f63b6eae3ba601dbcc1284fb5e367d69` changes only skill-audit tracking. The static export is therefore the same verified runtime.
- Disposition: **Reviewed; defer structured-data publication, no code change.**

## Current state and applicability

This is one developer-tool landing page for a development/source-build preview, with native terminal evidence and separate historical measurements, not a production product listing, web application account service, commercial catalog, organization profile, article, FAQ, tutorial or multi-route breadcrumb hierarchy. [Layout](../../src/app/layout.tsx) supplies the accurate title and description and deliberately sets robots index/follow false; [static hosting headers](../../vercel.json) likewise configure `X-Robots-Tag: noindex, nofollow`. The README explicitly retains this until release approval. The site has no official published binary or confirmed stable public canonical host in the reviewed configuration.

Inspected source and parsed the actual local immutable production HTML (home and both static not-found documents, no rebuild): no `application/ld+json`, Schema.org microdata or RDFa, no canonical link. Home title is “SLAY — Find what takes up space”; description describes a native local scan/review/preview tool; home robots is `noindex, nofollow`. Not-found documents also retain noindex. The website is deliberately not being offered to search indexing.

| Schema candidate | Decision |
| --- | --- |
| WebSite / WebPage | Semantically reasonable after stable public URL and indexability are explicitly approved. No separate machine consumer or search appearance requested now. Do not assign a protected preview URL as canonical identity. |
| SoftwareApplication | A future genuine software landing page could describe the verified application name, local capabilities, exact operating-system/build scope and actual release details. A source-only preview is not evidence of published binary availability or uniform removal support. No inferred offer or price, version/release availability, rating, download or review markup. |
| Product / Offer / AggregateRating / Review | No sales offering, commerce availability, independently collected ratings/reviews or prices exist in source; benchmark numbers are measured timing evidence, not ratings or popularity. |
| Organization | Do not invent corporate identity, contact details, publisher or social accounts from an open-source repository. |
| HowTo / FAQPage / SearchAction / BreadcrumbList / Article / Event / LocalBusiness | No matching primary content/navigation/consumer requires these. Schema vocabulary and eligibility for a particular search feature are distinct; no rich-result claim made. |

When approved for public launch, first establish the canonical site URL and release/indexing status; verify the exact visible fields and platform claims; choose minimal matching vocabulary; separately check then-current feature support with official documentation; validate JSON-LD safely (escape raw HTML boundary if server-rendered), compare with visible content and only validate/publish publicly with authorization. Do not infer unsupported rich appearance from schema validity or add fake review/product metadata now.

No external validator, Search Console, publication, tool execution, network crawl, dependency install, core change or release action was performed. This is local HTML/source inspection and an intentional non-applicability decision for current search-indexed schema, not a claim about live hosted robots enforcement or future search eligibility.
