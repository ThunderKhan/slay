# Product requirements

Developers need to find old dependencies, inspect the workspace that owns them and decide what to remove. Automation users need reliable process status and parseable results. Library users need cancellable scans and deletion outcomes.

1. Running slay in a project should open a live list with the node profile. A developer can inspect a result, open its parent, filter the list and act on the intended selection.
2. A polyglot workspace can combine profiles, define marker rules, exclude protected trees and narrow results by age.
3. Scripts can stream discoveries, collect a final report or explicitly request unattended removal. A failed deletion must remain visible to automation.
4. Existing library consumers need a tested compatibility entry point alongside the native core.

Release requires evidence for every [contract](contract.md) row. Additional commands, new profiles and performance optimizations cannot substitute for missing behavior. No background cleaner, cloud inventory or unsolicited telemetry. Speed is a measurement, not a release claim.
