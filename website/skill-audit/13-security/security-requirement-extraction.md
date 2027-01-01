# security-requirement-extraction — explicit requirements at the website trust boundary

**Review:** complete, focused approved configuration hardening. Read full pinned Dua Studio `13-security/security-requirement-extraction/SKILL.md` (blob `a56194330bf9f70cc78a24539d1ce6c5fea8845d`) and entire `references/details.md` (`2adbdd8b830cda6c903c572e37329bc6c47b793d`) at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. Exact website baseline `ba12c5b541b7949ddfbfeb6920370fcd47fd2dec`. The templates are design and traceability guidance, not a security scanner to execute. No compliance certification inferred, customer account/PII backend invented, or native/release scope changed.

## Threat-derived requirements

The actual product is a static source-preview landing page. The browser displays and copies literal commands; a person reviews and elects to run them elsewhere. The [attack-tree review](attack-tree-construction.md) identifies instruction authenticity, provenance, scope honesty, misleading framing, local evidence availability and privacy as meaningful boundaries. The following priorities are qualitative consequences and testable acceptance criteria, not claims about attack likelihood or regulatory compliance.

| ID / priority / type | Requirement and rationale | Observable acceptance and present state |
| --- | --- | --- |
| SR-W01 / high / functional | Display, select and copy only the reviewed immutable platform command, with matching full launcher/guide paths. Prevent misleading or mismatched user instructions. | Both panels, three fixed OS choices, independently known 163/166-character command digests, literal translation protection, selected panel/ARIA association and exact review hrefs. Accepted category-10 browser smoke covers both collapsed/full modes and 36 fresh seeded clipboard copies; controlled stale-href and copy-order negatives rejected. Must rerun when literal/pin changes. |
| SR-W02 / high / constraint | Preserve the informed boundary between browser copy, manual shell execution and source preview versus release. | Visible build prerequisites, no published binary, Linux guarded vs Windows/macOS read-only. Exact pinned preview guide states initial HTTPS+reviewed immutable Git reference trust **not user-side inline first-stage checksum**, downstream checksummed bootstrap/compiler and separate explicit first-stage verification option. Native installer/release acceptance stays separate. Existing source/doc control; no website command execution. |
| SR-W03 / high / constraint | Preserve release artifact and publication integrity. | Source/build/lock provenance recorded and verified against exact accepted tree; require scoped independent acceptance again for new build or lock. Maintainer/repository/deployment access and actual live headers require distinct authorized review; no claim of them here. |
| SR-W04 / medium-high / functional | The command-copy page must not be embedded by another page while presented as trusted instructions; disallow unnecessary base/object behavior without disturbing the real static app. | Actual config originally had only preview noindex/nosniff and no explicit anti-framing header. Approved targeted response header change below; benign local same/cross-origin frame rejection measured. No hosted deployment evidence yet. |
| SR-W05 / medium / constraint | Minimize unnecessary cross-origin referrer detail and browser device permissions; retain legitimate first-party clipboard. | Explicit referrer policy and camera/microphone/geolocation denial; no clipboard policy change. Genuine top-level normal copies, browser policy inspection (no device access) and benign local synthetic referrer receipt passed below. |
| SR-W06 / medium / functional | Fail gracefully when local evidence artwork unavailable; do not present fake native capture. | Existing per-instance wordmark text fallback and healthy actual SVG, accessible home names, actual terminal evidence and local full-size link; category 10/11 real missing asset/404 and normal/enlarged/forced-color checks. |
| SR-W07 / medium / constraint | Optional QA only exercises trusted local export and retains isolated results. | Existing validated loopback URL, no optimized-Python bypass, common local-origin guard/service workers disabled, direct off-origin abort with zero local tripwire hits, redirect drift recorded, unique screenshot child. Detection is **not** pre-network protection for all redirects; no hostile/public target QA. |

No app server, authentication flow, payment/card or sensitive data store exists. Account credentials/session encryption/role access/logging schemes from generic templates are not requirements for this landing page. No private/user device data requested. Existing Next version advisory is separately tracked for dependency review; this is not an assertion of vulnerability-free packages.

## Approved narrow response header change

Exact base `website/vercel.json` blob `2b591f5e074aece9b2642065bd6d163fbcc9f4d7`; scoped candidate `6ca6c562f754277d523e0ba24bb66e81a7e55716`. Parent coordinator authorized the four additions before editing the isolated candidate. Existing catch-all and headers (`X-Robots-Tag: noindex, nofollow`, `X-Content-Type-Options: nosniff`) retained. **Noindex is not authorization.**

| Header | Exact new value |
| --- | --- |
| Content-Security-Policy | `frame-ancestors 'none'; base-uri 'self'; object-src 'none'` |
| X-Frame-Options | `DENY` |
| Referrer-Policy | `strict-origin-when-cross-origin` |
| Permissions-Policy | `camera=(), microphone=(), geolocation=()` |

This is a deliberately narrow CSP, **not** a complete script/style or external resource policy. A blanket script-source/default directive could break Next's inline static hydration; no script/style directive introduced. No clipboard permission rule changed; actual app uses deliberate clipboard writes, browser QA verifies reads. No HSTS/domain/auth/protection changes without separate deployment context. The frame directives should be reconsidered only if a genuine authorized embedding use case appears.

## Actual local semantics and compatibility

JSON parsed successfully, preserved exact existing rule and header names/values, six unique valid key/value entries, no CR/LF in values. Served the already verified immutable site export using two disposable loopback HTTP handlers with exact respective base and candidate response headers (not a live Vercel test). Fresh production runtime byte identity follows the prior accepted unchanged source: no application file changed. Actual Chromium results:

- **Four benign frame observations:** base loaded correctly inside both same-origin and cross-origin local frame parents; candidate prevented both loads with browser frame policy message and absence of child site heading. No active content, overlay or user action was performed inside the frames. This establishes combined browser framing policy behavior; X-Frame-Options is configured as a legacy complement, not independently tested in a legacy browser. Other CSP directives are configured, no claim of separately rehearsed injection/object attack.
- **Three ordinary top-level browser contexts** (320×700, 390×844, 1440×900): received all six exact headers, intact rendering/fonts, both OS panels synchronized; **18 actual freshly reset real clipboard copies** matched independent platform SHA-256, all three output mode controls and benchmark selection worked, mobile menu opened/dismissed where applicable, local images decoded, no browser errors/network failures/document overflow or outside-origin request.
- Browser permission-policy API returned false for camera, microphone and geolocation in all three candidate contexts; no resource/device permission request made. First-party clipboard actual read/write worked.
- Benign synthetic link to another controlled local origin received origin-only Referer as configured; no private path or real external link followed. This confirms the explicit candidate behavior, not a claim of improvement over every browser's current default.
- Final run exit **0**, original export full file digest manifest unchanged. No core, application source, assets, dependency lock or optional browser smoke changes made.

**Deployment distinction:** candidate is a repo configuration proposal with observed local browser header semantics. Actual Vercel response headers, hosting overrides, preview authentication/embedding and CDN behavior have **not** been changed or queried. A later authorized preview should inspect delivered response headers and rerun normal real controls before publication. No external attack test, live hosting/protection update, clipboard policy restriction, SLAY command execution, installation, ref update or security certification.
