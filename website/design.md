# SLAY website design system

## Source and intent

The sole homepage is an import of the user's actual ThunderKhan/prized-clone landing implementation at 16b1208a4bfeea3652be8dced0ea29298fb3b90e. Preserve its components, sequence, measured grid, motion and typography rather than redesigning from a screenshot. See the [file-level migration audit](SOURCE_IMPORT.md).

SLAY is a native, local developer cleanup tool. Product copy, branding and examples must correspond to verified CLI behavior. The approved katana terminal capture is real, not a simulated application. No hosted service, sign-in, cloud dashboard, pricing or release availability should be implied.

## Palette

| Existing token | SLAY value | Use |
| --- | --- | --- |
| site-graphite, site-ink | #171419 | Dark bands, terminal, primary text |
| site-graphite-2 | #211B1E | Raised surfaces |
| site-rule-dark, site-line-dark | #493139 | Dark separators |
| site-cream | #F5E9DE | Blade / ivory accent |
| white | #FFFFFF | Original light editorial canvas |
| site-crimson | #F04A55 | Blade marks and crimson accents |
| site-cobalt | #A51D35 | Existing primary action token, recolored crimson |
| site-cobalt-press | #85182B | Hover/pressed action |
| site-ink-2 | #685F60 | Secondary text |
| site-rule | #E3DAD4 | Light separators |
| site-ok | #2F8F5B | Explicit verified/read-only status |

Keep the original classes, recolored at the token layer. Ivory and charcoal are the approved terminal's foundation; deep crimson is a controlled action accent. Keep neutral example UI chrome, clearly labelled as illustration. Never present a fictional dashboard as the product.

## Imported layout and typography

- Exact local Zalando Sans, Ubuntu Sans Mono, Inter and JetBrains Mono font files and their license notices are imported. Retain the source's 16px root, 70px desktop / 40px phone hero, 34–56px band headings, heading tracking, 15px body and responsive installer mono scale.
- Original page order remains: announcement, sticky header, center hero, OS installer, ecosystem row, pixel ridge, output-mode band, five-card setup grid, dark terminal band with four miniatures, two-column workflow band, interactive benchmark band, safety band, closing installer, footer.
- Retain 1160px maximum content width, 20/32/48/80px gutters, band spacing clamp, 1px grid rules, square rail marks and installer radii. Intentional exceptions cover multiline source-build instructions and real capture aspect ratio.
- Keep shimmer, setup IntersectionObserver reveals, copy feedback, animated benchmark proportions and menu transitions. Reduced motion disables them.
- Platform tabs remain synchronized with keyboard navigation and selection persisted only as a local OS preference. No analytics or external services.

## Product and release boundaries

Source-build commands pin a verified integration revision and toolchain; they are not a released binary installer. The terminal screenshot is a native capture. Machine output examples use the version-1 shape and null unmeasured values. Discovery is supported on three native platforms; guarded cleanup is verified on Linux only. Benchmark selection reports paired Linux warm full-stat startup/completion of 64 generated projects, with separately linked exact-current and earlier evidence, not a universal performance promise.
