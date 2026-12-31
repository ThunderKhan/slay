# Windows exact-name manifest oracle (T013, research only)

The [previous alias probe](https://github.com/ThunderKhan/slay/tree/0294e891d8a21d11e16200f740594ea56587b0bd/tests/windows_stage_policy) proved that several known parent handles contained the same fixed name, `leaf.bin`. It did not discover names. This independent test harness asks a retained directory handle which **immediate** entries it contains. It records exact UTF-16 names and the full NTFS file IDs. No product code or deletion policy changes.

## Native acceptance

The job runs on a disposable GitHub-hosted Windows x64 runner only. It refuses a nonlocal/non-NTFS volume or a reparse ancestor of the test location. A newly created private root gets a protected owner-only DACL at creation. The reader never accepts a path; separate setup and comparison code uses only this generated fixture. Nothing is removed, renamed, or recovered. The hosted runner owns cleanup.

The parser uses the Windows SDK layout of [FILE_ID_EXTD_DIR_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_id_extd_dir_info). [GetFileInformationByHandleEx](https://learn.microsoft.com/windows/win32/api/winbase/nf-winbase-getfileinformationbyhandleex) enumerates with restart and continuation, not a shell glob. The Win32 call does not return a byte count: each page uses a fresh zeroed buffer and all offsets and name lengths are bounded against its capacity. Only ERROR_NO_MORE_FILES completes a census; unsupported classes, malformed data, limits, or reparse entries produce no complete result. A caller must discard the whole failed observation. The parser never strips or normalizes a basename and never treats file ID as a name.

Expected controls: two multi-page observations from the same handle; a nested directory with an unvisited child; long, spaced, composed/decomposed and non-BMP names; two hardlink names with equal IDs; a refusal for a regular-file handle. The independent fixture reads full identities via [FILE_ID_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_id_info), not the enumeration record. The parent ID, all names, attributes, marker contents, and link count are checked.

## Blood consumer

The independent Blood research binary takes the single inherited directory handle, not a path. It uses read-only metadata APIs and an optional existing-name-only `NtOpenFile` attachment check. It returns a complete manifest, an explicit `bound` observation, or `refused`, never partial rows. The test compares every exact code unit, full identity, attribute mask, parent identity and continuation count against the Python oracle. A regular-file handle must refuse in both. The observer is not linked into any product binary.

## Relative attachment gate

The optional `--bind` mode compares a previously returned parent ID and complete name/ID/attribute set against a fresh census on the same retained parent. Expected records are opaque comparison values; the probe never opens names supplied by the caller. It opens only the exact UTF-16 components found by the native census using [NtOpenFile](https://learn.microsoft.com/windows/win32/api/winternl/nf-winternl-ntopenfile), with a single-component RootDirectory attachment, no case-insensitive flag, no reparse traversal, read-only access and read sharing only. It compares the full parent volume, file ID, attributes, directory kind, non-pending state and raw ChangeTime with the current enumeration record. It holds each initial child handle together through a second attachment query and a fresh parent census. Every opened child handle is closed. No file contents are read by Blood and there are no mutating APIs in the FFI whitelist.

New fixture controls: the complete 42-name baseline binds, including nested directory entry, two name aliases and Unicode; duplicate expected rows refuse. A serial rename of a generated marker, followed by creation of a separate same-name marker while the original remains preserved, exercises stale expected name and identity refusal. Each fresh baseline binds; both versions remain available for independent payload and ID comparison. The probe also refuses a reparse entry and a parent handle that is itself a reparse object. All markers remain intact. These are serial fixture changes, not races, attacks, or tests on existing user files.

## Boundary

A read-only oracle and isolated Blood observer/attachment checker, not installed product code or an atomic snapshot. Windows does not promise a stable census under concurrent changes. This now verifies immediate exact relative reattachment under one retained private fixture directory. It does not prove recursive and arbitrary-path ancestry ACLs, external alias containment, mutation-handle semantics, privilege and sharing behavior for a complete tree, or durable partial recovery. Those remain independent gates. Windows product removal stays disabled.
