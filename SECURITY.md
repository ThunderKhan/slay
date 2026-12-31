# Security policy

SLAY permanently removes selected filesystem entries. Treat any unexpected filesystem mutation as a potential security or data-loss issue, not just a user-interface bug. No released version is covered by a formal maintenance schedule at this time; include the exact tested commit and executable version when reporting a problem.

## Report a vulnerability

Use GitHub's private vulnerability reporting **if it is available** from this repository's [Security tab](https://github.com/ThunderKhan/slay/security): choose **Report a vulnerability** and send the report privately. Availability of that button is not assumed by this policy.

If the private report option is unavailable, do not post the vulnerability, exploit, reproduction commands or affected user paths publicly. Open a minimal issue requesting a private security-reporting channel, with no technical details beyond the request, or use an existing verified private channel with the repository maintainer. Wait for the maintainer to establish a private route before sharing details. No unverified email address or third-party disclosure service is designated.

In the private report, include:

- The exact commit, build/version, OS, architecture, filesystem and invocation path (CLI, TUI, API, installer or adapter).
- Expected and observed behavior, whether authorization/preview was used, and the impact or unsafe boundary.
- The smallest reproducible **generated** fixture, sanitized logs, exit/result state and relevant outside-sentinel observations. Do not include personal files, actual sensitive paths, credentials, private keys or unredacted identifiers.
- Any proposed mitigation, known limitations and whether the affected behavior is still reproducible.

A useful report does not require running a live deletion on an existing workspace or proving exploitation against another person's data. Stop testing if isolation or containment is uncertain.

## What belongs here

Use private reporting for unexpected/unauthorized deletion, mutation during dry-run, guard/containment or no-follow failures, protection of reserved/recovery or protected paths, unsafe path interpretation, command or dependency injection, privilege misuse, installer/archive validation bypass, and other security-sensitive cases. A normal non-sensitive bug can use the issue template with generated data.

## Safety and coordinated disclosure

- Use read-only scans or dry runs first, with no real mutation of personal or shared data. All live mutation evidence must come from isolated disposable fixtures under an unprivileged account, with an unchanged outside sentinel.
- The intended-use boundary is a trusted, user-owned, idle local workspace, never active/synced/shared/system/network targets. Security testing remains restricted to generated disposable fixtures. Do not elevate privileges to defeat a refusal, retry an incomplete operation automatically, or infer reclaimed storage from an estimate.
- Follow the [engineering contract](ENGINEERING.md), [verification plan](docs/06_VERIFICATION.md) and [contribution guide](CONTRIBUTING.md).
- Windows/macOS practical cleanup in the separate verified integration candidate is permanent and may leave partial changes on failure; no universal rollback or hostile-concurrency guarantee is made. Linux retains its stronger staging guard in that candidate. Read the [scoped acceptance evidence](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md) for the exact tested revision; do not assume that candidate has been published or merged.
- Keep details private while the maintainer investigates and coordinates remediation. Any public advisory should describe actual affected revisions, mitigations/fixes and limitations after coordination. An unverified report is not a confirmed vulnerability.

No response-time guarantee, bug bounty or authorization to access another system or another person's data is implied by this policy.
