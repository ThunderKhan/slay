# security-threat-model — SLAY website

- Catalog: full pinned [SKILL.md](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/13-security/security-threat-model/SKILL.md) (abd3c1c95d49c4e0e0664f198f4bf168c6291aec), plus complete prompt-template (b6affb0d2f873ffe398f7a8df00095dc0ff01f59) and security-controls-and-assets (63d1455aeacfc97eaca4e371040dbadfbd791635). All at Dua Studio `c2fc3c756c7ecfb97a51db1412050cfadb475b69`.
- Pinned scope: `ThunderKhan/slay`, website branch exact `ba12c5b541b7949ddfbfeb6920370fcd47fd2dec`. This is a defensive model of risks and assumptions; **no confirmed exploit, remote attack rehearsal or new application finding is claimed**. No code change, dependency install, unsafe action, live-host probe, native execution or ref update.

## Executive summary

SLAY's website is a small static Next/React product landing, not a privileged hosted scanner. Its highest-consequence trust boundary is the **integrity of the exact source-preview command the visitor voluntarily copies and may later execute**, including source/build/deployment integrity and the initial pinned HTTPS launcher trust. The website itself performs no shell execution, native filesystem scan/removal, authentication, payments, uploads, or server-side mutations. Existing exact-byte native/website evidence, fixed selections, release caveats and pinned provenance are important controls. Separately review dependency and response-header hardening (other current security-category owners); the pinned baseline is not a claim that their updates are integrated or live. Treat this as a conditional website security model, not native safety or release acceptance.

## Scope and assumptions

- **In scope:** `website/src/`, `public/`, package/lock, Next and Vercel config, website docs, optional local browser QA's execution/evidence boundary. Read exact source tree and the prior entry-point inventory. All native removal implementation, underlying installer execution, package publishing, core CI, account credentials/settings, user machines and remote service testing are excluded.
- Intended usage: one public-facing informational/install homepage for native developer cleanup, actual Prized-source composition and approved SLAY logo. It displays examples and verified evidence. User directed a single-paste source-preview path and an isolated website skill audit on one shared branch, not an automatic product release.
- Deployment: `website/README.md` identifies Vercel project root and main production branch; `next.config.ts` has `output: "export"`. Preview noindex metadata and tracked headers remain until release approval. Noindex is **not access control**. Actual preview sign-in/anonymous exposure, TLS/edge behavior and production branch configuration were not live-probed here.
- Data sensitivity: site-authored static assets/text, fixed OS-preference enum, user-initiated clipboard writes of literals. No account/PII entry, remote scan results, uploaded user files or client secrets found in scoped source; routine hosting/browser requests may still have metadata. Any host log retention, analytics outside source, or account access/sensitive operations remain unknown and not assumed absent.
- Authorization: user-approved existing public controls and separate native preview install decision; no role/tenant/auth model for the page. Operator-controlled repo/deploy settings and native shell privileges are not browser visitor capabilities.
- **Assumption validation:** existing user/project and coordinator instructions establish these website-only goals/boundaries; no new feature, service or remote investigation requested. No need for a broad user interview in this enumerated audit. Material open questions for an eventual publication/security sign-off: (1) actual public/preview access and deployment-owner protection, (2) actual edge security headers/TLS and request-log collection/retention, (3) intended usage scale and future binary publishing/signing process when approved. These are explicitly unverified and conditional, not answers supplied on the user's behalf.

## System model

### Primary components

- Static landing HTML, local licensed fonts, original wordmark/icon and actual native dry-run SVG, CSS and React UI. One App Router home/layout, no API/server action or persistent product backend (`src/app/page.tsx`, `layout.tsx`, `next.config.ts`).
- Browser-local controls: OS default from UA / exact allowed preference cookie, copy and disclosure, mobile nav, static output/benchmark choices, asset fallback and decoration observer state. Prior entry-point review maps all nine effect groups (`src/components/install.tsx`, `chrome.tsx`, `ports.tsx`, `widgets.tsx`, `wings.tsx`).
- Authored GitHub source/doc/report links, exact preview command literals, pinned full guide and actual native verification links. The shell launcher and user's machine are a **separate** system; the web page never invokes them. Linux guarded cleanup vs macOS/Windows read-only remains accurate (`install.tsx:16–22,299–314`, `bands.tsx:503–542`, `README.md:8`).
- Build/deploy operators: Node >=24, npm lock and Next static export; Git/Vercel service outside the visitor UI (`package.json`, `package-lock.json`, `vercel.json`). An authorized deployment depends on trustworthy repo/build/publishing configuration, which is not a visitor API.
- Optional, separately invoked Python Playwright QA local-origin/context checks against a trusted loopback static server; artifacts in separate printed run directory (`tests/browser-smoke.py`, README optional settings). Not shipped application service.

