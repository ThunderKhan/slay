# Source import audit

Source: ThunderKhan/prized-clone, feat/prized-reference-fidelity, commit 16b1208a4bfeea3652be8dced0ea29298fb3b90e. Original downloaded files were checked against the source tree’s actual Git blob IDs. No reconstructed substitute for the landing page was used.

**Historical checkpoint:** This audit records the original import at `c82927c01642f0461a3d6be70cfff81f1a94590c` (2026-12-31 UTC). The table and intentional differences below describe that import, not the current destination blob IDs. Later skill audits refine the same imported landing page. See the [current website README](README.md) and [design system](design.md) for current behavior.

**Current installer:** The original multiline source-build steps have since been replaced by one reviewed, pinned source-preview paste per shell (163 characters for Bash/zsh; 166 for PowerShell). These build from pinned source; no published binary release is implied. See the [current pinned install, removal and checksum guide](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md).

## Files retained and adapted

Matching hashes are byte-for-byte copies. Adapted files are not claimed as unchanged.

| Path | Source Git blob | Destination |
| --- | --- | --- |
| .gitignore | 3634b9c41a5d59b483e0fbf8b50336ae63ff297d | Adapted (38a68af129d7) |
| AGENTS.md | af3b7c84114bafeee578bf1adff2ef74af2cc6a2 | Unchanged |
| TEMPLATE-LICENSE | 285e414fc5acbcd7861355a53567d5c25ada8053 | Unchanged |
| eslint.config.mjs | 05e726d1b4201bc8c7716d2b058279676582e8c0 | Unchanged |
| next.config.ts | 7a752bb1d9f0ef6df937908761fd2d9f4164715f | Adapted (0e58c8a0bb7d) |
| package-lock.json | 7943ff494e95e983e792d3e4b66ce27fc187dab1 | Adapted (dac186a82617) |
| package.json | e195d0d4e72087bb87f1cddd5ed45732317846e7 | Adapted (3a49850cc886) |
| postcss.config.mjs | 61e36849cf7cfa9f1f71b4a3964a4953e3e243d3 | Unchanged |
| public/fonts/inter.txt | 21f6aff961064c2e429f570995e446bcdd555422 | Unchanged |
| public/fonts/inter.woff2 | f2d0d21a34a7b28eecf8f37232259b030ae6e50e | Unchanged |
| public/fonts/jetbrains.woff2 | 2ca6ac605954ee884442db8ea1d61093000bcc29 | Unchanged |
| public/fonts/jetbrainsmono.txt | 821a3dac22aff15a1f1c9689a1d79c45bb58ca39 | Unchanged |
| public/fonts/ubuntu.txt | ae78a8f94eae372cb1ca4e14b67244342fce604e | Unchanged |
| public/fonts/ubuntu.woff2 | 332ecf2dd155cbc93148a4459f7531a80d7b9ddf | Unchanged |
| public/fonts/zalando.woff2 | e8273443637356acf2c6d1d9ef1781fdff86a122 | Unchanged |
| public/fonts/zalandosans.txt | b1b9a9a2f0c8458ff9cfec4a5743bc62728c97c9 | Unchanged |
| src/app/globals.css | 26cbf9e7d210d0bcdb774cf72d141955a6e602d0 | Adapted (8f4d3cd5a2a3) |
| src/app/icon.svg | 1546b478859d242d5640039a5e6bbc770b8eb727 | Adapted (b16ba7afe18f) |
| src/app/layout.tsx | 2bc5bb3bae9bcd956b28c0afd751563a40e6e3a3 | Adapted (75b7191c95ca) |
| src/app/page.tsx | 8398b382a57bf5f5626200ef91383560176e3482 | Adapted (aee07af1abba) |
| src/components/bands.tsx | 728fe9f5c96dd0ca66632aded118ca78365140b4 | Adapted (fb005a1ac2a1) |
| src/components/chrome.tsx | 66fc558ff4aaa59f04f56cac2d884c92b40a066d | Adapted (0f815db0b1b1) |
| src/components/demo/index.tsx | 713de5647b33651eb34554a4bc46d94e797d7b58 | Adapted (3c9da92878d1) |
| src/components/hero.tsx | 76a282ce0da6e1a42821028f2f3ba546ef554766 | Adapted (ccf368eeac15) |
| src/components/install.tsx | 61dae378cd367afd95465da15fb199fbd26e5de9 | Adapted (56e5d3d0ead2) |
| src/components/land.ts | bc9810bd27907e25301166b002a7f23534941013 | Omitted (unrelated map) |
| src/components/marks.tsx | 7ebc1c1ce33bcb3badc7768795950633fd095d78 | Adapted (590e265516fd) |
| src/components/ports.tsx | d3285f26b7ca8058dfcaee7ae29e36c39fe5a2b1 | Adapted (538b0bc088b6) |
| src/components/widgets.tsx | 5824b9b7fa1112f27bf4e239ba865ae55f96cbd5 | Adapted (c92f40c9abf3) |
| tsconfig.json | cf9c65d3e0676a0169374d827f7abb97497789ef | Unchanged |

## Intentional differences

- **Page composition:** exact imported section sequence, Band props and responsive measurements. Only headings, explanatory copy and link anchors change.
- **Header/footer/hero:** original sticky bar, navigation, hero, skyline and footer code; provider logos and cloud marketing assertions replaced by SLAY marks, generic icons, repository links and truthful preview status. Footer uses existing SLAY artwork.
- **Installer:** original platform detection, synchronized selectors, keyboard handlers, copy feedback, hero and closing structure retained. Command becomes pinned multiline source-build steps (no released binary URL). Adapt OS-specific local preference, prerequisite note and wrapping.
- **Bands and widgets:** actual source grids, Band wrapper, setup reveal and section order preserved. Cloud-sync, agent, snapshot and price examples replaced by CLI examples, profiles, platform scope, benchmark selector and local safety. Unrelated world map omitted. Current and earlier Linux benchmark medians get separate scope and evidence links.
- **Ports and dashboard:** original three-option selector and tab frame becomes terminal / JSON / NDJSON example output; provider auth, fictional database and sales content omitted. Original dashboard outer frame retained around the actual native capture; cloud-console sidebar, box-management, workspace, account and service routes omitted.
- **Style:** original font files and notices, type scale, rail geometry, transition timings, decorative mask and responsive rules retained. Crimson token substitutions, plus necessary wrapping for longer factual CLI copy.
- **Dependencies/config:** original Next/Tailwind/React/Lucide stack, source lockfile pruned of packages used solely by omitted routes/test suites, original ESLint/PostCSS/TS configs. Static export matches current Vercel. Approved SLAY mark, capture, and Vercel noindex headers unchanged.
- **Route scope:** homepage only, plus built-in icon and not-found. Unrelated catch-all, docs, registry, sign-in, support, publications, cloud dashboard data, API examples and external services omitted.

## Asset provenance

Font assets were identified in the study’s public marketing resources. Exact binaries and local redistribution notices remain: OFL for Zalando Sans, Inter, JetBrains Mono; Ubuntu license for Ubuntu Sans Mono. Original template notice retained. Lucide icons under their upstream license. SLAY wordmark, katana favicon and actual terminal capture originate in SLAY. No provider marks or remote runtime image dependencies ship.
