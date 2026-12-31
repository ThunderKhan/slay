# ADR 002 · Practical native cleanup on trusted local workspaces

**Decision: approved product scope; accepted under the revised practical native scope on exact runtime `57a1b92db217defad6b85bb2efaf85bf829ea79a`.**

Exact runtime candidate `57a1b92db217defad6b85bb2efaf85bf829ea79a`, CI checkout `3806676ff67c6e71bf0eb040d9a041c0c38585ca` and tree `d4c15c7282be281b0a3a56aeea636bd6653fadd9` (the head and checkout trees are identical). [Slay CI 52972112526](https://github.com/ThunderKhan/slay/actions/runs/52972112526), [Distribution 52972112446](https://github.com/ThunderKhan/slay/actions/runs/52972112446) and [Completions 52972112449](https://github.com/ThunderKhan/slay/actions/runs/52972112449) passed all nine jobs. The [independent final acceptance ledger and raw archive](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md) records the scoped cases, conditional native fixture limits, executable hashes and prior failed runs. [dedicated mounted-fixture run 52972816553](https://github.com/ThunderKhan/slay/actions/runs/52972816553) completed the separate final executable benchmark gate (see raw archive). Neither historical no-go research nor conditional native fixture unavailability is reclassified as successful verification.
Amends the Windows/macOS part of [ADR 001](10_ARCHITECTURE_DECISION.md),
[T009](tickets/T009_REMOVAL.md), [T013](tickets/T013_INTEGRATION.md) and
[T014](tickets/T014_RELEASE.md). The repository owner selected an npkill-like
trusted-account cleanup model to complete the standalone product. This is a
change of the original native acceptance criteria, not proof that the original
atomic-staging/recovery requirements were satisfied. The Linux implementation and
its stronger verified guard are not weakened by this decision. No release,
registry publication, public download or website support claim is approved by
this document.

## Reference and why the decision changed

The pinned npkill revision is
[`ca908483869c51ccf81dcde05a717c165b053785`](https://github.com/voidcosmos/npkill/tree/ca908483869c51ccf81dcde05a717c165b053785).
Its [Unix file service](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/services/files/unix-files.service.ts)
executes `rm` with the argument vector `['-rf', '--', path]`; its
[Windows file service](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/services/files/windows-files.service.ts)
awaits `fs/promises.rm(path, { recursive: true, force: true })`.
Both are ordinary permanent namespace removal operations; neither service
establishes Slay's previous additional atomic expected-identity/staging/recovery
guarantee. The broader upstream API and CLI semantics are still compared against
the pinned source and independent fixtures.

Slay retains one standalone Blood core with OS-specific guarded filesystem
operations, not an npkill wrapper, shell interpolation, Node deletion runtime,
external cleaner or privilege escalation. The typed Node compatibility adapter
continues to call the trusted native executable for live removal. Reference
behavior is not an instruction to copy upstream unsafe edge cases.

The original integration candidate
[`335d4637d204f5e6fd84daa37b6d8642df3b9b26`](https://github.com/ThunderKhan/slay/tree/335d4637d204f5e6fd84daa37b6d8642df3b9b26)
passed native discovery, CLI/API/reference and ordinary distribution checks with
Windows/macOS refusal, not successful native cleanup. Its
[exact warm and mounted-filesystem evidence](https://github.com/ThunderKhan/slay/blob/259ac62861f2a2004af17d464658c7147f7509c4/docs/evidence/T014_335D463_RESULTS.md)
and historical [Darwin lease no-go](https://github.com/ThunderKhan/slay/blob/a8b8d5820ae38908672519371a44e1c7de1fdc97/docs/evidence/T013-DARWIN-LEASE.md),
[Windows strict mutation no-go](https://github.com/ThunderKhan/slay/blob/42eb39e5943100b8533a8256f1c81a370ea524c4/tests/windows_namespace_manifest/MUTATION_FIXTURE.md)
remain valid **for those exact revisions and stronger research requirements**.
Those experiments did not prove the universal impossibility of a stronger
primitive. They do not authorize mutation and are not replaced by invented
passing results.

## Product boundary and non-goals

| Host | Release acceptance policy | Cleanup contract |
|---|---|---|
| Linux x86-64 | `required` | Existing held-identity, mount/manifest and private non-overwriting staging guard; retain all adversarial and recovery tests. |
| macOS arm64 | `practical` | Trusted local workspace; native no-follow, stable identity/type/device checks, preflight and immediate revalidation, permanent cleanup without required private staging. |
| Windows x86-64 | `practical` | Trusted local workspace on verified fixed local NTFS; native volume/file IDs, type/reparse checks, exact component paths, preflight and immediate revalidation, permanent cleanup without required private staging. |
| Unsupported filesystem/path/platform | refuse | No mutation, no fallback to an unverified backend. Read-only discovery is independent. |

**Use only in a trusted, user-owned and idle local workspace.** Stop development
servers, build/package tasks and sync jobs, and close applications actively
using or watching the selected target before cleanup. Do not clean an active,
shared, network-mounted, system, untrusted or other user's workspace. Do not elevate to overcome a
refusal. A user-visible warning must make permanent deletion and partial-loss
risk clear before live confirmation; documented unattended usage has the same
preconditions. Review a read-only/dry-run preview first. No background/unsolicited cleanup, automatic retries, privilege acquisition or
recovery promise. An explicitly requested and authorized unattended batch is
still supported within the same preconditions.

The Windows/macOS contract deliberately does **not** guarantee an atomic binding
between the last observed identity and ordinary namespace mutation, protection
from an adversarial same-privilege process or concurrent rename/replacement in
that residual check-to-use window, rollback, staging/quarantine, trash/recycle
bin, recovery of deleted files or atomic whole-tree deletion. A directory/file
may be changed or partly removed if an operation errors or is interrupted.
Observed stale identity or unsafe structure before an operation must still
refuse; the narrower scope is not permission to ignore observable changes.
No claim of protection against a live or shared workspace is made. Linux's
existing staged guards and documented trusted-account/private-staging boundary
remain intact.

## Mandatory guard and user-visible behavior

1. **Explicit authorization.** Discovery and measurement are read-only. A
   candidate name or a successful filter does not authorize mutation. TUI
   acts on the frozen selected identities only after a separate affirmative
   confirmation read while not scanning. Cancel/quit does not mutate. Batch
   requires the existing explicit `--delete-all` and `--targets` intent,
   affirmative text confirmation or explicit `-y`; machine modes require
   `-y` and never prompt. Sensitive/default-exclusion rules retain their
   existing T004/T005 behavior, including explicit inclusion where allowed;
   this does not override an absolute protected-path refusal. The adapter's
   explicitly subscribed `delete$` request is the API authorization, not a
   stale scan row or an injected file/worker service; do not run before
   subscription or route live mutation to a replacement service.
2. **Dry run.** All existing dry-run spellings and modes remain non-mutating.
   CLI dry-run uses the authorized native validation/preview path; API
   simulation remains a distinct, non-mutating typed result and does not
   dispatch the live bridge. Do not interpret simulated success as verified
   deletion. Validation errors must not fall through to removal.
3. **Path and containment.** Reject filesystem/volume/share roots, the selected
   scan root itself, dot and parent components before normalization, ambiguous
   or invalid names/path forms, protected OS/user roots and ancestors, reserved
   recovery names and candidates containing reserved recovery data. Reject
   unsafe origin and ancestor symlinks/junctions/reparse points, unknown
   metadata, unsupported filesystems, escapes and crossing the allowed
   device/volume/mount boundary. Windows ordinary fixed local DOS-drive
   spelling is the initial mutation scope; UNC/device/ADS/ambiguous alias forms
   are refused. The typed adapter validates raw mutation path spelling before
   resolution (including dot, malformed Unicode, drive-relative/current-drive,
   repeated/trailing separators, invalid DOS names and components), including
   preview requests; native guard remains the final authority. Ordinary
   unambiguous relative input and drive-absolute input remain supported where
   valid. Read-only alias/name support does not grant removal authorization. The initial Windows policy also forbids a direct drive child,
   a candidate equal/ancestor to HOME or USERPROFILE, and the SystemRoot
   subtree or its ancestors, plus drive-level Windows, Program Files,
   Program Files (x86), ProgramData, System Volume Information, $Recycle.Bin,
   Boot and Recovery subtrees. Strictly match each actual enumerated
   component rather than resolve an 8.3 alias into an authorized path.
   The initial macOS policy protects top-level and volume roots, account
   home roots (including /Users/<account> and HOME/ancestors), protected OS
   data locations such as /System, /Library, /Applications and /dev, and
   their relevant aliases. Home descendants are still subject to the
   existing sensitive-result and explicit-authorization policy, not a blanket
   claim of safety. Exact protected rules and platform-specific limitations
   are to be linked from the implementation acceptance report. POSIX paths must be representable exactly; do not silently skip
   invalid directory entries. Preserve raw path identity, separate from
   presentation escaping, and do not rely on a string-prefix check alone.
   Concrete platform protected-path and filesystem rules must be documented
   with exact acceptance evidence; do not treat a synthetic check as proof
   about all system paths.
4. **Immediate pre-operation checks.** Preserve scan-time identity and validate
   the absolute ancestor chain, selected candidate type and device/volume,
   using native no-follow metadata. Enumerate the tree with bounded resources
   and preflight all names/types/containment, including reserved descendants
   and known links, before mutation. Re-open/revalidate expected attached
   ancestor/target identity and type immediately before each destructive
   native operation. Refuse observed changes, inaccessible/unknown metadata,
   unsafe/special entries or changed ancestry; stop on the first failed or
   unverified operation within a request. Directory change stamps must not
   mistake the operation's own expected changes for a new object; nevertheless
   a replacement seen at a recheck is not authorized. The explicit native API
   captures a fresh identity for a valid literal object, not a scan-less
   bypass; a verified absent object may be an idempotent API no-op, never a
   blanket success for denied, ambiguous, disappeared-after-approval or
   unknown paths.
5. **Do not follow links.** A symlink/junction selected as a directory target
   is not an ordinary traversable directory. A recognized descendant
   symlink/junction can only be removed as a link entry itself (or be refused);
   no traversal or deletion of its referent, even if broken. A supported
   explicitly requested API regular file or link can be removed as that object
   after the same guard. Unknown reparse kinds, volume mount points, special
   entries and unsafe/unrepresentable names are refused. Hard-linked ordinary
   files must be unlinked by name without writing bytes/attributes or touching
   an outside alias; no actual freed-byte guarantee from link counts or
   pre-scan allocation. No chmod/ACL/reparse/attribute mutation, elevation,
   shell expansion, wildcard fallback or unsafe retries to force success.
6. **Failures and interrupted operations.** Return a failed per-item outcome
   on an unsuccessful, unverified or incomplete cleanup, with a diagnostic.
   Never report a cancelled, refused, simulated or failed item as deleted or
   include its estimated allocation among successful deletions. Preserve
   existing text/JSON v1/JSON-stream result fields and nonzero failure status;
   retain successful results independently in a mixed batch. A post-start
   failure can leave partial changes; report that possibility and ask the
   caller to inspect/rescan and make a new authorization, not retry
   automatically or imply recovery. Native API subscription failure or
   interruption cannot report success before the native result. No synthetic
   staging path/rollback claims on practical platforms. Existing Linux
   staging diagnostics remain truthful and unchanged.

This is a bounded contract for a local tool, not malware containment or an
assertion that all platform primitives are equivalent.

## Acceptance case matrix (exact candidate and scope)

All live checks use generated private fixtures under the test's temporary root.
Never pass actual OS/home/system/checkout locations into a mutation test. Test
protected rules using controlled stand-ins/pure validators and recording guards
as well as safe real fixture-root refusal. Preserve an outside marker in the
same sandbox (bytes, ID, path and any relevant link identity) and a non-target
inside each fixture; compare before/after inventory for all nonmutating cases.
Record the exact command/keys, native revision/binary, outcomes, exit status and
actual files, and independent review. Run each required policy on a real native
runner and repeat fresh fixtures with permitted normalization.

| Case ID | Required evidence on macOS and Windows (Linux existing cases unchanged) |
|---|---|
| PR.A1 | Default scan/no explicit target, declined TUI and batch, invalid/missing authorization, malformed options and both machine modes before explicit `-y`: no mutation; actual console state restored. |
| PR.A2 | Confirm one valid discovered directory with regular child files; real text batch, interactive selection and native adapter success on disposable targets; authorized directory and contents gone, unrelated/outside markers and all other paths intact. |
| PR.A3 | Positive dry run in every applicable CLI/TUI/JSON/API path, including existing false-spelling compatibility where applicable: candidate untouched, checked before/after inventory, no staging writes/live bridge. |
| PR.G1 | Reject scan root, dot/parent/ambiguous spellings, protected roots and reserved recovery paths/descendants before mutation. Synthetic protected rules plus safe actual root/ancestor fixtures; no real system target. |
| PR.G2 | Symlink/reparse/junction ancestors and changed candidate/ancestor/type or identity **before the final recheck**: refuse; stale and replacement marker/IDs survive. No guarantee claimed for a replacement after the last check on practical hosts. |
| PR.G3 | Descendant symlink/junction (including outside/dangling), hardlink with outside alias, unknown/special entries and unsupported volume/path; supported links removed only as names, referents and outside aliases unchanged. Verify refusal for unsafe/unrecognized structures; do not silently skip raw/unrepresentable names. Where fixture creation is not permitted on a host, report that precise capability gap; a required missing native case remains a gate, not a mock pass. |
| PR.G4 | Directory with reserved recovery data or unsupported special entry: preflight refusal with full candidate and outside markers preserved. POSIX FIFO is one required safe generated obstruction case. |
| PR.F1 | Native locked/read-only/permission or equivalent obstruction: truthful failed result; preserve blocked object and outside marker. Preflight refusal is not interrupted recovery. If mutation started, possible partial outcome must be reported and no retry performed. Exercise the post-start failure/partial-result reporting path with a controlled seam, separate from ordinary clean success and actual native obstruction. Report if no actual partial-within-tree or live interruption was observed; a mixed batch or simulated error does not establish kernel rollback or an interrupted-tree experiment. |
| PR.F2 | Mixed batch with one success and one failure, text summary and JSON/JSON-stream version 1: per-item states truthful, exit nonzero, no failed/simulated count or allocation counted as deletion; unchanged outside and blocked paths. |
| PR.API | Typed consumer: explicit valid file/link/directory outcomes on supported native host, invalid path/options refusal, cold Observable (no mutation before subscription), verified absent no-op, dry-run never dispatches live bridge, errors/partial outcome visible, injected read/worker service can't authorize live deletion. Any unresolved method/alias behavior stays separately documented. |
| PR.R | Actual checksummed optimized installed binary, native command invocation and consumer, ordinary successful cleanup under each declared policy, archive/installer/uninstall safety and provenance. Re-run full exact platform matrix with ordinary `required` on Linux and `practical` on macOS/Windows, strict mode rejects `refused` fallback. |

Terminal artwork/layout is user-approved and frozen; only truthful warnings and
existing interaction/confirmation semantics may be adapted without redesign.
The agreed practical live review copy is “Path-based deletion: no guaranteed
recovery.” and “Failure may leave partial changes.”, preserving the permanent
confirmation and cancel controls. Show these in live TUI review and nonempty
live text batch (including explicit -y), not as decorative warnings in dry-run
or machine-success output. Keep machine JSON v1 schema and failed status
unchanged; safety limits are documented and failures are truthful.
Existing Linux guard adversarial/staged recovery tests remain mandatory;
practical platforms do not inherit that unproved recovery guarantee. A
recorded preflight refusal proves only the refusal, not mutation or rollback.

## Integration and release gate

The exact integrated ledger above records passing applicable revised cases, not a universal filesystem guarantee. the generated Windows target had no short 8.3 alias on the tested fixed NTFS volume, and malformed UTF-8 entry creation was rejected on the tested APFS volume; those contingent native mutation fixtures were not performed. Actual ordinary native identity, link/volume, reserve, refusal, authorization and scoped failure cases passed. Windows controlled final-root error injection after real child cleanup proves partial-result reporting, not a kernel failure or interruption; Darwin additionally observed actual native permission failure after child cleanup. Broader alias/filesystem claims require separate evidence. Ticket status is limited to this tested supported scope. No additional contract waivers or publication approval follow.

For future revisions, keep T013 in progress until exact new combined tree passes the appropriate
Linux/Windows/macOS native tests, real terminal and typed consumer/machine tests,
pinned oracle and independent review of the changed guard. Keep T014 blocked
until T013, all actual installed-product success policies, rejection of wrong
archives, checksums, native install/uninstall and upgrade/other-version refusal
evidence (do not infer a successful upgrade between released versions from a
synthetic record), and final exact release-build benchmark acceptance. Rebuild and rerun the established 480
paired warm/first-touch and dedicated 320 mounted-filesystem-cache protocols
after the final executable revision is frozen; compare independently matched
workload, raw data and hashes. Earlier 335d463 numbers are not the new
executable's result, and mounted-file-system cache control is not physical
storage-device coldness. Do not run another benchmark while the runtime
candidate is still changing.

This decision only waives mandatory atomic staging/hostile concurrent
replacement/guaranteed recovery on macOS/Windows; it does not bless unsafe
ordinary cleanup or waive unrelated parity discrepancies. Keep the bounded
[regex subset](../tests/terminal/search.md),
[adapter service limits](evidence/T013-ADAPTER-SERVICES.md), and other observed
unsupported cases explicit. No claim of full npkill compatibility while a
required/unaccepted discrepancy remains. Ticket completion and changed
user-facing platform claims require exact passing evidence and review;
publication remains a separate owner decision.
