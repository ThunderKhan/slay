# interrupt-ui — pending installer feedback and disclosure

- Full skill: [Dua Studio pinned c2fc3c756c7ecfb97a51db1412050cfadb475b69](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/interrupt-ui/SKILL.md), blob `c4268cf08f9088d4cdf364f35e386ae46b536548`.
- Shared checkpoint `565c4aff36f3437ec68b451bd878db6ee70b056c`. Installer blob `4402f0ae08b131529e9a3a0ce4b64a58abe6cade` and CSS `aecde0fb98c375def04f1eacfc21af05fe5aa3de` are byte-identical to the locally built exact production preview `0455379fb1350817963a4bb5c2e242ba2ff885d2`.
- Scope is the two real installer panels, distinct from previously verified stale OS-copy responses, keyboard selection, menu closure or benchmark interpolation.

## Interruptions tested

Actual local Chromium on the production static export at 390px and 1440px, normal and prefers-reduced-motion, both hero and closing panels (8 panel-context combinations). A deliberately deferred clipboard promise simulates pending/denied permission without executing an installation, remote fetch or writing the OS clipboard. Each real component button was dispatched through browser DOM click events to precisely interrupt the state inside a single browser-side recording; actual pointer and keyboard controls and real clipboard bytes had already been independently verified on this same runtime. Native/physical-finger gestures are not applicable to these controls.

| Where | Interrupted by | What happened | Fix |
| --- | --- | --- | --- |
| Both installer disclosures | Five successive open/close clicks while clipboard promise pending | Actual aria states true/false/true/false/true; the same code node, same 917-character POSIX payload, panel instance and pending operation survived. No premature feedback or movement. Last input won with no queued state. | None |
| Original success scale pulse, normal motion, both widths/panels | Pause at 10% playback; interrupt with disclosure at 90ms (30%) and 210ms (70%) | Exact browser-computed scale before/after: 0.975835 → 0.975835 and 0.993124 → 0.993124, opacity stayed 1. Same animation object survived both disclosure reversals, no restart or jump. Success label remained correct. | None |
| Success, reduced motion | Collapse while copied | No active animation, correct static Copied status remained on the same command. | None |
| Failure and retry in both panels | Deferred denial after expanding; collapse, then retry | Persistent visible manual-selection guidance and failure cue stayed tied to the same command across collapse. Retry cleared obsolete error immediately, later correct success appeared. No success pulse on failure. | None |

All 8 cases passed, including 40 successive disclosure changes, 8 precisely sampled normal-motion interruptions, payload/node identity and every deferred-denial/collapse/retry. No page exceptions. Test does not claim a physical-device touch pass or all-frame video trace. The two tested fields expose an instantaneous reflow instead of a fragile height transition; the original success pulse is a deliberate one-shot sequence, not a state-machine gate. Prior ledgers cover actual platform-switch races and real clipboard/normal pointer input; no duplicate new test or generic new animation.

**Decision:** no actionable interruption fault in installer scope. No source file or command bytes changed, no dependency or release change, no ref update. Header/mobile-menu and benchmark motion have separate owners; do not add redundant changes through this skill.
