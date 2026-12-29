# Windows handle guard primitive proof (research only)

This package is NOT the Slay CLI, is not imported by the CLI, and must not be
published or used as a native remover. It tests one narrow Windows x64 fixture
under GitHub-hosted Windows 2022. The executable accepts no arguments.
It creates a new random directory in the ephemeral runner's temporary directory
using FILE_CREATE; it will not open an existing directory at this generated name.
All subsequent object names are fixed single components opened relative to a
verified directory handle. Only its own newly created empty single-link file can
receive the same-handle disposition call. No recursive removal is implemented.

A separate workflow-created read-only junction fixture must expose the junction
itself (mount-point tag and a different full ID from its target) through the same
relative no-follow open. The marker under its target remains untouched.

Before mutation, verify fixed local NTFS, full volume and 128-bit file IDs,
non-reparse directory/file types, and an owner-only protected DACL on both
newly created fixture root and private stage, by querying their retained handles.
The existing occupied marker must survive a no-replace rename attempt,
the successful rename preserves the full ID on the open source handle and at
the relative staged name, and a same-handle disposition marks only the verified
empty, single-link source. Reopen by the staged relative name after closing the
source must report STATUS_OBJECT_NAME_NOT_FOUND. The occupied marker retains
its full ID and original bytes. Any failed or unsupported condition traps; no
path-based fallback or recursive delete exists. The ephemeral runner discards
the remaining fixture at job end.

