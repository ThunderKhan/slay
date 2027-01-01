# better-motion — installer interaction review

- Source: Dua Studio `c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/04-motion/better-motion/SKILL.md` (full, plus transitions, icon-transitions, performance, slow-motion and reporting references).
- Audited SLAY website: `0455379fb1350817963a4bb5c2e242ba2ff885d2`, installer `4402f0ae08b131529e9a3a0ce4b64a58abe6cade`, CSS `aecde0fb98c375def04f1eacfc21af05fe5aa3de`.
- Scope: hero and closing installer OS selection, command expansion, copy success/failure and interruptibility. Separate chrome motion finding was handed to the header worker.

## Findings / decision

**No actionable installer motion findings.** Rapid OS changes switch actual command content and selected state immediately; expanding and collapsing the same inspectable command node is immediate, avoiding long transitions or clipped text. Copy completion retains the deliberate Prized one-shot 300 ms ease-out pulse (35% scale 0.975), a static check icon and Copied label/live announcement. The failure state has a visible actionable message without a success pulse. It is not a toggle/open animation; replacing it with a newly invented cross-fade would duplicate or remove an approved motion convention. No new movement or dependency. Reduced motion explicitly has both `motion-safe:` pulse gating and the stylesheet reset; status remains readable. Keyed OS panels and per-attempt guards prevent outdated async states. No broad transitions, layout animation, or extra layout/workflow changes are warranted.

The announcement arrow's hover translation was not itself gated by reduced motion (only its transition was). This was referred to the chrome worker for its separate change; do not duplicate their patch.

## Verification

Production lint, typecheck and static export passed on the pinned source in an isolated checkout. Actual Chromium hero installer at 390 CSS px with full motion confirmed the real clipboard success and its static Copied cue, the one-shot browser animation at 10% playback rate: computed scale 1 at 0 ms, 0.975 at 105 ms, and none at 300 ms. OS switching cleared copied state, the exact native-tested command SHA changed correctly, expand/collapse preserved exact bytes, denied clipboard feedback had no pulse, and real retry returned to idle. The previous one-command integrated matrix (see `website/skill-audit/one-command-preview.md` and final browser smoke) already checks actual clipboard, synchronized tabs, expand/collapse, races and errors at 320/390/768/1440 and doubled root size, including reduced-motion browser smoke. Subsequent dedicated short-lived-state sampling encountered shared runner timing jitter (the 1.8 s message elapsed between test calls); a bounded rerun was stopped rather than claiming a fresh complete slowed-motion matrix. Fresh desktop and second-panel slowed pulse: **not verified separately**. Their identical shared Copy implementation and earlier full interaction matrix are retained evidence, not a substitute for claiming unobserved frames.

No production file change. Approve the inspected installer states; header gate remains separately owned.