### Data flows and trust boundaries

| Boundary | Data/channel | Actual controls and limits |
| --- | --- | --- |
| B1 — Visitor ↔ static host | HTTP(S) page/assets; normal request metadata | Static output, local assets, preview noindex/nosniff tracked. No server mutation/upload. Hosting TLS, access/log collection and extra edge protections unverified. |
| B2 — Browser inputs ↔ local UI | UA, 3-value preference cookie, click/key/focus/resize/visibility/history/asset events, DOM-local state | Fixed OS/mode/run arrays; exact cookie match; no free-form author data into URL/command; safe React rendering; bounded local state and observer cleanup. No authentication implied. |
| B3 — Explicit Copy ↔ OS clipboard | Fixed shell/command text, browser clipboard API and manual read-only selection | Human click and browser permission, exact known digests, failure/async feedback; no auto-paste/command execution or production clipboard reading. |
| B4 — Visitor choice ↔ external source/native shell | User-clicked fixed docs/evidence links; separately chosen paste invokes reviewed launcher/HTTP download outside website | Source preview caveat, reviewed commit/full source link, native exact-paste tests, checked pinned bootstrap/compiler; optional stronger first-stage checksum guidance. Initial compact launcher relies on GitHub HTTPS/review trust, not stated as pre-execution first-stage checksum on default command. User decides; native privilege and safety outside website audit. |
| B5 — Maintainer/build/deploy ↔ visitor assets | Source/lock/build output, HTTPS distribution | Lock+npm ci, source provenance, actual static build checks, isolated shared branch and review gates. Operator account controls, artifact attestation, deployed asset identity/security posture not inferred from code. Dependency and headers review in progress, not presumed committed at this pin. |
| B6 — QA operator ↔ trusted local server/browser ↔ artifacts | Local URL/executable/output env, actual rendered app data, generated screenshots | Loopback URL validation before browser, blocked scoped IPv6, direct off-origin abort, redirect drift reported (not firewall), fresh browser contexts/service workers blocked, unique output directory, no launcher execution. Operator must supply trusted local executable and fixture origin. |

#### Diagram

```mermaid
flowchart LR
  M["Maintainer"] -->|reviewed source| B["Static build"]
  B -->|assets| H["Static host"]
  U["Visitor"] -->|page request| H
  H -->|page and local assets| W["Browser UI"]
  U -->|explicit selection| W
  W -->|fixed command on click| C["Clipboard"]
  U -->|chosen paste| N["Native shell"]
  C -->|manual choice| N
  W -->|chosen links| G["GitHub"]
  N -->|separate trust boundary| G
  Q["QA operator"] -->|trusted local config| T["Local browser smoke"]
  T -->|loopback export| L["Local static server"]
  T -->|run evidence| A["Isolated artifacts"]
```

## Assets and security objectives

| Asset | Why it matters | Security objective |
| --- | --- | --- |
| Exact preview literals, pinned launcher/guide identity and stated prerequisites | Wrong command or misleading trust could cause harm when visitor separately executes it. | I |
| Approved source, lock, static HTML/JS/assets and deploy authority | Modification can undermine all visible proof, UI and links. | I/A; operator credentials C/I (not in scoped source) |
| Actual SLAY platform/approval claims, benchmark/read-only sample provenance | False promises can induce unsafe choices; evidence integrity maintains user trust. | I |
| Browser-local enum preference, selection and clipboard feedback | Only chosen fixed value should be presented, accurately reported and manually recoverable. | I/C (low sensitivity OS enum) |
| Real local media, readable controls and website availability | Legitimate users should be able to review/install preview without deceptive fallback. | I/A |
| QA run output and test result integrity | False green or conflated screenshots could wrongly approve a changed build. | I/A |
| Hosting/browser request metadata if retained | Logs may reveal activity even though app collects no personal data. | C; actual collection/retention unknown |

