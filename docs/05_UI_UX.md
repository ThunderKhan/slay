# Terminal interaction

Show scan state, current path, size, project activity, warnings, selected count and available actions. Keep the focused candidate stable as results arrive. Distinguish scanning, empty, filtered-empty, failed, simulated and deleted states without relying on color.

- Navigate with arrows, j/k, Home/End and page keys. Right opens details, Left returns, o opens the parent. Mirror the upstream quick reference and quit bindings.
- Slash enters search. Enter browses matches. Escape while typing clears the search. Check filtering while results arrive.
- Space or Delete acts on one row in normal mode. In multi-select, t toggles the mode, Space toggles a row, v anchors or ends a range, a toggles all and Enter requests batch deletion. Leaving with t clears selection.
- Verify exact confirmation and cancel paths against the reference. Never reuse a cursor index after a list change. Restore input mode, colors and cursor on exit, resize failure and interruption.

Test narrow terminals, wrapped paths, wide glyphs, control characters, rapid key repeats and redirected output. Capture all additional upstream bindings in T000.
