# T013 · Darwin source identity and scan-only boundary

**Decision: no-go for arbitrary-tree macOS removal.** The supported APIs reviewed
do not provide the required kernel-enforced predicate: mutate this entry only
if it still names the approved object associated with the held descriptor.
This conclusion is scoped to these documented APIs; it is not a proof that no
future filesystem API can provide the capability.

## Supported constraints

Primary sources are Apple's published XNU revision
[`f6217f89`](https://github.com/apple-oss-distributions/xnu/tree/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea).

| API / constraint | What it establishes; what remains missing |
| --- | --- |
| [`renameatx_np`](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/rename.2#L50-L153) | Directory descriptors anchor path resolution. Exclusive rename refuses an occupied **destination**. Swap, no-symlink and beneath-directory options constrain the operation but do not compare the source against a held object or identity token. |
| [`unlinkat`](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/unlink.2#L50-L114) | Acts on the directory entry located by a parent FD and path. Directory-kind, no-symlink and beneath flags do not bind the source entry to an approved inode. The busy-file refusal flag does not grant deletion of an approved held descriptor. |
| [`AT_FDONLY`](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/fcntl.h#L203-L217) | Specifically documented in the header for `fstatat`, not descriptor-authorized unlink or rename. |
| [`flock`](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/flock.2#L49-L75) | Cooperative advisory locking; cannot establish exclusive namespace authority against a same-user process that doesn't cooperate. |
| [`fsgetpath`](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/fsgetpath.2#L29-L67), [system call signatures](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/syscalls.master) | An object ID can be used to obtain a path; that is an observation, not a conditional namespace mutation. The guarded descriptor calls in this revision address descriptor operations rather than conditional source rename/unlink. |

See also the [prior metadata-only research](https://github.com/ThunderKhan/slay/tree/c32feb66ee26850bcb7f884ee743f6752cc7e1f3/research/darwin_metadata)
and [Apple DTS response](https://developer.apple.com/forums/thread/850377).
Do not depend on undocumented flags or elevate privileges as a workaround.
Separately, the [native ACL check](https://github.com/ThunderKhan/slay/actions/runs/52907992991)
established that observed mode 0700 alone does not certify access exclusivity.

## Product consequence and acceptance

The exact combined baseline `f31fe510510005433c55981ce224745cbd90d8db` has
[passing native CI](https://github.com/ThunderKhan/slay/actions/runs/52909147252)
and [passing installed-product rehearsal](https://github.com/ThunderKhan/slay/actions/runs/52909147259).
The previous TUI nevertheless presents a removal review on an unsupported host
before reporting failure. The corrective interaction keeps the approved artwork
and layout, but answers a removal request immediately in the existing status
row. No confirmation can be created by the request on a scan-only platform.
It preserves the selection's existing submit/clear behavior and does not
change the native removal guard.

- macOS and Windows: show actual discoveries, support inspection/filtering,
  and report `Could not remove: scan-only on this platform` for a removal
  request (including preview). No automatic quarantine, deletion, restoration,
  success estimate masquerading as a removal outcome, or alternate shell
  deletion route.
- Linux: preserve the displayed confirmation and existing authorization gate.
- Machine output and adapter: retain their established failure semantics for
  unsupported removal requests. Never publish bytes as freed.
- Native fixture acceptance: macOS PTY requests a single removal without
  confirmation; Windows console's refusal fixture submits a marked selection
  without confirmation; both must show unsupported capability, retain
  sentinels, and restore the terminal normally. Existing Linux confirmation
  and native JSON/NDJSON refusal checks must continue to pass.

The release remains blocked on macOS native guarded deletion. Reopen this gate
only when a supported primitive or equivalent kernel-enforced namespace custody
contract is available, with independent native acceptance and recovery review.
The new UI is honest about this restriction; it is not a parity claim.
