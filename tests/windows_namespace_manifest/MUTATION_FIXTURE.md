# Windows disposable mutation-handle observations (T013 research only)

This branch carries the unchanged native read-only namespace/owner policy observer
from `df5d0a9d4993bef55da2f78c5edee60ca546e29f` on top of the accepted
integrated core `720ff8f9668ac4c7c8050a9ef7b3e59a90721311`. It does not
change the product, authorize a caller path, or enable Windows cleanup. The
research workflow is limited to this draft branch on a disposable hosted Windows
2022 x64 runner, with read-only repository credentials.

## Scope and expected evidence

The test rejects arguments, optimized Python, non-Windows/x64, non-hosted
runners, unknown/reparse temp ancestry, network/nonlocal volumes and non-NTFS.
It creates a new random private root and known directories/files with explicit
current-user protected owner-only DACL descriptors, and first runs the unchanged
native Blood strict selected-directory chain and file census for those fixtures.
The prior native file/ancestry/token results remain separate and do not certify
general authority.

The **fixture-only Python oracle** retains the known root and all three private
directory handles. It opens only existing exact single component fixture names
relative to the appropriate held parent, through
[NtOpenFile](https://learn.microsoft.com/windows/win32/api/winternl/nf-winternl-ntopenfile),
using synchronous no-follow opens. It independently compares the held native file
ID, attributes, live ChangeTime, size, pending state, link count, protected
descriptor, owner and known bytes against its pre-mutation fixture observations.
The name is reattached relative to the retained parent and compared again.
A normal mutation handle requests DELETE plus read/data/security metadata;
its share mode permits read only. Unknown conditions refuse before mutation.

The controlled old-name replacement retains the prior file under a different
name before creating a new distinct identity with identical bytes. The expected
stale ID must refuse, as must an ordinary file linked into the separate outside
fixture directory. A live reader that denies delete sharing must block the
mutation-capable open. Holding the intended mutation handle must also block
a competing delete or data-write open without altering any data.

Only ordinary disposable leaves in the source and stage directories can move.
[NtSetInformationFile](https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntsetinformationfile)
with [FILE_RENAME_INFORMATION](https://learn.microsoft.com/windows-hardware/drivers/ddi/content/ntifs/ns-ntifs-_file_rename_information)
uses the retained destination directory handle and a single generated relative
name. The replacement flag is always false. The vacant destination must stage first, then the occupied staging name must
fail, with the exact original and destination markers left intact. A successful
stage and a successful vacant-name rollback must retain object identity, bytes
and exactly one name link. After a separate successful stage, a newly created
marker occupying the original name must make rollback refuse; the marker and
staged original both remain.

Only after all those checks, one explicitly generated sacrificial ordinary leaf
can be staged, reattached, checked to be single-link and the expected ID and
bytes, and marked with basic
[FILE_DISPOSITION_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_disposition_info)
on that same mutation handle. The handle is immediately closed. Both its old
and staged names must then be absent. No disposition Ex, POSIX replacement,
ignore-readonly, privilege change, recursive deletion, or retry by pathname.
All other file names, bytes, identities, link counts, directory identities, and
preserved outside markers are independently examined after releasing handles.
The hosted runner owns cleanup; the harness leaves the entire remaining
synthetic fixture in place.

## Limits

These tests do not establish a stable namespace or exclusive mutation authority
for a same-user or privileged competitor, arbitrary drive-to-leaf ACL/ancestor
authority, active handles and section mappings, general hardlink or reparse
semantics, directory or recursive tree mutation, or persistent crash recovery.
In particular Microsoft's
[FILE_RENAME_INFORMATION documentation](https://learn.microsoft.com/windows-hardware/drivers/ddi/content/ntifs/ns-ntifs-_file_rename_information)
describes restrictions on renaming directories with open descendants. No result
from one disposable ordinary file is evidence that retaining a whole-tree
manifest and atomically staging its root is possible.

A failed native positive test is a limitation, not a reason to loosen the policy.
Unexpected native errors stop the test, rather than replacing no-overwrite
relative opens with path operations. The fixture is not linked into any product
binary. Windows product cleanup remains disabled; T013 and T014 remain open.

## Initial native result and follow-up

[Run 52957675336](https://github.com/ThunderKhan/slay/actions/runs/52957675336)
at `3e7808baf58314b1359e2d58d572e7169bd6f60c` passed the prior read-only
native observer; the new separate strict chain/file census, stale ID and external
alias refusals and existing deny-delete reader tests passed. Held-handle
competing DELETE and data-write requests refused before the first intended
rename. The Windows `SetFileInformationByHandle(FileRenameInfo)` wrapper
returned error 87 (invalid parameter) for the retained-directory relative and
no-replace occupied-stage attempt. This is a failing mutation gate. Staging,
rollback and disposition were not reached; the fixture code did not retry by
pathname or remove anything.

The follow-up switches only the rename API to the documented native
`NtSetInformationFile(FileRenameInformation)` relative directory form.
All other checks, sharing, exact handles, no-replace flags and failure boundaries
remain unchanged. A native name collision must be observed; any other native
failure still stops the test. [Run 52957912229](https://github.com/ThunderKhan/slay/actions/runs/52957912229)
at `bd4eb594d85ada2b6af705e44ca4238a71ac1275` passed the same prior native
observers and new refusals. The first attempted rename using the documented
native class failed with STATUS_SHARING_VIOLATION (0xc0000043) on the occupied
stage name. No stage, rollback or disposition was reached. It remains unknown
whether the sharing conflict depends on the occupied destination.

The next diagnostic checks a confirmed vacant relative destination before the
occupied name, with precisely the same access/share masks, retained handles,
strict descriptors, identity and no-overwrite policy. Before and after any
native refusal it independently compares all exact directory-handle census
names/object IDs, every known fixture payload and identity, and explicit vacancy
where appropriate. It records failure without attempting an alternate path or
loosening sharing. [Run 52958228906](https://github.com/ThunderKhan/slay/actions/runs/52958228906)
at exact `72e17768e718ee74852518723986aacb03fe7566` passed the prior native
read-only observers, the new strict fixture census, stale identity and
external-link refusals, pre-existing deny-delete reader refusal, and competing
DELETE/data-write refusal on the intended mutation handle. The confirmed vacant
relative stage name still failed with STATUS_SHARING_VIOLATION (0xc0000043).
After that native refusal, the fixture successfully rechecked the complete
directory-handle name/identity inventory, original and outside marker identities
and bytes, exact held source object and confirmed destination vacancy. The gate
reported failure (exit 1), then the hosted runner released the fixture. No
stage, rollback or disposition was reached and no fixture file was deleted.

**NO-GO under this exact retention/share configuration.** The occupied and
vacant native target observations rule out ordinary name collision as the sole
explanation. The Win32 wrapper and direct native API failures cannot be counted
as successful stage/recovery operations. The result does not isolate which
kernel sharing check prevented the operation, nor does it establish the
impossibility of every Windows mutation design. A substantially different
design would need an independent explicit authority argument and new native
tests proving every safety invariant; merely broadening sharing or substituting
a pathname is not an accepted repair. This research is stopped at the bounded
diagnostic, with Windows product removal unchanged and T013/T014 still open.
