# T013 · Darwin directory lease capability evidence

**Decision unchanged: macOS remains scan-only.** This is a supplemental
research result, not deletion acceptance. The existing
[conditional source identity no-go](https://github.com/ThunderKhan/slay/blob/720ff8f9668ac4c7c8050a9ef7b3e59a90721311/docs/evidence/T013-DARWIN-SOURCE-IDENTITY.md)
remains in force.

- Exact research revision:
  [`4409f34baf0096862c3e4cb9c45d9a978e291ca6`](https://github.com/ThunderKhan/slay/tree/4409f34baf0096862c3e4cb9c45d9a978e291ca6/research/darwin_lease),
  based on prior read-only Darwin research `29090b14`. Only research files
  and the dedicated native workflow were added; production Slay was not changed.
- Native [workflow 52957381143](https://github.com/ThunderKhan/slay/actions/runs/52957381143/job/163961578640)
  passed. macOS 15.8.3 (24H241), arm64, SDK 15.5, ordinary unprivileged
  process. The probe compiled with SDK declarations and no numeric
  constants supplied out of band.
- `F_GETLEASE` reported no lease before and after the directory read-lease
  request. `F_SETLEASE(F_RDLCK)` refused with errno 1 (EPERM).
  The freshly generated directory identity, names, bytes and recorded
  metadata, including the outside sentinel, were unchanged. No namespace
  mutation, ACL/flag modification or privilege change was attempted.

This is one native capability observation, not a universal denial claim.
Independently, Apple's [pinned kernel source](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L12734-L12773)
requires a private entitlement for controlling leases, and its
[directory request handler](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_descrip.c#L5126-L5149)
does not permit a write lease on a directory. The
[lease expiry](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L13065-L13099)
and [replacement-lease](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L13104-L13126)
behavior excludes indefinite mandatory custody even for the privileged
mechanism. It cannot condition a rename on the expected approved attachment.
The [research note](https://github.com/ThunderKhan/slay/blob/4409f34baf0096862c3e4cb9c45d9a978e291ca6/research/darwin_lease/README.md)
documents the separate owner-controlled flag, snapshot and coordination limits.

Continue refusing unproved cleanup and keep manual recovery inspection only.
For full original T013 sign-off, a supported atomic source-identity predicate
or equivalent mandatory namespace custody contract must be available and
verified together with containment, ACL, descendant and interruption/recovery
invariants. Explicitly limiting a future release to scan-only macOS would
be a different product contract, not evidence of working native removal.
