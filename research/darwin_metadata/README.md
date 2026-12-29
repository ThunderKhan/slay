# Darwin metadata-only removal research (not deployable)

This is a second **fixture-only** experiment, distinct from the first green
`research/native-darwin-guard` proof. It eliminates event/file descriptor
opens for leaves, but it does **not** establish a safe arbitrary-tree
production deletion backend. Neither experiment is reachable from Slay.

The executable creates its own randomly named 0700 subtree inside a fresh
temporary working directory. The Python runner launches only this proof,
without path arguments, and independently asserts its final fixture state.
Only a local synthetic FIFO is created; no device or untrusted path is
opened, and no operating-system or user files are deleted.

## Metadata-only contract

- Pinned Blood's raw `DirCursor` enumerates all non-dot raw entries; unlike
  `list_dir`, the strict conversion does not silently omit invalid UTF-8.
  Unsupported components cause refusal before staging during preflight.
  Purge also repeats strict enumeration. Linux has a separate native red
  and green invalid-byte regression. A new malformed name introduced
  *after* preflight can still result in interrupted staged cleanup.

- [Apple's getattrlist API](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/getattrlist.2)
  and [attrlist options and ABI](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/attr.h)
  document descriptor-relative `getattrlistat`. A validated single
  component, `FSOPT_NOFOLLOW | FSOPT_RETURN_REALDEV`, and the returned
  attributes bitmap provide a no-final-link-follow observation of the
  named object's physical FSID, type, 64-bit file ID and timestamps.
  Compile-only SDK checks assert the packed 76-byte reply layout and
  flag values. Reject any missing/zero/uncertain identity. A separate
  directory FD query establishes the actual physical mount.
  [XNU implementation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_attrlist.c)
  looks up the vnode without a final follow for FSOPT_NOFOLLOW rather than
  opening a leaf. A named object of unsupported kind is refused.

- The experiment compares exact kind, physical FSID, 64-bit object ID and
  birth time between preflight, fresh named metadata, and the private
  quarantined slot. Ordinary-file and symbolic-link observations never
  use `O_EVTONLY`, `O_SYMLINK` or `openat` on the leaf. The directory
  descriptor is opened no-follow, checked, held and rechecked. The
  documented `renameatx_np(RENAME_EXCL)` never overwrites the stage slot.
  Mismatch after moving a leaf attempts an equally exclusive restoration
  to the original retained parent/name. If a newer entry exists or
  restoration is uncertain, the moved object remains in the stage.
  Only a matched private slot reaches unlink. As with Linux T009, this
  model requires trusted private staging; it cannot protect against a
  process with the same privileges intentionally modifying that stage.

## Why product enablement is blocked

Metadata-only observation avoids opening a raced-in special file but
does not **pin the original object**. An unpinned inode can in principle
be deleted and its identity reused between checks. Creation/change times
are metadata, not a kernel allocation generation guarantee. The public
[APFS specification](https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf)
describes the next file-system object identifier but does not state a
supported user-facing lifetime nonreuse guarantee; snapshot rollback
further makes assumptions about old identifiers hazardous. Apple's
[stat manual](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/stat.2)
limits `st_gen` to superuser access. `ATTR_CMN_GEN_COUNT` tracks data
writes and can be invalid, not object allocation generation. Persistent
object IDs mean stability across mounting, not proof against identity
reuse after deletion.
[Apple DTS's CoreOS engineer](https://developer.apple.com/forums/thread/850377)
also explains that supported link/rename APIs operate on names and
detecting substituted identity afterwards is not a guarantee against
source substitution; arbitrary same-user writability prevents such a
guarantee. XNU's [openbyid_np implementation](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_syscalls.c)
requires privileged access, resolves a path and is not a general
unprivileged descriptor-relative conditional mutation primitive.

The ordinary substitution tests cannot establish nonreuse or adversarial
same-user safety. The retained fixture base descriptor is not a
production scan-to-absolute-root chain; relative parent attachment can
change after the last check. Actual mounted root/Data segregation and
the /Users alias are exercised read-only, but live nested mounts, nullfs,
non-APFS/remote providers, cancellation, robust stage-path recovery
reporting, arbitrary-length paths and complete raw filename compatibility
remain open. No production dispatch may be enabled on this evidence.

## Narrow upstream capabilities needed

1. A supported unprivileged, descriptor-relative metadata-only leaf pin
   that atomically binds to the observed object, never follows the final
   link, cannot execute a special-file open operation, and holds the real
   mount identity. Expose this through Blood as a linear handle with a
   checked stable generation/full identity.
2. A conditional no-replace quarantine/rename or unlink that binds the
   source name to that expected object identity/generation (or a documented
   supported alternative with equivalent kernel-enforced semantics), not
   an unchecked path between observations. Include actual mount and
   ancestor-beneath/attachment policy, explicit mismatch vs absence errors
   and a non-overwriting restoration contract.
3. Keep raw-name enumeration and exact bytes available throughout Slay
   before any mutation, including a reviewed strategy for paths that
   cannot be faithfully displayed or represented. Do not elevate
   privileges or bypass filesystem protections as a workaround.

## Native proof

```sh
cd research/darwin_metadata
xcrun clang -std=c11 -D_DARWIN_C_SOURCE -Werror -fsyntax-only sdk_abi.c
blood check
blood build -o "$RUNNER_TEMP/darwin-metadata-proof"
python3 verify.py "$RUNNER_TEMP/darwin-metadata-proof"
```

The fixture checks normal recursive removal with a nested link and two
hardlink aliases, dry run, mount gate and alias, 180 Unicode names over
multiple raw chunks, prior top-level/ancestor replacement and exclusive
stage collision, FIFO substitution restored without open/unlink, recovery
collision preserving both objects, and refusal of FIFO or unsupported
raw names during preflight. A Linux static or native macOS fixture pass
does not authorize production.
