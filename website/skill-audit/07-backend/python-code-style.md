# python-code-style

- Full pinned skill: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/07-backend/python-code-style/SKILL.md`.
- Website reviewed: exact `8f62ba7c616ee3839404ced773dbb81da255ed01`; sole Python source `website/tests/browser-smoke.py`, original blob `50474617dacf7a7b7f51d3299e5afdec088cc84d`.
- **QA correctness fix, no application runtime changes.** Add a concise module docstring and refuse optimized Python before any browser launch. Leave the existing small smoke test's layout alone rather than introduce formatting churn or new Python tooling.

## Actual defect

The smoke script reports PASS for each viewport after assertions. Python `-O`, `-OO` or `PYTHONOPTIMIZE` strips all assertions, so a broken page can be reported green by an optimized developer or CI environment. This is a verification integrity issue, not an indentation preference.

Independent bytecode comparison of the exact original script: normal compile contains 24 assertion-failure instructions, optimized compile contains zero. Served the **same verified local static export** through a disposable test-only HTTP response containing one synthetic additional hidden h1; no website file changed. Normal Python stopped at `assert page.locator("h1").count()==1`, exit 1. `python -O` on the exact same response returned exit 0 and printed all three desktop/mobile/narrow PASS messages, demonstrably false.

## Fix and verification

Add module docstring clarifying this is local static QA, no SLAY execution. After imports and before config/launch, require `__debug__`; exit nonzero with an explicit instruction to run without optimization when false. On the isolated proposed candidate, all three invocations (-O, -OO and PYTHONOPTIMIZE=1) exit 1, emit the exact explanatory diagnostic, no PASS messages, with deliberately unavailable browser path and unreachable loopback URL confirming no browser launched. Normal compile succeeds, retaining existing test assertions. Earlier exact static website smoke already passed without optimization; the root-coordinated combined QA will run normally again.

The other style guidance (public API typing/docstrings, broad formatter/linter installation) is not an actual application scope: this file is a one-off local QA script, not a Python service or exported API. Avoid new tools, deps, or unrelated blanket format churn. Other independently assigned smoke reliability/configuration improvements remain separate non-overlapping hunks and must preserve this guard. No installation commands or application file cleanup were executed.
