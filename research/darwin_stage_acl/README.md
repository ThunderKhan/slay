# T013 research: distinguish a returned macOS ACL from missing metadata

A recovery directory owned by the current user can have mode `0700` **and still
have an access-control entry (ACE)**. The [prior native experiment](https://github.com/ThunderKhan/slay/tree/29090b14c361bfd730b67068cfbdd4938a6debd8/research/darwin_identity)
verified that the kernel returned security metadata, but labeled the payload
`returned_unreviewed`. This research-only oracle reads a held directory
descriptor and classifies the returned evidence. It takes no candidate path,
opens no child, changes no file and is not linked to Slay.

| Result | What the observation establishes |
| --- | --- |
| `entries-present` | The returned packet has one or more complete ACE records. Treat the directory as unsuitable for automatic recovery; do not try to evaluate whether a particular entry grants access. |
| `explicit-no-acl` | A complete record contains the no-ACL marker and zero flags. |
| `explicit-empty-acl` | A complete record contains a zero entry count and zero flags. This is **not** the no-ACL marker. |
| `unavailable` | The call failed, the security attribute was not returned, or the packet did not match the bounded ABI. No absence can be inferred. |

**None of these results authorizes a rename, restore or deletion.** An empty
result cannot establish exclusive ownership by this process, and a matching
descriptor cannot make a later name-based operation conditional on source
identity. The acceptance gate for a safe macOS remover remains open.

## Why not trust an empty buffer or mode bits?

Apple's [getattrlist manual](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/getattrlist.2) documents returned attributes and variable-length records.
[XNU's packer](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/vfs/vfs_attrlist.c#L2051-L2065)
sets the returned security bit only when the filesystem supplies the ACL.
The [security ABI](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/kauth.h#L621-L706) distinguishes the all-ones
count marker from an empty ACL. The oracle checks the exact returned mask,
size, relative pointer, record magic and entry geometry; unsupported layouts
fail closed. It does not request synthesized attributes, label unsupported
filesystems safe, publish directory identifiers, or interpret ACE contents.

## Reproduce

Run from this directory. The portable tests check synthetic packets only:

```sh
python3 -B -m unittest -v verify.Decoder
```

On a real macOS host, additionally compile against the installed SDK and
run the native fixture. It uses a fresh temporary directory, a held
directory descriptor, and a sibling sentinel. Only the
fixture directory's ACL is changed. An independent libc
[`acl_get_fd_np`](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/posix1e/acl_get_fd.3)
read must observe the explicit fixture ACE while the mode bits read `0700`. A missing ACE, changed sentinel or
unexpected native result fails the job.

```sh
xcrun clang -std=c11 -D_DARWIN_C_SOURCE -Werror -fsyntax-only sdk.c
python3 -B -m unittest -v verify.Decoder verify.Native
```

The dedicated workflow runs these checks on a disposable macOS runner. The
four portable tests passing does not constitute native acceptance; consult
the workflow on the exact research revision for its result.
