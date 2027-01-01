# Independent integration review

Input: installer candidate `59122ddca43384c3be8a964d8ff0850c4d527580`,
Blood 0.0.26 and npkill `ca908483869c51ccf81dcde05a717c165b053785`.
This is not a release sign-off. No user directories or workspace cleanups are part of these checks.

## Branch accounting

All 31 original remote branch tips were checked. The trees at the T000–T012
source tips are identical to trees already in this candidate's history (including
the T009 restore); squash commit identifiers do not imply omitted work.
Open work #17, #21, #22 and #23 is in the direct ancestry of #24. #18
(distribution), #19 (explicit API reads) and #20 (Windows console) were brought
together as changes in #21; their original branch tips are not ancestors. The
benchmark script, read-only consumer fixtures, API scanner and Windows console
module match their source blobs. Some surrounding glue and fixtures evolved.
The separate Darwin, NTFS and Windows console research histories remain separate;
they are not additional verified production removers.

## Executable evidence

| Case | Scope and result |
| --- | --- |
| Original four-job CI | [52539864574](https://github.com/ThunderKhan/slay/actions/runs/52539864574) passed Linux, macOS, Windows and reference at the input revision. |
| Original distribution | [52539864705](https://github.com/ThunderKhan/slay/actions/runs/52539864705) failed the installed adapter step on Ubuntu and Windows; macOS cancelled. This input is not a passing installation rehearsal. |
| Linux native | Pinned compiler archive SHA-256 checked; frozen dependency fetch/check, 25 native tests and debug build passed. The built public CLI reported v0.1.0. Existing argument, config, walk, metric, batch, authorization, machine output, PTY/theme and typed public consumer fixtures passed. |
| Linux reference | Six aggregate cases, six age/option comparisons, 20 profiles in both formats (69 positive/near-miss pairs per format), direct-file/link size and aliased-scan/read fixtures passed. Profile checks compare the pinned upstream CLI with **two** fresh Slay fixtures. Each invocation must leave the entire synthetic tree, including the external sentinel and isolated home, unchanged. |
| Native profile reference | The native CI job now also runs the same hand-labeled profile fixture and upstream CLI on Windows and macOS. [Linux, macOS and Windows all passed at 4adf10c3](https://github.com/ThunderKhan/slay/actions/runs/52839079647). This read-only comparison is scoped to those cases: it is not terminal, destructive or exhaustive platform parity. |
| Independent research | [Darwin descriptor rehearsal](https://github.com/ThunderKhan/slay/actions/runs/52838419611) and [Windows ACL rehearsal](https://github.com/ThunderKhan/slay/actions/runs/52838261653) passed on their own research revisions. Later the [macOS recovery inspection](https://github.com/ThunderKhan/slay/actions/runs/52839510167) and [Windows file-link observation](https://github.com/ThunderKhan/slay/actions/runs/52839206074) also passed on their isolated revisions. None turns on or proves product removal; Darwin native removal remains a no-go on this candidate. |

To repeat the profile comparison, build the pinned reference with its lockfile,
build Slay with the frozen Blood lockfile, then run
`python tests/integration/profile_matrix.py /path/to/slay /path/to/pinned-npkill`.
On Windows set RUNNER_TEMP to a neutral temporary directory **outside**
AppData/Local, since Slay intentionally hides that sensitive parent.

## Release blockers

No native guarded removal approval on macOS or Windows. The regex grammar is
not an exact ECMAScript replacement and a full TUI oracle is not established.
Strict all-host installed-product checks on a single integrated revision,
independent review and real cold-cache measurements on controlled hardware
remain separate gates. Do not turn a passed CI job into a parity or speed claim.

## Recovery namespace regression

At the input revision a read-only public scan of an artificial leftover stage
returned its nested dependency directory as a candidate. No destructive
baseline command was used. A recovery stage is not ordinary project data.

The defense checks the exact generated shape (32 hex digits, with ASCII case
folding for case-insensitive volumes) before traversal or selection. Explicit
roots within a stage are also ignored. Direct native removal rejects any
reserved component, and manifest preflight rejects a selected ancestor
containing one before staging that ancestor. It does not remove, repair,
rename or overwrite existing recoveries. Preflight is not an atomic snapshot.

`tests/integration/recovery_namespace.py` uses a disposable tree containing
an ordinary candidate, a similar legitimate directory, nested and direct
stand-in stages, and an external sentinel. It checks discovery in both
default and opt-out modes, explicit stage selection and nested scan roots
on each native host. Linux additionally checks ancestor refusal in preview,
explicit bridge refusal for a directory, file and missing leaf, and identical
names and bytes after every invocation. This is not evidence of working
Windows or macOS deletion.
