# Darwin scan-to-confirm identity (read only)

This Blood 0.0.26 experiment records a candidate directory's exact path and its
entire chain of directory identities, starting at `/`. It emits JSON or `null`.
It is **not** linked to Slay, and its FFI allowlist contains only
`fgetattrlist`, `getattrlistat`, and `geteuid`. It does not open leaves, create a
staging directory, or remove anything. The separate recovery mode can
inspect a private-looking stage's first-level names without following them.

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

## Interrupted-stage inspection (read only)

The separate `--inspect-stage ROOT STAGE` mode accepts a strict
`.slay-` + 32-lowercase-hex name below the exact workspace chain (no
link or physical volume crossing). It opens the stage as a directory,
requires owner == current effective UID and exact mode 0700, enumerates
bounded raw names, and uses no-follow stat on each first-level slot.
It rechecks stage identity/change time, ownership, mode, and extended
security status before returning. Output distinguishes a directory, file,
link itself or other object. Unknown names are preserved and never
interpreted as commands. Missing/uncertain identity, owner/mode, malformed
names or enumeration failure returns null. No journal of past observations
is invented: compare the returned chain against saved evidence before
drawing any conclusions about a replacement.

**Mode 0700 does not prove exclusive access.** Darwin ACLs may override
mode-bit assumptions. The descriptor security query requests only
`ATTR_CMN_RETURNED_ATTRS | ATTR_CMN_EXTENDED_SECURITY` with
`FSOPT_REPORT_FULLSIZE` (without `FSOPT_PACK_INVAL_ATTRS`).
Missing, failed, oversized, or invalid-length/reference attributes return
`unavailable`, rather than implying an empty ACL. A bounded returned
reference reports `returned_unreviewed`; it is not a validation of ACL
entries or inheritance. Apple's
[published getattrlist ABI](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/getattrlist.2)
and [attrlist flags](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/attr.h)
describe returned attributes and variable security data. The SDK check
validates the bit values and reference layout. All reports explicitly
say `manual-inspection-only`; no branch can resume or restore a removal.

In the native recovery fixture, a child moves disposable objects into
`dir-0` and `pending` using Darwin's documented exclusive rename,
checks collision refusal, and exits without completing the staged
operation. The parent creates a replacement at the original name,
inspects the preserved slots twice, independently checks their contents,
rejects broad mode bits, checks a real added ACL, and tests a replaced
stage and a link slot. This is deterministic process interruption and
preservation evidence, **not** a proof of power-loss durability,
authentication of a recovery journal, atomic restore, arbitrary
same-user-write protection, or production cleanup. The proof package
still imports no mutation FFI; its new allowlisted symbol is the read-only
`geteuid` identity query. Run the fixture via
`python3 verify_recovery.py "$bin"` on macOS only.