## Attacker model

### Capabilities

A public visitor can use ordinary browser controls, choose OS/modes, modify their own local preference, follow links, deny clipboard, and load static resources. A different party could potentially compromise a dependency, repository/build/deploy account, external source/transport or embedding context if its separate prerequisites are met. An operator may accidentally use an untrusted QA executable/site or misinterpret output. These are threat assumptions, not evidence of compromised accounts.

### Non-capabilities

Mere webpage access does not grant a server mutator, auth session, admin role, other tenant data, host shell privilege, filesystem cleanup or automatic launcher execution. No evidence exists of a public upload/parser/service accepting paths/commands. Private repository/hosting credentials, same-origin code execution or local shell privileges would require separate compromise/authorization; do not attribute those to an ordinary visitor. No live host access, malicious external infrastructure or native cleanup trial was conducted.

## Entry points and attack surfaces

| Surface | How reached | Boundary | Notes | Evidence |
| --- | --- | --- | --- | --- |
| Static document/assets | Normal navigation | B1/B5 | One landing, local SVG/font assets, preview metadata; no app API | `src/app/page.tsx`, `layout.tsx`, `next.config.ts` |
| OS/copy/disclosure | Actual buttons/tabs, browser UA and cookie | B2/B3 | Exact allowed literals and denied-copy read-only selection | `install.tsx:23–298` |
| Menu/brand recovery | Actual input and browser callbacks | B2 | Local boolean/geometry only, real onError fallback | `chrome.tsx:8–200,224–268` |
| Sample output/benchmark/reveal/shimmer | Fixed selectors, focus/observer/visibility | B2 | Static example data and fixed associated report, no user-upload/parser | `ports.tsx`, `widgets.tsx`, `wings.tsx` |
| Preview source/links | Explicit copy/link click, then voluntary shell paste | B3/B4 | Pinned guide, human review and clear non-release/native capability caveat | `install.tsx:16–22,300`, README:8 |
| Build/deploy inputs | Trusted maintainer and CI environment | B5 | Lock/source provenance; operator config outside public page | `package*.json`, `SOURCE_IMPORT.md`, `vercel.json` |
| Browser QA | Developer invokes optional Python script | B6 | Trusted loopback config, assertions and independent artifacts | `tests/browser-smoke.py`, README:15–25 |

## Top abuse paths (defensive risk hypotheses, not reproduction steps)

1. **Integrity of delivered command:** if source/build/deploy authority were compromised, a visitor might copy altered text while trusting the expected product. The potential harm arises only in the user's separately chosen native execution, making asset/source integrity the priority.
2. **Initial launcher provenance:** even correct website text depends on the reviewed pinned remote launcher and HTTPS trust when the visitor separately pastes it. Loss of source/transport integrity could undermine the native preview's first stage; the optional full first-stage checksum and pinned source review reduce this residual.
3. **Dependency/build integrity:** a compromised or vulnerable package/build input could change generated output or CI trust. Locking controls version drift, not every security defect. The active dependency reviewer must verify repairs on the final candidate.
4. **Misleading local choice/feedback:** erroneous cookie or interleaving clipboard promise could misassociate platform/status with selected text. Actual exact-enum parsing and asynchronous guard evidence protect against these named regressions; no arbitrary command interpolation.
5. **Presentation/embedding integrity:** an unassessed host/embedding context could mislead a visitor about official branding, links or preview status. No account/transaction surface magnifies this, but command-copy decisions remain meaningful; header reviewer owns testing appropriate controls on the actual site.
6. **Privacy/operational metadata:** normal page requests and an OS preference cookie may expose routine request metadata to the chosen host; external links intentionally visit GitHub. There is no source evidence of personal-data collection beyond that boundary, and host log/retention assumptions require confirmation before stronger claims.
7. **QA trust/evidence:** a tester who points at an unsafe local fixture/executable or conflates output may incorrectly conclude a build is safe. Current configuration checks, route guard scope, explicit failure assertions and per-run directories reduce accidental misapproval; keep QA restricted to trusted controlled input.
8. **Availability and false fallback:** a genuine local asset or host failure could conceal product evidence or branding. Actual missing-wordmark fallback preserves understandable navigation; missing native evidence remains truthfully unavailable, not replaced by fabricated capture.

