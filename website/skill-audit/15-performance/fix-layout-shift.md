# fix-layout-shift

- Source: [Dua Studio skill, pinned catalog](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/15-performance/fix-layout-shift/SKILL.md), blob `e4d9d2706d8531237d103d1d6fd37f4e1623d488`. Read the complete skill and catalog entry. No external skill scripts/services were run.
- Reviewed SLAY: `5f0d48d5ea06199a339aeb8b97ad93abc1aa0737` (tree `95f580ae3307b60da30a8c39780f0f5f0c81ea15`), static website runtime unchanged from independently verified Next 16.5.3 export at `47c5f09060d32fbb8c3da0ff114a066a4bdf7f82`.
- Disposition: **Applicable; localized fix and durable regression.**

## Finding

The exact installer command row originally followed the accessible failure guidance. A real clipboard rejection arriving after 1 second (outside the recent-input window) inserted that guidance above the command and its Copy/retry button, moving the target just as the user sought to retry. This occurred in both real installer panels, not merely a synthetic component. A normal successful copy, platform selection or disclosure change intentionally initiated by the user is not equivalent to this unexpected movement.

Move the existing status paragraph below the command row. Keep its role, exact guidance, manual selection/retry, same-shell installer bytes, state and visible styles unchanged. No arbitrary reserved blank height or new animation. The normal approved layout remains identical. Add a deterministic local browser-smoke regression: delay the synthetic clipboard rejection, wait for its real rendered status and compare the actual retry button rectangle before/after (1 px tolerance) and assert guidance appears below the row. The test does not execute copied content.

## Evidence

Paired actual static Chromium exports served on disposable loopback HTTP using the existing six-header local emulation, service workers blocked, local-only origin, fresh cache-disabled contexts. Local Slow 4G throttling (562.5 ms latency, 180000 B/s down, 84375 B/s up; mobile CPU 4x) for initial load, then unthrottled real interactive flow; observer initialized before document scripts and scored unexpected layout-shift entries in session windows (1 s gap / 5 s max). Desktop 1440x900 Windows UA, mobile 390x844 iPhone-UA Chromium emulation, not real Safari. Exact before/after viewport scroll and Copy bounding boxes compared.

| Actual delayed denial, after Copy | Original target move | Fixed target move | Original unexpected score | Fixed unexpected score |
|---|---:|---:|---:|---:|
| 390 mobile hero | 50.37 px | 0 px | 0.01710 | 0.01293 |
| 390 mobile closing | 44.38 px | 0 px | 0.02288 | 0.01968 |
| 1440 desktop hero | 32.19 px | 0 px | 0.00333 | 0.00248 |
| 1440 desktop closing | 26.19 px | 0 px | 0.01041 | 0.00968 |

All four fixed Copy rectangles retained x/y/width/height and unchanged scroll. Guidance visible below row; real retry copied exact literal, platform/disclosure/output/benchmark interactions continued working. All six settled/pre-denial raster screenshots were pixel-identical old/new. Recorded genuine CDP screencast frames and screenshots of both denial states. No requests outside the local origin, no page errors; static output hashes unchanged by tests.

Fresh cold load unexpected CLS remains 0.02532 mobile and 0.01639 desktop, identical old/new: initial static Linux selection hydrating to detected platform changes tab order and prerequisite wrapping after active fonts have loaded. Preserve the original detected-platform behavior rather than suppress or hide content for a small lab metric. Independent ordinary-flow lab runs under different conditions found zero unexpected shifts; delayed denial is a distinct case. Lower content still flows to accommodate readable guidance, hence failure scores are reduced rather than zero. No field CLS grade, browser-universal result, or live deployment claim.

The isolated candidate passed `npm run check` (lint/typecheck/static Next 16.5.3 build); exact narrow smoke against the previous runtime reproduced +68.5625 px movement at 320, then passed against the isolated candidate, including actual successful retry, manual exact selection and prior narrow keyboard/clipboard/brand checks. This was a focused 320-width durable regression, not a claim that the combined category had already run its full three-width matrix.

Changed blobs:
- [Installer](../../src/components/install.tsx) `028ca7cb795b2667e00350f17ba1b230227a1726` → `6ecb66f6cfd8e717d4b2596e09ab0b0fa60beca1`
- [Local browser smoke](../../tests/browser-smoke.py) `6403b3f780be9c5d9b63345bda5106f916690b30` → `f1d6764585fd7534874d37b725c8394fc58bf151`

No CLI/native installer, approved artwork, dependency, external service, release or main change. This is source/local lab acceptance, not a live deployment.
