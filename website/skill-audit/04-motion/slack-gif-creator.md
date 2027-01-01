# Slack GIF Creator — scope and shipped media review

**Skill:** [slack-gif-creator, pinned complete source](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/slack-gif-creator/SKILL.md), blob `51f8b4c4ca64c775928b3395c1551044fcc616bf`; [upstream metadata](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/slack-gif-creator/_upstream.json), blob `4b09bdebf4cd4adb2302fe9113c0de1f1d7cee99`. The pinned copy is a **partial static reference**, manually invoked, upstream Apache-2.0; omitted executable helpers/dependencies are explicitly not present. Read its complete guidelines for Slack emoji/message dimensions, palette/FPS/duration, frame-building, easing and optimization. Do not apply Slack-specific delivery constraints to a website or execute sample commands.

## Scope and actual asset evidence

The user requested an audit of the existing SLAY landing page, not creation of a Slack emoji/GIF or any communication to Slack. The skill is not an instruction to make a decorative animation and does not override the approved katana, original page structure or real terminal evidence. Its frame-generation and optimization utilities have no user-authorized task here. No dependency installation, external upload, new raster asset, communication, or generated GIF.

Reviewed byte-matched actual source assets and immutable production export at `0455379fb1350817963a4bb5c2e242ba2ff885d2`:

| Asset | Actual format/size | Animation |
| --- | --- | --- |
| `public/assets/mark.svg` and equivalent `src/app/icon.svg` | 100 × 100 SVG, 1,905 bytes, both blob `b16ba7afe18f922da002c9c85f3f0feae84b7864` | Static paths/shapes; no animation tags/script |
| `public/assets/wordmark.svg` | 380 × 100 SVG, 2,352 bytes, blob `d36480cf02f27ac7e47f2a71c26afe006a533d17` | Static paths/shapes |
| `public/assets/terminal.svg` | 1368 × 674 SVG, 78,672 bytes, blob `c743780a500cadf95769fb80bca93793d09d162d` | Single embedded PNG (58,579 bytes, decoded via Pillow, 1368 × 674, one frame, not animated); no SVG animation or script |

All four Git blob hashes matched exact local files; three product SVG assets in production `out/assets`. The public tree contains no GIF/APNG/WebP/video files. The native terminal capture is explicitly labeled in `components/demo/index.tsx`, and is also used for the Terminal output example; it is a **real still from native dry-run output**, not a simulated scanner/playback. The UI's actual animation is CSS/React (previous motion ledgers independently measured reveal, copy feedback, link and benchmark state and reduced-motion). No animated raster, video player, GIF playback, autoplay media, or supplied media conversion target exists.

Slack emoji sizing, limited frame rate/palette, short looping duration and thick illustrative strokes would be inappropriate for this web terminal's precise monospace text, proportions, colors and evidence. A looping GIF could blur actual result details, reduce accessibility controls, imply changing metrics or duplicate static information. The existing responsive, single-frame terminal capture avoids those problems. Existing actual authored UI effects belong to the web motion audits, not to Slack raster guidelines.

**Disposition:** skill reviewed, **not applicable to this requested website deliverable**. No source/runtime change, helper downloads, unrelated GIF or Slack send. If the user later explicitly requests a Slack announcement GIF, first confirm its intended audience/content and use a real authorized reference and existing trusted media tools; no authorization inferred from this audit. Not a Slack platform validation or claim of Slack-current limits.
