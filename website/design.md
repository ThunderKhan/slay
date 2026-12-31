# SLAY website design system

## Intent and provenance
SLAY is a local, native developer cleanup workbench. The website must feel like a serious terminal product: compact, tactile, precise, and visibly grounded in a real build. The approved terminal UI is frozen. Website changes must not modify the Blood CLI, terminal capture, or safety boundaries. Landing-page structure is adapted from the user's Prized frontend study at revision 16b1208a: centered headline, platform tabs with command copy, pixel transition into a dark product band, alternating editorial bands, responsive navigation, and closing CTA. Existing clone routes, authentication, pricing, cloud dashboard, region maps, third-party trademarks, testimonials, and connected services are excluded.

## Palette
| Token | Value | Use |
|---|---|---|
| Charcoal / graphite | `#171419` | Native terminal, dark band, install control |
| Deep ink | `#211B1E` | Raised terminal surfaces, text |
| Mineral border | `#493139` | Terminal and dark separators |
| Ivory | `#F5E9DE` | Blade, wordmark, dark-surface text |
| Paper | `#F8F5EF` | Light editorial canvas |
| Crimson | `#F04A55` | Blade marks, active dark accent, measured SLAY bar |
| Deep crimson | `#A51D35` | Primary CTA, link, focus accent on light paper |
| Pressed crimson | `#85182B` | Hover/pressed CTA |
| Muted ink | `#685F60` | Secondary text on paper |
| Pale divider | `#E3DAD4` | Light section rule |
| Verified green | `#31583B` | Verified status only; never use crimson as success |

Crimson is a controlled accent, not a background for every component. Use semantic green only when reporting actual passing evidence. Keep readable contrast; white on deep crimson, ivory on charcoal. No gradients, fake glow, or generic glass cards.

## Typography and layout
Use system sans for the large product title and editorial text, and the system terminal monospace stack for paths, commands, labels, and measurements. The imported responsive type scale is retained: hero clamp(2.5rem–4.375rem), section headline clamp(2.125rem–3.5rem), subheadings 1.375–1.75rem, body 15–19px. Use concise sentence-case product copy. Planned release claims must be visibly distinguished from verified capabilities. Keep centered hero and bounded 1160px content rail, generous band padding, consistent responsive gutters of 20/32/48/80px. Preserve the clone's restrained shell layout and grid discipline, not its corporate claims.

## Assets
Use SLAY's current approved `slay-mark.svg` favicon and `slay-wordmark.svg`. The actual 120×40 terminal capture is used unchanged, with accessible alt text and a visible caption identifying disposable fixture and dry-run. Do not draw a fake terminal or change its artwork. All assets are local and sourced from SLAY. No Prized or YC marks, private service data, or third-party brand strip.

## Interaction and accessibility
OS tabs support keyboard arrows, Home/End, explicit aria-selected and linked panel IDs. Copy shows a truthful success or manual-copy fallback; never claim success on clipboard error. Retain responsive header menu with Escape dismissal, visible keyboard focus, headings and semantic landmarks, no automatic activation or animated fake demo. Honor prefers-reduced-motion. At 320px and larger, commands wrap, cards stack, and controls remain available without page overflow. Do not add account, payment, telemetry, or unnecessary backend.

## Release gate
Preview is explicitly noindex. Display tested pinned source instructions rather than a fake single-line install command or unreleased package. Once approved release archives are available, provide audited, checksum-verified platform-specific install commands, install instructions and links to the exact release. Linux guarded removal only; Windows/macOS scan-only until separately proven. Benchmarks must disclose revision, workload, sample count and cache conditions, show uncertainty and raw data links after the scientific study is complete, distinguish earlier results from latest experiments.
