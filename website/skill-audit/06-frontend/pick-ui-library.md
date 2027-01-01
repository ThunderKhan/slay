# pick-ui-library

- Skill: full pinned `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/06-frontend/pick-ui-library/SKILL.md`. This manually selected reference is guidance, not authorization to add packages or consult external services.
- Audited exact production build: `ThunderKhan/slay@4ebd3fae85665f2a8cc257a1aeb8074b265c26bd`.
- **Reviewed; no change.** No new UI library is necessary for this existing, tested, source-preserving product landing page.

## Task-to-library review

| Requirement | Actual implementation / decision |
| --- | --- |
| Basic controls, mobile navigation, OS/output modes | Existing semantic buttons and anchors with the specific disclosure/tab semantics. This is a non-modal navigation disclosure, not a dialog, command menu or select that requires a new primitive. No div-based faux buttons. |
| Copy confirmation/failure | Inline persistent local status and explicit selectable recovery, intentionally not transient global toasts. No Sonner needed. |
| Motion | Existing CSS for small reveal/hover and benchmark transitions, respecting reduced motion. Skill explicitly favors CSS over Motion for simple fades/hover. |
| Benchmarks | Four fixed, linked paired studies with native buttons and atomic textual accessible updates plus a decorative chart. No streaming/large chart requirements; Recharts/Liveline would add unused surface. |
| Syntax/output | Verifiable exact command literals and small fixed illustrative outputs, including truthful JSON/NDJSON. A full syntax highlighter is not required and may obscure copy accuracy. |
| State | React local state for disclosure and examples, one narrowly subscribed installer preference shared by the two panels through `useSyncExternalStore`. No broad state/propping network; Zustand unnecessary. |
| Styling | Tailwind 4 and canonical site tokens, Lucide semantic icon set, small conditional classes, stable component shapes. No demonstrated deep variant/conditional problem requiring clsx/cva. |
| Other curated tools | No OTP, virtualization, large editable grid, drag-and-drop, theme switching, 3D globe, generated OG image, or drawer requirement. Do not install unrelated packages. |

Package manifest already contains React/React DOM 19.3.1, Next 16.4.6, Lucide React and Tailwind CSS 4 tooling. Keep the Prized-derived structure and approved SLAY identity intact.

## Browser evidence

Local Chromium tested the exact static website at 320 and 1440 px, with non-local requests blocked. Both contained 37 actual links, 26 actual buttons and three tablists; no simulated div-based `button`/`tab` roles or modal/menu widgets. Both synchronized OS tablists passed Home, End and both arrow keys in **actual rendered detection order** (Linux, macOS, Windows here), with selected focused tab and exactly one roving tabindex. Output modes passed Home/End, arrows, and Tab to the named focusable panel. Mobile native disclosure had five actual navigation links and closed by Escape. Zero page errors at both widths. Existing 05 integrated tests already verify manual clipboard failure recovery and forced-color/reduced-motion keyboard behavior, and the preceding modern JavaScript audit verified 24 listener-cleanup cycles. No missing interaction or package-level requirement observed. Package manifest and source are unchanged.
