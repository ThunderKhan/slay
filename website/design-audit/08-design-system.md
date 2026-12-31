# 08 — Design system

[Pinned skill](https://github.com/ThunderKhan/dua-studio/tree/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/01-design/design-system) and seven design-token/component/Tailwind references reviewed. Existing component system, typography and responsive gutters retained.

**Applied:** Deep crimson global focus ring only 2.46:1 on graphite and 2.28:1 on raised dark. Use inherited semantic focus variables with existing deep crimson on light and ivory on dark/crimson surfaces. Nested white resets light alias; existing 2px width/offset and unfocused appearance unchanged.

**Verified:** Lint/typecheck/build; actual keyboard-focus 24 checks across 1440/390/320. Minimum 6.34:1 nested grey, 7.43 white, 14.19 raised dark, 15.29 graphite; ivory/crimson calculated 6.22. No errors or overflow.