## Threat model table

Priorities are conditional model judgments, not discovered vulnerabilities. L = likelihood; S = impact severity.

| ID | Threat source | Prerequisites | Threat action | Impact | Assets | Existing controls | Gaps | Recommended mitigations | Detection ideas | L | S | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TM-001 | Compromised maintainer/build/deploy authority | Attacker gains separate write/publishing capability; visitor chooses to run presented command | Undermine delivered command/source or visible provenance | Potential user-host harm and product integrity loss | Exact literals, source/assets | Fixed command digests, explicit preview, shared-branch exact verification, pinned review links (`install.tsx`, README, smoke) | Actual account protections/deploy provenance not verified | Preserve controlled ref/deployment review, least-privileged publish, independently compare delivered command/artifact; keep user-action-only copy | Review changed command hash/guide/build source and deployment revision before approval | low conditional | high | high |
| TM-002 | Compromised external source/initial HTTPS trust | User chooses to paste; source/transport integrity lost | Undermine first-stage launcher provenance | Potential code execution at user's own shell privileges, independent of website | Launcher identity, user trust | Pinned HTTPS launcher, full commit/source guide, pinned checksum bootstrap/compiler, native tests, optional first-stage checksum (`README.md`, `install.tsx:16–22`) | Default compact first-stage trusts HTTPS, not its own mandatory checksum; native review separate | Keep explicit native command review and stronger optional verified first-stage checksum documented; never auto-run, no release claim until T013/T014 | Compare known exact command and reviewed launcher/full commit; reject native test or identity mismatch | low conditional | high | high |
| TM-003 | Dependency/build supply chain | Vulnerable or altered package/build environment | Compromise static output/build process | Integrity/availability; possibly misleading copy experience | Lock/build/source | Committed npm lock, npm ci workflow, exact lint/type/build/browser checks | Specific dependency security review/update is ongoing; baseline versions are not proof safe | Coordinate actual verified dependency update; keep lock, no speculative packages, inspect build diff and repeat local smoke before approval | Trusted dependency advisories/checksum/lock diff by designated owner, exact build checks | medium conditional | high | high |
| TM-004 | Browser input or async error | Malformed local preference or overlapping operations | Distort selected platform or public copy feedback | Wrong local selection/false success, generally reversible until user separate paste | Cookie/UI/clipboard | Exact enum/default; request-attempt guards, manual read-only recovery, native clipboard sentinel and race negative controls (`install.tsx`, smoke) | Clipboard writes already submitted cannot be revoked; browser/device coverage bounded | Preserve literal selection, permission/refusal messaging, exact bytes and stale-result tests; never infer cleanup authorization | Known copy/denial/order smoke failures, selected guide mismatch | low | medium | low |
| TM-005 | Misleading presentation or embedded context | Foreign embedding/host behavior permitted; deceptive surrounding content | Misrepresent product identity or copy decision | Brand/visitor confusion, conditional separate command trust effect | UI/brand, command integrity | No app account; fixed locally rendered text/assets, tracked nosniff, actual brand fallback | Live header/embedding/CSP enforcement not verified; other reviewer owns it | Apply evidence-based defense-in-depth headers after compatibility review; avoid new remote script. Do not call noindex authentication | Header/config verification and real browser smoke at exact deployed preview when authorized | low to medium conditional | medium | medium |
| TM-006 | Hosting/ordinary request metadata | Visitor requests page or explicitly follows external links | Unnecessary collection/retention of preference/request data | Low-sensitivity metadata exposure | Request metadata, OS enum cookie | Only fixed non-secret cookie, no app telemetry/auth or upload source; local fonts/assets (`install.tsx:31–60`, layout) | Host logs/access/retention and cookie policy unverified | Document actual preference and confirm relevant hosting privacy/retention; avoid collecting identifying data not needed | Review tracked integrations and authorized host privacy settings before publication | medium conditional | low | low |
| TM-007 | Mistaken/untrusted local QA setup | Operator selects hostile local fixture/executable or assumes route guard is isolation | Trigger unsafe QA trust or false success/evidence collision | Operator/verification integrity risk, not public site privilege | Test output, screenshots, operator machine | Local URL/config refused invalid before browser; service workers blocked; direct-origin abort/redirect detection; exact assertion/mutation controls, distinct output child (`tests/browser-smoke.py`) | Redirect detection may be after network; arbitrary configured executable must be trusted; no general network sandbox | Keep fixture/executable controlled by operator; use isolated environment for untrusted code; never execute displayed installer or target remote host; inspect blocked/failed diagnostics and unique output folder | Nonzero exact negative controls, no conflated images, rejected invalid URL/optimized Python | low in intended workflow | medium to high conditional | medium |
| TM-008 | Host/resource fault | Static asset/host unavailable | Interrupt legitimate content or controls | Partial product availability/confusion | Local assets/readable UI | Local assets; truthful missing-native-capture alt/link; actual failed wordmark readable fallback; static export | Host SLA/cross-browser/lazy failure coverage unverified | Preserve accessible real fallback and accurate unavailable evidence; monitor authorized host availability separately if needed | Local browser asset/HTTP failure logs and genuine missing-image fixture | medium | low | low |

