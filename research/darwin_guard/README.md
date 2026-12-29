# Darwin native guard research (not deployable)

This isolated package is a **disposable native experiment**, not Slay's
removal backend. No CLI, adapter, packaging, or main-branch route calls it.
Its executable takes no paths or deletion arguments. Run only through
`verify.py`, which starts it in a fresh temporary directory; all mutable
objects are inside a newly made 0700 child of that directory.

## Kernel contract under investigation

- [Apple's attrlist layout and options](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/attr.h),
  [fgetattrlist documentation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/getattrlist.2),
  and Apple's [statfs_ext wrapper](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/libsyscall/wrappers/statfs_ext.c)
  specify the physical FSID option. Request only `ATTR_CMN_FSID` and
  `ATTR_CMN_RETURNED_ATTRS` via `fgetattrlist(fd,...,FSOPT_RETURN_REALDEV)`.
  Reject an absent bit, malformed fixed packet, zero FSID or a distinct
  physical FSID. Do not trust equality of logical `st_dev` in volume groups.
  Apple's [packing implementation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_attrlist.c)
  gets the real `mnt_vfsstat.f_fsid` when requested. The kernel
  [unique ID allocator](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_subr.c)
  and [nullfs mount implementation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/miscfs/nullfs/null_vfsops.c)
  support the design: nullfs requests its own mount ID rather than reusing
  the underlying mount's ID. Arbitrary remote and third-party filesystems
  have not been established safe by these sources.
- [Darwin rename documentation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/rename.2)
  documents descriptor-relative `renameatx_np(RENAME_EXCL)` refusal when
  a destination exists, on supported filesystems. No fallbacks to
  overwrite or path-following rename. Keep uncertain staged items.
- Pinned Blood 0.0.26 provides descriptor-relative no-follow open, fstatat,
  list_dir, mkdir_at_bytes, unlink_at and stat_birth. Use its Darwin-aware
  AT_* flags and verify the 24/32-byte FFI structs and constants against
  the native SDK with compile-only `sdk_abi.c`. No C cleanup backend.
- Directory descriptors and the root pin remain open across the no-replace
  rename and staged verification. Each nested directory receives a private
  staging slot *before* recursive processing rather than deleting from its
  former user-visible location. A path component must be a single name.
- For controlled fixture leaves, use `O_EVTONLY|O_NONBLOCK|O_CLOEXEC`
  with `O_SYMLINK` for a no-follow-observed link, or `O_NOFOLLOW` for
  a regular file, and verify kind, identity and mount after open.
  The native diagnostic proved combining both final-component flags fails
  with ELOOP, rather than safely opening the link. This
  is **not** a verified general-purpose Linux O_PATH replacement.
  Apple's [open documentation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/open.2)
  explicitly warns an O_EVTONLY fd alone does not prevent unmount. The
  research holds normal directory descriptors as well. Darwin
  [vnode open code](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_vnops.c)
  can invoke VNOP_OPEN, so the effect of a special-file substitution at
  open time is not established side-effect-free. Production must remain
  fail closed until a reviewed safe primitive/contract resolves this.

## Proof and limits

Native tests must establish the expected ABI and actual behavior, not just
a successful cross-target compile. The fixture checks physical APFS
system/data FSID separation and ordinary /Users alias equality with the
physical Data mount; the real cross-volume traversal predicate
refuses the other volume *before* enumeration. It does not mount disks
or mutate either real volume. A live nested mount and nullfs runtime
fixture are not claimed. SDK layout validation and native host tests must
be run on macOS; Linux Blood check and Darwin LLVM IR emission are only
static evidence.

The disposable tree checks successful recursive cleanup after dry-run,
directory-link refusal, preserved outside sentinel, final nested link
handling, no-replace collision, top-level and leaf replacement after
pinning, and ancestor replacement even with the same child object. The
Python harness independently verifies the preserved data and stage slots.
The experiment is bound to its own private root; full absolute
root-to-base scan identity, retaining and revalidating relative ancestor
attachments as close to mutation as possible (open handles pin identity,
not continued attachment at the original path), supported-filesystem policy, privileged/same-
account concurrent mutation, inode reuse across unpinned scan intervals,
leaf-open side effects, interruption recovery and native platform
coverage remain production review gates. In particular, birth time
supplements file identity but is mutable metadata, not an atomic
conditioned unlink guarantee.

Native command:
```sh
cd research/darwin_guard
xcrun clang -std=c11 -D_DARWIN_C_SOURCE -Werror -fsyntax-only sdk_abi.c
blood check
blood build -o "$RUNNER_TEMP/darwin-guard-proof"
python3 verify.py "$RUNNER_TEMP/darwin-guard-proof"
```

Never use the proof as a production deletion command, or interpret a
fixture pass as authorization for arbitrary-path cleanup.
