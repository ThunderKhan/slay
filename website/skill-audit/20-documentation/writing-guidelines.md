# writing-guidelines

- Read complete [pinned Dua Studio skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/20-documentation/writing-guidelines/SKILL.md), blob `63facf310252a990d154bed12b3dcdd295ba771a`. As requested by the skill, retrieved the current [upstream Vercel writing guidelines](https://github.com/vercel-labs/writing-guidelines/blob/main/command.md) read-only; exact fetched blob `8452139a442bef9c25abdd19ed9d4b0ef93aab02`. Treated guidance as reference, not authorization for external comments, scripts or service changes.
- Reviewed exact SLAY checkpoint `3ee59b8f5db9b3b341bfa518fea7e414808e1ccd`, specifically the [website developer README](../../README.md), its existing source/design/QA context and actual package scripts. Design guidance has a separate coordinated documentation review.
- Disposition: **Applicable; bounded README clarity correction.** Audience is someone building or checking the website inside SLAY's native repository, not a buyer, API consumer or Vercel documentation author.

## Findings (before revision)

`website/README.md:3` — Remove third-person “user's actual” framing; preserve actual Prized source provenance and concise page purpose.

`website/README.md:8` — One dense paragraph mixes several tasks: site setup, production build check, hosting mapping, release state and installer trust. Add descriptive task headings; split developer instructions from source-preview deployment and checksum information.

`website/README.md:8` — Clarify that `npm ci` and website scripts run in `website/`, not the native project root. Make prerequisites and working directory explicit. Preserve Node >=24 and all original command behavior.

`website/README.md:10–17` — Indented command examples lack a language marker. Use short shell-fenced snippets with purpose, a separate terminal for QA, and explicit static export context rather than implying a Next server.

`website/README.md:19–27` — Keep existing optional QA controls and caveats together with the smoke-test instructions, with direct actionable language. Spell out QA at first use, maintain consistent spaced viewport units, format literal paths/environment variables as code. Do not weaken the existing trusted local context, no-sandbox, clipboard, origin-guard and assertions restrictions.

## Verification and exceptions

Updated [README](../../README.md) blob `7fbc9c14607dd2308f0e7105985ca3173f10b5ea` → `9990bbdc17236bfb76715681579e7769de7c405f`. Checked actual package scripts (dev/build/lint/typecheck/check), Node engine, static export configuration, browser-smoke path, source audit/design/tracker links and exact pinned install guide. All five original Markdown link targets remain byte-identical, including prior native compact-paste test evidence. No installer command or code was changed or executed; existing command lengths 163/166, first-stage trust/optional explicit checksum, user-scope install and current-shell PATH collision condition, noindex and no published binary remain explicit. The intended Vercel mapping is documentation, not a new hosted success or release claim. Earlier verified builds/tests remain separate from this prose evidence; no build needed for this documentation-only delta.

Adapt applicable clarity rules to GitHub Markdown: do not impose Vercel-specific MDX frontmatter, `<Steps/>` components, sidebar taxonomy, model/tool examples, unrelated product links or Vercel PR/team workflow. The README has distinct development and reference sections for the same developer task; historical import and design reference remain linked, not duplicated. No new technical claim, public release, deployment, API, dependency, workflow, native core, ref or script change.
