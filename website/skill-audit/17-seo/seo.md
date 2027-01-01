# seo

- Catalog: full `.agents/skills/17-seo/seo/SKILL.md` at Dua Studio `c2fc3c756c7ecfb97a51db1412050cfadb475b69` (blob `015c2f589896bcb0b08b5b77e058ca3bedcfe9b7`). The conditional structured-data reference was not necessary: no schema request or existing schema issue. Core Web Vitals work is already recorded separately.
- Reviewed SLAY `f39ab98d0b06d77522fdd6167a33b567e0e2877c`; connector comparison to the verified `d46fde63f63b6eae3ba601dbcc1284fb5e367d69` shows only the audit index changed. Inspected actual immutable Next static output, source metadata, page copy and existing performance/accessibility evidence. No public indexation or deployment change.

## Evidence and decision

The page title was `SLAY — Find what takes up space`, with description `A native developer cleanup tool written in Blood. Scan, review and preview cleanup locally.` This is accurate as a slogan, but the title is generic when read outside the visual context and neither field identifies the actual source-build preview release status. The rendered page, install instructions and README explicitly call it a development/source preview (no published binary). Improve the detached metadata for readers of browser tabs, links and potential metadata consumers without changing the approved hero:

- Title: `SLAY — Native developer cleanup preview` (39 characters).
- Description: `A source-build preview of SLAY, a native cleanup tool written in Blood. Scan build and dependency folders locally and review candidates before removal.` (151 characters).

The lengths are descriptive observations, not ranking targets. The wording does not imply a general-availability release, OS-independent deletion, universal speed or a remote service. Visual copy/branding remains unchanged.

The actual initial HTML has one descriptive H1, ordered nested H2/H3/H4 section headings, `lang=en`, a scalable viewport, 39 links with no dangling same-page fragments or unlabelled image-only links, and five real images with meaningful alternative text and explicit dimensions (both terminal captures lazy-load and explain the sample dry run). All external link schemes in the inspected HTML were HTTPS; destinations were not re-crawled. Existing content includes real terminal output, an explicit safety/preview distinction, traceable benchmark evidence, and a local workflow rather than invented ratings, claims or prices. The previous eleven accessibility scenarios and repeated synthetic performance study remain distinct evidence; local CWV observations are not field p75.

Metadata `robots: noindex, nofollow` and configured `X-Robots-Tag: noindex, nofollow` are intentional while release approval is pending. No stable approved public canonical domain or indexable routes exist here; therefore no sitemap, canonical URL, crawler rule, structured data, or `llms.txt` is added. The sibling SEO audit covers hosting/header/route technical gates. No external crawler/index submission, Search Console account, WebMCP, product ratings or ranking/citation promises. Lighthouse/Agentic Browsing tools were not available in the provided capability set or the existing local dependency installation; used direct static and rendered inspection rather than install new tools or fabricate a score.

## Verification

Only `website/src/app/layout.tsx` base `75b7191c95cae53aa585f8a05630d94593e4d3b4` → candidate `f2c303ae2e8cde3e4ac20fcf5344c4428a7f63a1` changes the title/description fields. The noindex declaration, head preloads, HTML language and entire visual layout are preserved.
The isolated `npm run check` passed ESLint, TypeScript and Next 16.5.3 optimized static export. Parsed actual baseline/candidate HTML: exactly the expected new title/description and unchanged `noindex, nofollow`, English declaration, no canonical/schema. The complete body DOM after excluding build-specific scripts/links was byte-identical (canonical SHA-256 `bf1097dc8fa5da094b21c897ba35810573e75b08ac91195e5be3c4c072cce7e6` for both); all ten CSS/font/image assets had identical paths and hashes. Actual paired Chromium renders at 390 and 1440px, reduced motion, yielded identical full visible body text and pixel-identical viewport screenshots, accurate title and noindex, zero blocked requests or page errors. No publication, indexing or ranking outcomes are claimed.
