# Web design guidelines

Read full Dua Studio pinned [SKILL.md](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/05-ui-ux/web-design-guidelines/SKILL.md) (blob `6e67f6e080d104973fe89a7903464c74d980edca`) and complete locally bundled [command.md](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/05-ui-ux/web-design-guidelines/references/command.md) (blob `3eb3a212b7b89493922ea418489d4c6f67ae8bd5`, declared upstream 434b7f91364665f2f733b310ec54809bf8f37937). No upstream refresh, scripts, package install or external rule fetch. Exact shared baseline `7841d106685e83251920c9206d227d7e0cfd6c83`; runtime/config/test/public hashes matched existing production scratch before the patch. Reviewed src/app and src/components in the context of the existing design.md and prior design/motion/UI checks. No subjective rewrite or attempt to claim comprehensive independent compliance.

## Findings and applied correction

### src/components/install.tsx

- `src/components/install.tsx:116` — visible literal CLI command chip is translatable. Wrap value only with native `translate="no"` span; action/status label remains translatable.
- `src/components/install.tsx:170` — compact/expanded installer `pre` containing the exact one-paste shell command has default translate=true. Set `translate="no"` on that code region.
- `src/components/install.tsx:262` — standalone command name in the install prerequisite text; protect inline `slay` code only.
- `src/components/install.tsx:267` — post-install example: protect only literal prompt/command/version lines, keep the explanatory comment and prose translatable.

### src/components/ports.tsx

- `src/components/ports.tsx:20` — inline literal `--no-stats`; protect code only.
- `src/components/ports.tsx:22,43` — actual JSON and NDJSON sample payloads lack locale protection; `translate="no"` on both `pre` elements.
- `src/components/ports.tsx:127,153` — upper and lower exact command displays; protect command-only wrapper. The concurrent output token-wrapping owner includes lower code's attribute in the coordinated patch; avoid applying that one hunk twice.

### src/components/bands.tsx

- `src/components/bands.tsx:98,123,128,173,189,442,521` — literal command/version lines, scoped/profile/age/exclusion commands, CLI profile output and security dry-run command should not be browser-translatable. Mark literal spans/pre only; keep captions, safety guidance and comment prose translatable. No command strings, actual output, values, CSS or visible copy changed.

The genuine concern is that a browser's translation feature might alter technically meaningful displayed/copied command flags/JSON values. Native HTML metadata signals that those bytes should not be translated, including manual inspection; the programmatic clipboard strings were already immutable. This does not claim every external translation extension obeys HTML. The separate in-flight shorter installer work owns replacing literal content and will preserve these attributes; no release/installer behavior changed here.

## Other rule coverage and boundaries

| Rule families | Evidence / disposition |
|---|---|
| Accessibility, focus, interaction | Existing native actions and links, accessible image descriptions, real selected tab relationships and keyboard handlers, skip link, explicit focus-visible, status/live feedback; current shared prior checks for anchored and focused destinations, forced colors and responsive targets. Full-size capture navigation and simulated-copy recovery deliberately native. No new issue within the reviewed scoped literal components. Physical assistive technology and full audit not claimed. |
| Forms / hydration / async state | No login, form, textbox, payment, account, data-entry or destructive web control. OS tab state uses server snapshot and client synchronization; copy feedback reports success/failure without execution. No new forms or fake states. |
| Animation | Existing transform-only benchmark and interaction feedback, visibility-paused and reduced-motion decorative Wings, one-shot revealing opacity/translate. Exact prior motion acceptance passed. Original decorative visible shimmer intentionally retains mask-position and 28s visible loop per user-approved source design; it has no independent always-visible page pause control, only reduced-motion/visibility gating. Record limitation; do not claim all animations compositor-only or full motion-standard conformance. |
| Typography, copy, content | Existing intentional sentence-case Prized hierarchy (generic title-case guidance does not override it), faithful literal code punctuation/ellipses, real measured benchmark tabular digits, practical wrapping and responsive layout. Translation metadata added only where code bytes matter, not generic storytelling. English-only site, no locale switch or dates/currency. No fabricated release details. |
| Images, performance, layout | Native Image dimensions/alt and below-fold actual lazy image behavior observed; header logo priority in source. Local font preload and swap already applied. No large rendered table/list needing virtualization, no new layout reads in render, no CDN or animated media to replace. Responsive current source geometry unchanged. |
| Navigation/state/URL | Native links, existing heading targets, preview and evidence URLs, actual selected OS persisted locally and no unwanted account/remote state. Output and benchmark are local demonstrations; evidence links share the underlying records. No new search-param route scheme for ephemeral sample selections, no unapproved dependency. |
| Touch, theming, safe area | Existing tested compact touch targets/selection, no zoom disabling, overlays requiring body locks or drag-only interactions. Mixed documented local light/dark bands and same warm token palette; no theme toggle/native forms where global dark selection applies. Preserve browser pinch/pan behavior; no speculative overscroll suppression or generic theme rewrite. |

## Verification

- Built production static export and TypeScript in isolated scratch. Three scoped component files only, compose exact nonoverlapping hunks with ongoing installer/ports ownership.
- Local real Chromium before/after 24 cases: 320/390/768/1440 × 100%/200% root text × three OS/output combinations (Linux/Terminal, Windows/JSON, macOS/JSON stream). **Entire main.textContent identical**, all compared section/pre/code/CLI-chip rectangles exact (maximum delta 0), document width unchanged; protected DOM elements/descendants `HTMLElement.translate=false` while heading, explanatory instructions/comments remained true. Checked JSON and NDJSON parse. No browser translation service invoked.
- Real Copy at 390: exact POSIX 917 bytes SHA-256 `bee9d6795ca804e7a0d03995a6646ab27f5b43a09f5939d4fdef728e68f4c01a`; Windows 1439 bytes `8f931e877ba73b299b6c8fcb9b6bc5e3845ccce8983a2230e4cb273bce687680`; expanded inspector retains same bytes and inherited translate=false; four real CLI chip copies (slay -p/help/dry-run/json dry-run) exactly unchanged. None executed.
- Actual image dimensions and alt: header wordmark 122×32 via source priority, native preview 348×171 rendered at 390 with lazy load and explicit 1368×674 source, footer wordmark lazy. Existing full-image route remains static local asset.
- Actual current automatic translator, external translations, physical touch device, screen-reader speech and other browsers not tested. No whole-site compliance certification. No deployment, new dependency, branch ref, native CLI or release action.

**Disposition:** one correctness theme (literal preservation) across three components; minimal effective metadata and inline-span changes, exact visual/clipboard verification. Remaining design decisions and visible decorative animation limitation are recorded, not silently counted as passes.
