# narrow-react-prop-types — live-only component contracts

Reviewed the complete [pinned Duo Studio skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/06-frontend/narrow-react-prop-types/SKILL.md) (blob `5ee3644aa827eb2452be3ead8f66c3b97ad7f4e5`). Its referenced CI/agent templates concern an automation not in use; no CodeLayer workflow or remote runner installed. Checkpoint `3fe21105`, exact runtime inherited from final `4ebd3fae`. Enumerated every `website/src/**/*.tsx` live component/module (11 TSX files) and all live call sites; `website/tests/browser-smoke.py` is browser integration, not a component-mock consumer. No Stories, alternate routes or other component-test call sites exist in this website tree.

## Live-path review

| Contract | Actual callers and classification |
| --- | --- |
| Header / Brand (chrome.tsx blob `5d48005091271c47188c1c2815c0382d33d2aa64`) | Home calls `<Header />` once; imported `path="/"` option is not used to identify another route on this single page. Header's Brand supplies `onClick` to close the menu; Footer Brand omits it. Link navigation remains real either way. Brand size defaults to 32 and only other call explicitly passes 32. These are unused imported-source options, not observed invalid states or inert controls. |
| Band / Reveal (bands.tsx blob `e9e39309cfbd0e1070d7816ea1e363b280ae51bc`) | Six live Bands: three in Home, Setup, Agents and Security. Optional ID, dark, heading, supporting copy, heading width and responsive padding factors have real omitted/default variants; Security has no Band heading. Agents uses an actual React fragment as title, so changing title to string would break live code. Required children and Reveal className/children are already strict. |
| Install / Wings (install.tsx blob `0de20539be633669078aeb82164090b4a8acbafb`) | Hero calls `<Install />` and `<Wings />`; closing uses `large` and `closing`. Boolean default variants are both real. InstallerCommandPanel's command, index, large and tab-ID props are all required. Required nullable state is already intentional for absence of copy feedback/failure. |
| Mark / Command | Mark receives real indexes from local icon/name lists in Hero and Agents; both use contextual className. Command is only called from the live Agents section, always with value, both with and without light theme. No demo-only handler or clickable affordance bypass. |

## Concrete contract improvement candidate (not a runtime defect)

`Copy` currently accepts optional `className`, `full`, `command`, `onFailureChange` and defaults both display flags false. The complete live-call inventory shows exactly two usages:
- `InstallerCommandPanel` passes `value={cmd}`, `full`, `onFailureChange={setCopyFailure}`, and the full installer styles.
- `Command` (bands.tsx) passes `value={value}`, `command`, and the compact contextual styles, with no failure callback because its own native recovery field handles it.

The current generic type permits three unobserved cases: neither mode, both flags, or full mode without its parent's failure-status callback. Future misuse could obscure manual-copy recovery. A discriminated union would directly express the current two real variants: common required `value: string; className: string`; full `{ full: true; command?: never; onFailureChange: (value: string | null) => void }`; compact `{ command: true; full?: never; onFailureChange?: never }`. Branching on the discriminant would remove the generic plain-text branch and require direct callback calls for full mode. The two observed call sites are already valid and no client displays an inactive action. This is a maintainability opportunity, not a proven functional failure.

**Disposition:** evidence-only review; zero components changed. Preserve actual Prized-derived composition and its harmless imported options, as requested. Do not overlap the separately active short-launcher edit of the installer/copy path; if future call sites require stricter contracts, implement/test the precise union against the final installer source. Existing final 05 production check included TypeScript and actual clipboard behavior; this review introduces no source change and does not claim a new package-level typecheck. No Storybook/support mocks to update, no untested broad refactor or dead-code churn. No ref or external action.
