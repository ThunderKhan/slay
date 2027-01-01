# attack-tree-construction — defensive trust boundaries of the static installer page

**Review:** complete, evidence-only. Read the full pinned Dua Studio `13-security/attack-tree-construction/SKILL.md` (blob `b58a37e6dabcbda17838e0300bd27183f6d860e0`) and full `references/details.md` (`c1ae2a1693379767c479203aa953e670397381ec`) at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. Templates/attack examples read as defensive modeling guidance; no exploit, script, vulnerability scanner, external target or native installer executed. Exact website checkpoint `ba12c5b541b7949ddfbfeb6920370fcd47fd2dec`. Fresh Git comparison from accepted code-review input `155e3a651ca6c77d70683578dccd870161d2ef58` changes only README/design and audit Markdown; application, tests, lock and platform config unchanged.

## Assets, boundaries and assumptions

The actual one-page static Next export (`next.config.ts` blob `0e58c8a0bb7d171ec14b56a844fce1658acb5f90`) has no live backend, login, upload, billing, browser filesystem cleaner or execution API. The sensitive user decision is trusting and **manually** pasting the displayed source-preview command in their own shell. Protect its authenticity, exact displayed/copied bytes, selected platform and associated documentation; protect truthful preview/safety/evidence claims, real local assets and visitor privacy. The site only copies literal text on a deliberate clipboard action. Native release/removal and shell execution are a separate trust boundary, not browser capabilities.

## Compact defensive tree

The undesirable root outcome is **a visitor receives unsuitable instructions or relies on an unsupported safety claim**. OR means any child would undermine that outcome; AND means both listed conditions are required for the consequential effect. These are risk conditions to prevent, not tested attack paths.

```text
Visitor receives untrustworthy instructions or claims [OR]
├── Instruction/provenance integrity failure [OR]
│   ├── Published source/build artifact authenticity fails
│   ├── Displayed/clipboard bytes or reviewed guide lose agreement
│   └── Third-party launcher trust fails [AND]
│       ├── Reviewed initial launcher authenticity not maintained
│       └── User elects to execute the downloaded preview in their shell
├── Scope/status misunderstanding [AND]
│   ├── Preview or platform-safety limits are obscured / inaccurate
│   └── User relies on the unsupported implication
└── Presentation/availability interference [OR]
    ├── Misleading presentation from an untrusted enclosing page
    └── Essential local evidence or instructions unavailable / stale
```

Privacy and test isolation are additional assets: only the three-valued local preference cookie is intended; no sensitive form/session/token or user-activity data service is implemented. No untrusted URL interpolation or remote data drives command selection. A QA router is not a visitor network sandbox. The tree excludes invented account/auth/database attacks, physical access and native deletion operations.

## Defensive controls and residuals

| Condition | Existing exact control/evidence | Residual defensive priority |
| --- | --- | --- |
| Published artifact authenticity | Lockfile/integrity entries and static export; exact source tree and build verified by prior independent acceptance. The original source is traced in SOURCE_IMPORT. | **High consequence, likelihood/access not assessed.** Maintainer/hosting/repository access controls, review and publication provenance require separately authorized verification; no assertion that live hosting is immune. Re-run exact tests when the source/lock changes. |
| Literal / clipboard / associated guide consistency | `install.tsx` (`028ca7cb795b2667e00350f17ba1b230227a1726`) selects one of three fixed labels/two literal commands; stored OS preference only matches three exact values. Two installer panels share selection, prevent stale status, expose complete command/manual retry; exact independent SHA-256 and translation protection, all launcher/guide hrefs pinned. `browser-smoke.py` verifies 36 real seed/reset copies in the accepted category-10 smoke, exact hrefs and two independent failure mutations. | **High consequence if invariant lost.** Preserve independent literal oracles and exact pinned link checks; do not let appearance alone prove command integrity. No claim browser clipboard is protected against all external interference. |
| Initial launcher authenticity / user execution | [Exact preview guide](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md) blob `4bf256ca6a554d06ddef07b059624b36efd6ba72`: compact paste trusts reviewed immutable Git ref plus HTTPS, refuses redirects and empty/partial downloads; native CI compared exact public response bytes. Initial compact launcher has **no user-side first-stage inline digest**. Subsequent Python bootstrap/compiler are checksum-verified; guide offers the separate explicit first-stage verification option. | **Highest review attention because user elects to execute code outside the browser.** Keep the review/full commit and checksum guide visible, explicitly distinguish trust of initial download from downstream checksums, never relabel preview as official release. Do not silently change tested command or bypass user's informed decision. |
| Scope/status/data accuracy | Visible requirements, source preview/no binary caveat, Linux guarded cleanup versus macOS/Windows discovery-only, explicit review and dry-run language. Actual native capture, clearly labeled examples and four separately linked measured benchmark runs, not fake analytics. | Maintain accurate source-backed and platform-specific claims; future release/native changes require their own gates. |
| Presentation/interference | `vercel.json` blob `2b591f5e074aece9b2642065bd6d163fbcc9f4d7` declares noindex/nofollow and nosniff; local fonts/assets, no remote image optimizer. Wordmark fallback independently tested at real failed requests and healthy pixel parity. | **Defense in depth:** noindex is not access control; actual deployed headers, embedding restrictions and host/account configuration have not been verified here. Current repository header file does not declare CSP/frame-ancestors; coordinate any compatible hardening with the relevant security review, not a blind blanket policy that breaks static hydration. |
| Privacy and QA origin scope | No account/PII/backend surface; finite OS preference. Local-only QA URL validation, shared guard blocks direct off-origin requests (fresh tripwire zero hits in prior exact combined test), blocks service workers and detects redirect drift. | Redirect drift detection is not pre-network redirect confinement. Keep QA against trusted local export, do not use hostile remote targets or describe the router as a network sandbox. Separate platform/network review if scope changes. |

Prior dependency review explicitly identified a version-level Next advisory with no demonstrated reachable affected application path; current lock unchanged. Do not claim dependency or build-system immunity; dedicated security/dependency reviewer establishes current applicability/remedy and verifies any update. No speculative attacker time/cost/stealth scores or numeric risk/coverage percentage: no authorized attack experiment or calibrated likelihood data. Priorities above indicate defensive consequences, not tested exploitability.

**Disposition:** document the actual trust model and preserve proven invariants. No additional application architecture, external security probe, user credentials, shell command execution, source patch or ref update in this bounded review. Residual initial-launcher trust, deployment hardening and dependency decisions remain explicit security/release considerations for their corresponding owners. Re-evaluate when command/source pin, hosting config, runtime dependencies, or platform release claims change.
