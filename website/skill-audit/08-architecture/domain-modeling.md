# domain-modeling

- Catalog: `ThunderKhan/dua-studio` at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/08-architecture/domain-modeling/`.
- Read full `SKILL.md` (a4438c6879c517d1a08e2b5fbca049b632688dfe), `GLOSSARY-FORMAT.md` (9c0b4c7a2e8507c23cbb5e0baa66d81699321cc6) and `ADR-FORMAT.md` (d7e61f30a9fd8ca70d9ee68f019c2a9ebf2d13f7).
- Website baseline: `0be15b6009eb8dafd327f26225bf970e297593fa`; native source semantics verified read-only against the exact source-preview runtime `720ff8f9668ac4c7c8050a9ef7b3e59a90721311` and the launcher guide `e11d7ff4e1547a4ffd420acd47073a9a4308ab8a`.
- Disposition: **actionable semantic distinction; six copy-only corrections in hero and workflow/sample components.** No underlying age measure, scan logic, fixture data, command, benchmark, release gate, design system or component structure changed.

## Challenge the overloaded term

The user's product concerns discoverable folders, last project change, review, and deliberately authorized cleanup. The site used “last activity”, “projects inactive over 90 days” and “last active” for the actual project's modification-time-derived age. These are not equivalent: a 100-day-old project used in a current read-only build or opened today may have no tracked file modifications, while a fresh file modification might arise without intentional usage. Likewise, a recently modified ignored dependency/cache subtree is not a measured project-file change. Calling the result “inactive” encourages readers to substitute it for usage and potentially treat a candidate as discardable.

Cross-reference: the exact native `metrics.blood` (a3c3cc4648eaec5df1e3bf532a7a3f569a2a9431) computes newest eligible regular-file modified timestamp in `measure_tree_paths` (lines 49–91), skipping symlinks and age traversal into node_modules, .git, coverage and dist. `measure` (122–134) computes age from the candidate's parent project rather than target-cache mtime, and can leave it unavailable. `older` (94–99) excludes unknown or reserved timestamps for a nonzero threshold, comparing strictly older than the requested days. The contract (50bdeb89b154dbe8860959867a2d790c46d3c634) and website JSON example use nullable `projectModificationTime`. None of this proves a process, user, dependency or project is unused.

Approved corrections:

| File | Before | After |
|---|---|---|
| hero.tsx | Review the folders and their last activity, then decide what to keep. | Review sizes and project modification age, then decide what to keep. |
| bands.tsx | Filter by last project activity. | Filter by project modification age. |
| bands.tsx | Review projects inactive over 90 days. | Find projects with no recorded changes in over 90 days. |
| bands.tsx | Unknown ages are not zero. | Age skips node_modules, .git, coverage and dist. Unknown ages are not zero. |
| bands.tsx | Sample from the captured dry run: folder size and days since last active. | Sample from the captured dry run: measured folder size and project modification age in days. |
| bands.tsx | Last active (table heading) | Last modified |

Existing “Age is context, not permission” remains. The site already distinguishes discovery from approval and promises only guarded Linux removal, not Windows/macOS removal. No unverified ability is inferred from a match or measurement.

## Resolved website-context language

These are the catalog's concise glossary-format definitions captured here only as the scope-specific domain audit record; the existing website design.md remains the standing product/claim boundary. Do not invent a native-core glossary or ADR in a website-only patch.

**Project modification age**: Time since the latest measured eligible project-file modification; it is not a measure of access, execution, engagement or actual use.  
_Avoid_: Last active, inactive project, last used.

**Candidate**: A folder identified by discovery rules as something to review. A match is not permission to remove.  
_Avoid_: Junk, safe to delete.

**Measured folder size**: Recorded allocation estimate for the candidate, rather than a promise of bytes reclaimed after cleanup.  
_Avoid_: Guaranteed savings.

**Discovery**: Local read-only identification of matching folders and any requested measurements.  
_Avoid_: Automatic cleanup.

**Dry run**: A preview for inspection that does not remove files.  
_Avoid_: Deletion success.

**Guarded removal**: An explicitly approved cleanup operation with the verified platform's safety checks; current native removal is Linux-only.  
_Avoid_: Cross-platform deletion, automatic safe cleanup.

**Source preview**: A reviewed source-build path for the development candidate, not a published binary package.  
_Avoid_: Stable release, available official binary download.

**Benchmark run**: One observed paired workload/build/host condition, not a pooled universal performance claim.  
_Avoid_: General guaranteed speed.

## Stress-test other domain boundaries against code

- A matched, sensitive or unknown-age candidate cannot imply clearance. Website `Security` copy already says discovery is nonmutating and Linux alone has guarded removal; `Regions` and the individual installer descriptions consistently list macOS/Windows as read-only/discovery-only. Pinned native README (11f65d530dc6bd93810bd9c9e300b32f7e850e7d) and installer guide (4bf256ca6a554d06ddef07b059624b36efd6ba72) confirm those distinctions and no published package.
- An installed source preview can yield the native executable without becoming a release. The site explicitly links the pinned launcher and guide, states prerequisites and scoped PATH, and labels development preview. Website interaction only copies commands; example output and terminal capture are local/fixture evidence, not an actual filesystem scanner.
- “Current” benchmark refers to the pinned preview revision 720ff8f and separate earlier runs. `widgets.tsx` keeps host/revision/paired medians inseparable and identifies warm Linux full-stat startup/completion on 64 disposable projects. The linked exact report `33c31b01deb503d9884087199810944cb2e53577` (`T014_STUDY_CURRENT.md`, 6e2b7fe504cd8ae97bee19b15bbac7d2a5e55b96) reports 2.56/213.54 ms for this stratum, expressly not production deletion, device-cold or release acceptance. No aggregate speed, false release or cloud service model added.

There is no hard-to-reverse new architectural decision here; this is an inexpensive wording correction grounded in an existing native contract. No ADR is warranted.

## Verification

The isolated candidate contained the exact 32 tracked website runtime/config/test/asset paths at baseline, with only the two approved source files modified. The baseline browser export had the same exact application sources as the prior verified build; the changed optional smoke harness was synchronized before candidate builds. Final actual `npm run check` passed lint, typecheck and Next 16.4.6 static production export.

Paired local Chromium measurements at 320, 390, 768, 1024, 1100 and 1440px, each at 100% and 200% root text, passed all **12 baseline and 12 final cases**. The final copy's 379 meaningful non-whitespace glyphs per viewport (vs baseline 321) stayed within intended hero/card/table and viewport boundaries; no page overflow or overlap. Related heading/chart/body/caveat gaps remain at least 14px, and hero-to-install gap stays 39px. The initial longer hero candidate wrapped to three desktop lines, so actual Chromium comparisons selected the final concise wording: all twelve final hero lede heights exactly match baseline, including 56px at 1440 normal. Legitimate age-card text wrapping increases height rather than clipping (320 normal 327.78→386.78px; 200% 512.39→618.19px); 1440 normal 310.28→353.16px, 200% 447.08→498.20px. All five sample rows were byte-identical in rendered text, 12/24 filled age-bars remained unchanged, and the accessible table exposes the corrected caption and heading. Browser requests were allowlisted to the local static origin.

No installation, scan, actual cleanup, third-party requests, native code or public deployment performed. Original Prized composition, approved SLAY branding, actual terminal and performance evidence are preserved.
