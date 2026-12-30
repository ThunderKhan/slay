# Darwin scan-to-confirm identity (read only)

This Blood 0.0.26 experiment records a candidate directory's exact path and its
entire chain of directory identities, starting at `/`. It emits JSON or `null`.
It is **not** linked to Slay, and its FFI allowlist contains only
`fgetattrlist` and `getattrlistat`. It does not open leaves, enumerate contents,
create a staging directory, or remove anything.

At each component it compares a no-follow name observation to the held
directory descriptor, then checks the name again on unwind. Every observation
requires the full SDK attribute bitmap, directory kind, nonzero physical
volume and file IDs, and usable birth and change times. The logical path can
cross volumes **before** reaching the chosen workspace; below the workspace
any change of physical mount makes the observation unavailable. A capture
at the workspace itself, filesystem root as scope, symlink, relative path,
empty or dot component, or excessive depth is rejected. The stable ancestor
records omit ctime so creating an unrelated sibling will not invalidate a
candidate. The candidate itself includes ctime.

## Native check

```sh
# On macOS, with Blood 0.0.26 on PATH:
cd research/darwin_identity
xcrun clang -std=c11 -D_DARWIN_C_SOURCE -Werror -fsyntax-only sdk_abi.c
blood check && blood test
bin="$(mktemp -d)/darwin-observation"
blood build -o "$bin"
python3 verify.py "$bin"
```

The verifier compares the whole chain with macOS stat, moves the **same**
candidate between an old and a new parent, replaces the target, checks
aliases and volume boundaries, and verifies sentinel contents in private
temporary fixtures. The separate workflow also builds the unmodified Slay
binary and runs the real JSON and NDJSON discovery/live-refusal/dry-refusal
checks. No live user directory is an authorized cleanup target.

## What this does not prove

Even a matching capture is only an observation, not permission to mutate.
It cannot establish uninterrupted attachment, prevent inode reuse across
scans, or prove an atomic identity-conditioned quarantine. A descendant
manifest, filesystem policy, safe handling of special files, recovery, and a
native independent review of any future mutator remain separate gates.
The existing [descriptor experiment](https://github.com/ThunderKhan/slay/tree/a7e543e1a432ff26a80d2e09a97bfe579009e634/research/darwin_guard)
and [metadata-only staging experiment](https://github.com/ThunderKhan/slay/tree/c32feb66ee26850bcb7f884ee743f6752cc7e1f3/research/darwin_metadata)
cover different controlled fixtures. Neither is a production macOS remover.