Sources for the x64 wire structures and flags:
- [NtCreateFile](https://learn.microsoft.com/windows/win32/api/winternl/nf-winternl-ntcreatefile), [OBJECT_ATTRIBUTES](https://learn.microsoft.com/windows/win32/api/ntdef/ns-ntdef-_object_attributes).
- [FILE_ID_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_id_info), [FILE_ATTRIBUTE_TAG_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_attribute_tag_info), [FILE_STANDARD_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_standard_info).
- [NtSetInformationFile](https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntsetinformationfile), [FILE_RENAME_INFORMATION](https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information), [FILE_RENAME_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_rename_info), [FILE_DISPOSITION_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_disposition_info).
- [GetSecurityInfo](https://learn.microsoft.com/windows/win32/api/aclapi/nf-aclapi-getsecurityinfo), [SetSecurityDescriptorControl](https://learn.microsoft.com/windows/win32/api/securitybaseapi/nf-securitybaseapi-setsecuritydescriptorcontrol).
- Blood v0.0.26's own Windows implementation uses the same x64 rename buffer offsets and metadata layouts ([runtime](https://github.com/anomalyco/blood/blob/v0.0.26/std/sys/pal/win/fs/mutate.blood#L629-L744), [types](https://github.com/anomalyco/blood/blob/v0.0.26/std/sys/pal/win/fs.blood)).

Not a recursive-guard proof. Product integration still needs scan-time full ID
and ancestor tracking, non-reparse single-component root walking, exhaustive
handle-relative enumeration under retained parents, same-volume policy, manifest
validation and robust recovery after interruption, hardlink/read-only/locked-file
semantics, and native acceptance across supported filesystems. The test does not
claim protection from adversarial processes with the same token, mounted volume
changes, arbitrary ancestor reparsing, or non-NTFS/network filesystems. Do not
enable a Windows cleanup feature from a green primitive result alone.

The first native attempt (run 52531590097; diagnostic rerun 52531890836)
failed at the free-target Win32 FileRenameInfo call. Both occupied and
unoccupied names returned ERROR_INVALID_PARAMETER (87). All earlier junction,
ACL and identity assertions passed; disposition was never reached and the
junction marker was preserved. This revision exercises NtSetInformationFile
with FileRenameInformation class 10 directly, as the pinned Blood runtime
does, with exactly the same retained source/destination handles, private DACL,
share flags and no-replace buffer; run 52532326007 then returned
STATUS_SHARING_VIOLATION (0xC0000043) at the occupied-target rename. No
disposition ran.

The WDK FILE_RENAME_INFORMATION documentation describes why: the call
performs an internal target directory open requiring write-data access. This
revision tests the documented compatible stage access (traverse, read attributes,
read ACL/owner, synchronize), shared read/write but not delete. The creation
handle is retained continuously; the full ID, non-reparse state and protected
owner-only ACL are confirmed again before mutation. The test additionally
requires a DELETE-capable relative open of the retained stage to fail with
STATUS_SHARING_VIOLATION. Only the private stage's share/write compatibility
changes; source and base share/access remain intact. Other principals remain
excluded by the private DACL; processes using the same token are outside the
trusted-stage threat model. No dropped ancestry, identity, no-replace or
no-follow checks, name-based fallback, or production enablement.

## Recursive extension (separate experimental branch)

The green primitive is recorded at d0356b190a384c0019739a59c5103bc6520426f5.
This branch extends only its independent hosted fixture package. It is not
linked to Slay, has no arbitrary path inputs, and may never be distributed as
the CLI. The disposable Windows 2022 runner owns all created targets and the
outside markers; the separate junction fixture is only opened read-only.

- Retained drive-root / temporary-root / fixture-ancestor handles are opened
  component by component with no-follow, no-delete sharing, and full identities.
  Reopening the attached path must match recorded identities before quarantine
  and before disposition. Root candidates retain scan-time ID and change time.
- Directory enumeration uses the documented FILE_ID_EXTD_DIR_INFO record with
  GetFileInformationByHandleEx classes 20 (restart) and 19 (continue). Each
  raw UTF-16 name is length/alignment/bounds checked. Directory-entry 128-bit
  IDs are compared with fresh retained child handle IDs and volume IDs;
  enumeration is never used as mutation authorization. Depth/count/batch
  limits refuse oversized fixtures. No path-based recursion or fallback.
- Preflight checks a full manifest of ordinary directory/file IDs, attributes,
  change times, lengths and link counts. Target directory is moved by its
  verified open handle to an atomically new protected least-access stage
  without replacing anything. Reopen at the staged name and repeat the
  manifest before mutation. Postorder removal requests DELETE by a relative
  no-follow handle, matches the entry's captured identity, and dispositions
  that exact handle. Verify exact name absence, directory emptiness and total
  matched entry count. The empty stage is intentionally retained; stage
  cleanup is not yet proven.
- Research cases: nested ordinary dirs/files and raw UTF-16 supplementary
  characters; original-name replacement after quarantine; stale scan ID;
  controlled cancellation preserving staged root/marker; locked, hardlinked,
  readonly and junction entries safely refused before quarantine; outside
  sentinel. This is not npkill parity for refused categories.

See [FILE_ID_EXTD_DIR_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_id_extd_dir_info)
and [FILE_INFO_BY_HANDLE_CLASS](https://learn.microsoft.com/windows/win32/api/minwinbase/ne-minwinbase-file_info_by_handle_class).
Windows default bypass-traverse-checking privilege means an owner's private
stage ACL does not necessarily make the *moved descendants* immutable against
other principals with pre-existing access. The fixture descendants are private;
the general production design must not rely on ACL secrecy for correctness.
Explicitly retain and match every traversed handle/manifest identity, handle
share and reparse state and account for interruption/partial disposition.
Unsupported names/filesystems, non-private concurrent actors, mount namespace
changes, hardlink/readonly/reparse deletion behavior and stage cleanup remain
separate production gates. No user-tree cleanup is enabled.

## Leaf name and empty-stage prerequisites (separate experimental branch)

The ordinary recursive fixture is recorded at b3a435fac51a6c91283d72176eb3b157788fd8ab
(native run 52534869911, green). The new fixture creates its own hardlink,
junction, and file/directory symbolic links under a newly created protected
runner scratch root. None of these classifications is enabled in the recursive
remover yet.

The hardlink alias is disposed by its exact full-ID no-follow handle and must
disappear while the separate original link keeps its original ID, payload and
link count decrements from two to one. The junction is created on a verified
empty same-ID directory using [FSCTL_SET_REPARSE_POINT](https://learn.microsoft.com/windows/desktop/api/winioctl/ni-winioctl-fsctl_set_reparse_point)
with the documented [REPARSE_DATA_BUFFER](https://learn.microsoft.com/windows-hardware/drivers/ddi/content/ntifs/ns-ntifs-_reparse_data_buffer)
mount-point buffer targeting the independent self-created fixture directory.
Reopen the junction itself and require its exact mount-point tag and distinct
ID, then dispose only that retained link handle. The target directory ID and
marker ID/payload must be unchanged. File and directory symbolic links created
with [CreateSymbolicLinkW](https://learn.microsoft.com/windows/win32/api/winbase/nf-winbase-createsymboliclinkw)
under the same new fixture are tested similarly; creation unavailable is an
explicit unverified result and fails the research gate.

Empty-stage cleanup tests whether an atomically created private stage can
retain its least-access handle plus DELETE authority from creation, with
unchanged share-read/write and no share-delete. The fixture still requires
deny-delete on a second open, documented native no-replace relative rename,
same-handle source disposition, exact stage attachment/owner/DACL and verified
emptiness. Only then mark the original stage creation handle for disposition.
If adding DELETE authority conflicts with the internal target-directory
rename, stop and preserve the empty stage; do not close/reopen it for removal.
This is a prerequisite test, not a cleanup policy or production enablement.

The corrected native leaf run 52536295745 proved hardlink and all three
known reparse name-only dispositions with intact outside markers. Its original
creation-handle DELETE-stage experiment returned STATUS_SHARING_VIOLATION,
so no stage disposition occurred. The separate private-parent experiment
below only considers an already empty verified stage: retain and verify
parent ID and owner-only protected ACL, capture full stage ID and raw
FILE_BASIC_INFO creation/change times, verify stage ACL/attachment/emptiness,
release the EMPTY lower-access anchor, then reopen by its exact component
relative to retained parent with DELETE and no-write/no-delete sharing.
Recheck all metadata and attachment, then disposition only that exact reopened
handle. Controlled replacement is a required failure. This never authorizes
a nonempty/changed stage; it is not a claim against malicious same-token
processes, privileged or previously granted handles, or arbitrary parent ACLs.
