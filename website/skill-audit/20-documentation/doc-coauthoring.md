# doc-coauthoring

- Catalog pin: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/20-documentation/doc-coauthoring/SKILL.md` (a5a69839ef4a161131d80b6daef10037a9686f4a); full skill read, no bundled reference dependency.
- Exact website baseline `0aa37824ec25ce34c350a7306b12981804ef7787`.
- Disposition: apply context, refinement and reader-question checks to existing user-approved docs. Two bounded design guidance corrections; no new document workflow, external reader/LLM, user re-interview, runtime or core change.

## Context and existing structure

User already supplied the actual Prized source import, SLAY crimson/katana identity, terminal scope, one-paste preview requirement, preservation of the approved composition, and exhaustive individual skill-review procedure. Audience here is both a reader who wants to run or understand the website and a contributor maintaining the imported design, not a hypothetical approvals committee. Existing artifacts at exact baseline:

- `website/README.md` (7fbc9c14607dd2308f0e7105985ca3173f10b5ea): build and optional local QA, source/launcher trust and noindex boundary.
- `website/SOURCE_IMPORT.md` (2deaa50fa7f7c3578a76875dd87e76231255c527): explicit historical import checkpoint, source/destination hash table, provenance, current installer pointer.
- `website/design.md` (a73e1cdb884a6a604ae84a37a741c0e9ad2ed573): visual identity, roles, component rules, measured historical layout and current product boundaries.
- `website/AGENTS.md` (2fbd0c907b66675d9badad48516595a1d1fd7acb): Next generated instructions and durable typography/reflow guidance.
- `website/skill-audit/README.md`: checkpoint/evidence index managed by the combined audit.

No additional private context, political/team questions or outside accounts are needed. Preserve each artifact's distinct purpose and the historical source table; do not create a scaffold or copy the private conversation into documentation. Existing noindex and native release limits stay untouched.

## Reader-question desk check

Questions below answered from the documents and then checked against relevant exact source and accepted evidence. This is a bounded **document desk review**, not a fresh independent Claude/LLM reader experiment; no claim those agents or actual users were tested.

| Reader question | Answer/evidence and gap |
|---|---|
| Is this a generated copy of Prized or actual imported source? | README and SOURCE_IMPORT explicitly identify pinned source, real files and historical adapted/unchanged hashes; original checkpoint not represented as latest. |
| What environment builds the website and how do I QA it? | Node 24+, npm ci/dev/check, local static out/ and optional trusted Python/Playwright. A new reader starting from GitHub repo root could miss the website/ working-directory assumption; root has no npm manifest. Flagged to coordinating README reviewer, not changed in this skill. |
| Is the visible install line a published binary or a source build? | README and design state native-tested pinned source-preview, 163/166 characters, toolchain and current-shell PATH, no published binary. First-stage HTTPS/Git-reference trust and optional explicit checksum are distinct from downstream checksum verification. |
| Can Windows and macOS safely remove files? | Design section 6 explicitly says discovery on all three, guarded removal verified Linux only. Do not expand this claim or conflate the website with native file operations. |
| Does the browser QA run SLAY or guarantee isolation? | README says it uses trusted local export/browser, no native scans/removal; no-sandbox and clipboard permissions; origin guard is not a security sandbox. |
| How should supporting text scale when enlarged? | AGENTS says preserve line-height; design typography table still described fixed 28px hero line height. Exact hero and closing source use max(28px,1.47em), verified in prior typography/accessibility work. Correct wording. |
| Where does the selected platform's command/safety text belong, and has an actual screen reader spoken Copy feedback? | Older design paragraph did not reflect verified scoped OS panels/unique command labels and implied announced confirmation. Exact installer source and category 16 evidence show full controlled panel, contextual names, below-row failure guidance and polite live region, with no native screen-reader speech verification. Correct wording without implying certification. |
| Where can I verify the latest work versus original measurements? | Historical checkpoint and source table explicitly identified; current skill-audit index lists accepted exact candidates and limitations. Do not rewrite older evidence as if measured later. |

## Surgical refinement and validation

Change `website/design.md` base a73e1cdb884a6a604ae84a37a741c0e9ad2ed573 → f06fd103759e7027970f3abe7fd187bc86e87b2d. Two unique prose replacements only:

1. Lede table describes actual hero and closing `max(28px, 1.47em)` line height, retaining floor and addressing enlarged text. Confirmed exact `hero.tsx` ba1dcd39b16e0c7c06f2e704683492175a9f4fc8 and `install.tsx` bc5a78097a866af9784290a05a604ef16616a089 use those values.
2. Installer guidance now says controlled panel contains disclosure, command/Copy, status, platform prerequisites and links, closing example where present; top/closing scrollable regions uniquely named in compact and expanded states; delayed failure guidance below command preserves retry position. Success is visible confirmation and polite live-region update, not proof of actual reader speech. Source and accepted category 15 delayed clipboard/16 AX evidence support it; no new functionality claimed.

All eight existing headings, all three existing Markdown links, historical measurements, palette, source provenance and 32 runtime/build/config/QA/assets/header input hashes unchanged. No new links, media, alternative design, native commands, external contacts or user burden. No redundant build for documentation-only change. Exact shared review and final documentation check remain coordinated; no claim a new coauthored document or fresh independent reader experiment was completed.