## Criticality calibration

- **Critical (hypothetical):** active unauthorized control of official delivered installer text at scale with demonstrable user-host compromise, or proven public remote code execution in a privileged production service. No such evidence, and no privileged service exists in the reviewed website source.
- **High:** conditional integrity loss of the initial trusted preview/deploy chain with native consequences after a deliberate paste; verified severe dependency vulnerability in actual deployed reachable components. These warrant prioritized independent verification, not a claim they currently exist.
- **Medium:** validated misleading UI causing users to select incorrect preview bytes, or insufficient local QA trust/evidence or embedding protections that materially degrade a decision. Require concrete reproduction and preserve authority boundaries.
- **Low:** non-sensitive local preference handling, ordinary resource/unavailable-image presentation, purely local control state failures with straightforward recovery. Remain honest rather than equating every UI flaw with privileged compromise.

## Focus paths for continued defensive review

| Path | Why | Related threats |
| --- | --- | --- |
| `website/src/components/install.tsx` | Highest-consequence fixed command/copy, OS cookie, pinned review and native capability statements | TM-001,002,004,006 |
| `website/src/components/chrome.tsx` | Static links, guide provenance, real branding and mobile state/fallback | TM-001,005,008 |
| `website/src/components/ports.tsx`, `widgets.tsx` | Fixed examples/report links and bounded public selections | TM-001,004 |
| `website/package.json`, `website/package-lock.json` | Primary build dependency and lock boundary; separate active owner | TM-003 |
| `website/next.config.ts`, `vercel.json`, `src/app/layout.tsx` | Export and tracked response/metadata controls; deployed behavior unverified | TM-003,005,006 |
| `website/public/`, `src/components/demo/index.tsx` | Real evidence and source artwork, availability and truthful fallback | TM-001,008 |
| `website/tests/browser-smoke.py` | Local testing authority, exact guards/negative controls and artifact isolation | TM-004,007,008 |
| `website/README.md`, `SOURCE_IMPORT.md`, `design.md` | Operator/copy/preview provenance and limitations must match actual behavior | TM-001,002,005,006,007 |

## Quality and disposition

- All nine observed browser-local effect groups mapped; each trust boundary accounted for, no invented service or role. Runtime/site, native user-chosen action, maintainer pipeline and optional QA kept distinct.
- Explicit prior user decisions and coordinator scope retained. Live exposure/logging/host account controls and future publication remain open, conditional, not answered by inference. Dependency/header work belongs to other owners and is not asserted complete at this checkpoint.
- Exact current source/config/test/asset tree matches previously independently verified `31c58d7be555c6c915dfd660ecb50145dc6f3172` for runtime; the nonledger changes since are README/design documentation. Reuse existing real loopback/clipboard/asset/guard tests; no redundant build for this evidence-only task.
- No new proven attack, security defect, unsupported performance/safety guarantee or claim of full AppSec acceptance. Keep named controls and known limitations; pursue specific authorized verification on actual final candidate and separate publication gate rather than generic SaaS/security infrastructure.
