<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Task references

- **Visual components and interaction:** read [theme](design.md#1-visual-theme-and-atmosphere), [palette](design.md#2-color-palette-and-roles) and [component guidance](design.md#4-component-styling-and-geometry) for the affected areas. Typography and responsive checks below still apply.
- **Install commands, output examples, platform or benchmark claims:** read [product and release boundaries](design.md#6-product-and-release-boundaries) and the [website README](README.md); follow their pinned evidence links for the claim or literal being changed.
- **Source fidelity:** consult [source import audit](SOURCE_IMPORT.md) when comparing the imported Prized implementation; its import hashes are historical, not current. **Verification:** use the [website README](README.md) for build and local browser QA, and the [audit index](skill-audit/README.md) for exact verified checkpoints and scoped evidence. Record checks and limitations for the changed behavior.

## Typography and spacing

Read [design.md](design.md#3-typography-rules) and its [responsive rhythm](design.md#5-layout-principles-and-responsive-rhythm) before editing the landing page. Preserve the imported Prized composition and SLAY identity.

- Use the local `font-site` (Zalando Sans) for marketing text and `font-site-mono` (Ubuntu Sans Mono) for literal commands. Reserve `font-app` for the existing example UI. Do not introduce a remote font or replace these deliberate roles.
- Reuse the `text-site-hero`, `text-site-close`, `text-site-h2`, `text-site-h2-sm`, `text-site-h3`, `text-site-h4` and `text-site-lede` tokens in [globals.css](src/app/globals.css); preserve their fluid sizes, 500-weight editorial headings and tracked hierarchy. Supporting prose remains regular (400); use the existing 600-weight compact headings for UI labels. Do not invent an extra heading size or compress meaningful text to fit a fixed box.
- Keep the established bounded ledes and section measures. Aim for approximately 45–90 characters on an average desktop prose line; narrower mobile lines and literal technical instructions are valid exceptions. Preserve line-height when fonts enlarge, exact copied commands and all release prerequisites.
- Use `--s-content`, `--s-side`, `--s-rail` and `--s-band-y` for shared content, gutters, rails and section rhythm; retain the existing section multipliers and compact component spacing. Introduce a new value only for an identified role or reproduced defect, with rationale in the audit.
- Check changed typography or spacing in the actual rendered page at 320, 390, 768 and 1440px, including 200% text and WCAG text-spacing overrides (1.5× line height, 2× paragraph margin, 0.12em letter spacing, 0.16em word spacing). Verify no lost, overlapped or clipped meaningful text; measure applicable contrast on both light and dark surfaces (4.5:1 normal text, 3:1 large text). Record what was tested and any exceptions.
