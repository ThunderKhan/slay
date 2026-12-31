# Windows exact-name manifest oracle (T013, research only)

The [previous alias probe](https://github.com/ThunderKhan/slay/tree/0294e891d8a21d11e16200f740594ea56587b0bd/tests/windows_stage_policy) proved that several known parent handles contained the same fixed name, `leaf.bin`. It did not discover names. This independent test harness asks a retained directory handle which **immediate** entries it contains. It records exact UTF-16 names and the full NTFS file IDs. No product code or deletion policy changes.

## Native acceptance

The job runs on a disposable GitHub-hosted Windows x64 runner only. It refuses a nonlocal/non-NTFS volume or a reparse ancestor of the test location. A newly created private root gets a protected owner-only DACL at creation. The reader never accepts a path; separate setup and comparison code uses only this generated fixture. Nothing is removed, renamed, or recovered. The hosted runner owns cleanup.

The parser uses the Windows SDK layout of [FILE_ID_EXTD_DIR_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_id_extd_dir_info). [GetFileInformationByHandleEx](https://learn.microsoft.com/windows/win32/api/winbase/nf-winbase-getfileinformationbyhandleex) enumerates with restart and continuation, not a shell glob. The Win32 call does not return a byte count: each page uses a fresh zeroed buffer and all offsets and name lengths are bounded against its capacity. Only ERROR_NO_MORE_FILES completes a census; unsupported classes, malformed data, limits, or reparse entries produce no complete result. A caller must discard the whole failed observation. The parser never strips or normalizes a basename and never treats file ID as a name.

Expected controls: two multi-page observations from the same handle; a nested directory with an unvisited child; long, spaced, composed/decomposed and non-BMP names; two hardlink names with equal IDs; a refusal for a regular-file handle. The independent fixture reads full identities via [FILE_ID_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_id_info), not the enumeration record. The parent ID, all names, attributes, marker contents, and link count are checked.

## Boundary

A read-only Python oracle, not a shipped Blood implementation or atomic snapshot. Windows does not promise a stable census under concurrent changes. This does not prove ancestry ACLs, child reattachment by name, external alias containment, writable-handle exclusion, or durable partial recovery. Complete those independent gates and compare the actual native consumer against this oracle before even considering mutation. Windows product removal stays disabled.
