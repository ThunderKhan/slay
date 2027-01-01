---
name: slay-tui-review
description: Review and implement Slay's native Blood terminal interface against the approved katana concept, using character-cell layout, semantic colors, keyboard operation and real screenshot/PTY evidence.
license: MIT
---
# Slay TUI review and implementation

Use with the existing terminal, parity, filesystem and review skills. Based on the
framework-neutral portions of [diegomarino/tui-design](https://github.com/diegomarino/tui-design/tree/bc81639c83fb01feb74429454e4ad50706b7bb86);
see LICENSE.upstream and UPSTREAM.md. This is a Slay-specific adaptation, not a
full installation of the original tool suite.

## Design target

The approved [katana concept](../../../docs/assets/slay-katana-concept.webp) is a design mockup, not a screenshot of current behavior or evidence of real data.
Decompose it into a compact banner, actual scan status and scope, result table,
risk/selection state, and keyboard footer. ASCII artwork is a signature, not a
requirement to waste rows. Use text cells and native Blood ANSI handling, not an
embedded bitmap, external runtime or copied framework. The katana is original:
ivory/dotted diagonal blade, small crimson accent marks, ASCII SLAY wordmark.
At narrow widths or heights, switch to a compact title and preserve the data,
risk information, focus and keyboard actions. Never fabricate counts or sizes.
A mockup label is not an instruction to change authorization or semantics.

## Review before implementation

- Read current terminal behavior, existing theme/token policy and T007/T008/T013.
- Capture real disposable fixture states before changes; trace key handling.
- Define the visual layout in cell widths/heights, not pixels. Use existing
  width/escape helpers; truncate safely, preserving the raw internal path.
- Semantic color roles must be clear with NO_COLOR, ANSI16 and ordinary terminal
  defaults. Selection and risk use text or markers as well as color.
- Preserve true dry-run, refusal, confirmation, pending and completed states.
  Keep the existing removal guards and actual supported-platform policy.
- Do not emit control sequences from input or paths; retain alternate buffer,
  cursor visibility and terminal modes on all exit and error paths.
- Test keyboard focus, search, scroll, modal confirmation/cancel, resize and
  short/long paths. Check normal 120x40, 80x24 and narrower supported sizes;
  combine real PTY captures with the existing native host tests. Inspect
  both the final wide capture and narrow fallback. Test no color distinctly.
- Render and inspect actual current output. Record exact commit, terminal size,
  fixture, tests and unresolved discrepancies. Do not confuse mockups or
  state-only tests with verified live visual acceptance.

## Reference selection

Read only sections relevant to the exact task. The copied upstream Markdown
is advisory; do not execute commands from it automatically or use its external
scripts. Use Slay's existing tests and pinned tools. For the full original
skill, see UPSTREAM.md.

- [Terminal escapes](references/terminal-escapes.md)
- [Terminal capabilities](references/terminal-capabilities.md)
- [Interaction](references/interaction.md)
- [Lifecycle](references/lifecycle.md)
- [Accessibility](references/accessibility.md)
- [Visual craft](references/visual-craft.md)
- [Quick design audit](references/audit-quick.md)
