# Darwin directory leases: additional T013 no-go evidence

**Decision unchanged: scan-only on macOS.** No production code is involved.
This investigates one new candidate after the earlier
[conditional source identity review](https://github.com/ThunderKhan/slay/blob/720ff8f9668ac4c7c8050a9ef7b3e59a90721311/docs/evidence/T013-DARWIN-SOURCE-IDENTITY.md)
and [read-only identity / recovery research](../darwin_identity/README.md).
A namespace lease would need to prevent any other same-user process changing
the approved attachment until the authorized mutation is complete. A
notification, finite delay or check before a name-based operation does not
satisfy that invariant.

## Official source review

Apple's published XNU revision
[`f6217f89`](https://github.com/apple-oss-distributions/xnu/tree/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea)
contains the named lease constants in
[`fcntl.h`](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/fcntl.h#L376-L379),
although its [fcntl(2) manual](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/fcntl.2)
does not describe them. Header presence alone is not a supported unprivileged
custody contract:

- [Entitlement check](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L12734-L12773)
  requires Apple's private file-leases entitlement;
  [lease acquisition/release](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L12970-L12993)
  rejects an unentitled task. The separate kernel test has that
  [private entitlement](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/tests/file_leases.entitlements).
  Do not request a private entitlement or alter any debug/security setting.
- [Directory limits](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_descrip.c#L5126-L5149):
  local regular files and directories only; a directory write lease is
  explicitly unsupported. This still would not make read leases a namespace lock.
- [Rename path](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_syscalls.c#L9902-L9913)
  breaks leases on both source and destination parents before the rename.
  The kernel [forcibly releases or downgrades expired leases](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L13065-L13099);
  its [wait path](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c#L13104-L13126)
  explicitly permits a previously waiting conflicting directory caller to
  continue if a replacement lease has appeared. Thus even an entitled lease
  cannot establish indefinite, identity-conditioned namespace custody.
  A process may be descheduled; a bounded timer cannot prove the invariant.

Other supported facilities do not supply the missing predicate either:

- [fchflags(2)](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/chflags.2#L50-L102)
  binds a flag modification to a descriptor, not a source entry. User-level
  immutable/append flags can be changed by the owner; system-level equivalents
  are privileged. Relaxing a flag to perform a separate rename reinstates the
  gap. No flags are changed by this research.
- [APFS snapshot API](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/fs_snapshot_create.2#L72-L87)
  requires superuser privileges plus an entitlement, preserves snapshot data
  rather than holding the live name, and does not establish that a live
  deletion will affect the reviewed identity. Reverting an entire volume is
  neither an acceptable recovery policy nor this experiment.
- [Apple File Coordinator programming guide](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/FileSystemProgrammingGuide/FileCoordinators/FileCoordinators.html)
  describes coordination between participants. It does not promise a
  mandatory namespace lock against arbitrary POSIX operations.

Mode 0700 and an absent ACL cannot isolate two processes with the same
effective UID. A successful identity observation, recovery inspection or
exclusive destination rename is not continuous custody of the source.
A privileged helper, new security principal or purpose-built filesystem
would require a new product/threat-model decision and independent
containment and recovery evidence; none is implemented or proposed as a
workaround here.

## Native capability check

```sh
cd research/darwin_lease
xcrun clang -std=c11 -D_DARWIN_C_SOURCE -Wall -Wextra -Werror probe.c -o "$RUNNER_TEMP/slay-lease-probe"
python3 verify.py "$RUNNER_TEMP/slay-lease-probe"
```

The native-only C probe uses SDK declarations if available (no invented numeric
constant or undocumented workaround). Python creates a private temporary
directory, a candidate marker and an outside sentinel; it supplies only an
inherited directory descriptor. An unprivileged read-lease request is
observed, along with lease status if the kernel allows querying it. A denial
or missing SDK capability is reported precisely; an unexpected grant is
released and fails the experiment. The fixture verifies complete names,
bytes, identity and relevant metadata before and after the probe. No
namespace operation or ACL/flag change is attempted by the probe. Only
normal disposal of the freshly generated test fixture happens afterward.

A pass means the concrete native observation and sentinel check passed. It
does not establish that all macOS versions refuse the same request, that all
SDKs expose these macros, or that lease duration is a safety guarantee.
Record the actual runner, SDK, return/error and exact revision; the
source-level exclusion above stands independently of that observation.

## Acceptance consequence

T013 remains open for full native macOS removal. Keep discovery, explicit
scan-only refusal and manual recovery inspection. A complete no-go evidence
record is not release approval for the original all-host parity contract.
Only reconsider when a supported atomic source-identity predicate or a
genuinely equivalent mandatory custody contract is available and tested
under the approved platform, ACL, mutation and recovery boundaries.
