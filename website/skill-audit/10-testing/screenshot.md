# screenshot — inspect genuine browser captures, not unrelated desktop state

**Review:** complete, evidence-only. Read full pinned Dua Studio `10-testing/screenshot/SKILL.md` (blob `1d967bfb1d7d38874147b5810f2a19677bc3161b`) at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. No linked reference document is required; the bundled OS capture scripts apply only to system screenshot workflows, not a browser that already has a direct capture tool. Exact shared website checkpoint `f8983588bd01f0d61245ed851ac0116bb0439bce` / tree `53a0181a046bff22bcb077619426d066ec53a5b7`. Runtime files unchanged from verified category-08 production export.

The skill prioritizes the appropriate application-specific capture tool, uses an isolated temporary directory for internal inspection, and asks the reviewer to actually inspect captured images. This task does not require a screenshot of the user's desktop, another app, or the whole system. Use the existing local Playwright browser screenshot path. No permission request, OS-wide capture, unreviewed script, external page, or fake design mockup.

## Actual local captures checked

The strengthened coverage smoke's successful normal-export run captured the following unmodified PNG files in a separate disposable directory at the tested viewports. It had real selections/controls and asserted no page/network errors, local assets and no overflow before capture. The files are not source assets or public deliverables. Fresh verification opened each PNG, checked its integrity and actual dimensions, and confirmed each contained nonuniform RGB content (not blank frames). The four direct visual inspections used the existing image viewer on the raw desktop/mobile/narrow viewport and desktop full-page images, not transformed or fabricated layouts. Current capture shows the actual corrected modification-age wording and both reviewed installer layouts; the native terminal evidence and crimson katana are preserved.

| Capture | Dimensions | SHA-256 prefix |
| --- | --- | --- |
| Desktop viewport | 1440 × 900 | `2027e9ccda86404c` |
| Desktop full page | 1440 × 8551 | `44b151dfc669ac1e` |
| Mobile viewport | 390 × 844 | `cb757776f740364c` |
| Mobile full page | 390 × 11406 | `f46f188eac17493b` |
| Narrow viewport | 320 × 700 | `d54676b478c363ac` |
| Narrow full page | 320 × 12232 | `05494ebb9483e46e` |

At viewport size the existing compact installer may intentionally show only a scrollable prefix; View full command and exact copy behavior were tested separately, not inferred from a PNG. Full-page desktop inspection shows every original section, real native dry-run capture, corrected age statement, separate benchmark values, explicit platform scope, closing installer and footer. It does not show personal system data, clipboard content from another app or a fabricated terminal. The rendered selection is the tested macOS state, not necessarily the user's default. A screenshot cannot prove keyboard interaction, copied bytes, cross-device rendering or native removal safety; those have separate behavior/evidence tests. No aesthetic change warranted by the inspected captures.

Existing screenshot filenames in the optional QA harness formerly repeated under one output directory. The separate python-testing-patterns correction owns creating a unique per-run child directory, preventing accidental evidence overwrites. This skill does not duplicate that test patch or change image names/assets. Keep captures associated with the exact tested source/tree and current browser state; do not claim old screenshots prove a changed runtime without new evidence.

**Disposition:** six genuine prior-current browser files validated, four inspected directly, no screenshot needed from private desktop, no runtime/test/ref changes. Screenshot review does not inflate the tested scope or imply all full-page mobile content was examined pixel by pixel. Combined category-10 acceptance will generate new isolated captures if the coordinated harness changes.
