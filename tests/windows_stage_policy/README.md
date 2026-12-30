# Windows stage owner and DACL predicate (T009/T013)

A retained handle, not a pathname, is the input. The Blood probe only reads
metadata: the object must be a non-reparse directory, not pending deletion,
owned by the process token user, with a present, protected DACL containing
exactly one explicit inheritable full-access ACE for that same SID. Any other
descriptor, unreadable metadata or impersonating thread is refused. The probe
does not import APIs to open names, change security, rename or delete objects.
This is deliberately narrower than deciding whether a user *can* write.

The former native research exercises the positive case using assertions. This
package defines the fail-closed query separately and exercises refusals for an
ordinary inherited ACL, an extra principal, a different mask, missing
inheritance flags, a metadata-only handle, junction, file, and invalid handle.
The child receives only its explicitly inherited read-only handle.
The Windows-specific job creates fresh directories on a GitHub-hosted runner
and never performs recursive cleanup. Its two sentinels must survive.

This is **not** proof that an arbitrary tree or parent is safe to remove.
Security queries are observations, not locks. Prior handles, names reachable
through another parent, parent authority, token privileges, volume kind,
ancestry, identity, staging attachment, sharing and interruption recovery
are independent controls. Do not use a positive result to authorize removal.
Production Windows deletion stays disabled. Exact larger proof and its
limits: [Windows scan identity](../../docs/evidence/WINDOWS_SCAN_IDENTITY.md).

Sources: [GetSecurityInfo](https://learn.microsoft.com/windows/win32/api/aclapi/nf-aclapi-getsecurityinfo),
[OpenThreadToken](https://learn.microsoft.com/windows/win32/api/processthreadsapi/nf-processthreadsapi-openthreadtoken),
[security descriptor control](https://learn.microsoft.com/windows/win32/secauthz/security-descriptor-control).

## Repeated hardlink aliases: a separate read-only manifest check

The optional proof mode takes two to four inherited **parent directory handles**
rather than paths. For this bounded fixture all slots use the exact same
literal UTF-16 basename, `leaf.bin`. `NtOpenFile` cannot create a file. It
opens the existing single component relative to its checked NTFS parent with
no-follow, no shared write/delete, and no write/delete authority. The probe
keeps the opened leaves alive together, distinguishes slots by full parent
identity, and compares full file IDs, volumes, raw change times, sizes,
attributes and link counts. Every original handle and name is checked again
before returning. A duplicate slot or unseen additional name is refused; two
different files with equal payload and link count are not aliases.

Seven native cases cover two nested entries, duplicate/missing entries,
pre-existing write access, distinct files with matching counts, an external
third alias, and an all-three positive control. Only the two in-tree names
belong in that candidate's actual manifest: do not collect external names
to make the count agree. The control is *not* containment proof or authority
to touch that third name. No alias is unlinked, renamed or written by the probe.

Still required for production: real enumeration and exact variable UTF-16 slot
names, held ancestry, private staging and revalidation at every boundary,
metadata changes caused by each legitimate name-only disposition, handling
interruption (never automatically retry), plus race/refusal and native product
tests. A passing predicate is an observation, not removal permission. See
[NtOpenFile](https://learn.microsoft.com/windows/win32/api/winternl/nf-winternl-ntopenfile)
and [FILE_STANDARD_INFO](https://learn.microsoft.com/windows/win32/api/winbase/ns-winbase-file_standard_info).

The first alias run ([52838956336](https://github.com/ThunderKhan/slay/actions/runs/52838956336))
refused duplicate and missing entries, but a metadata-only leaf open did not
exclude a pre-existing writer. The negative fixture was retained. The probe
now requires read-data access for sharing participation; it never reads the
file payload or asks for write/delete. Inaccessible files must refuse.

## Manual recovery after a process exits

An independent, test-only preparer uses the
[pinned guarded-staging research](https://github.com/ThunderKhan/slay/tree/4ad2e79d11cc03c4c47fa9c0bc9a9cd3135171a7/research/windows_guard).
It takes **no arguments**, requires a fresh GitHub-hosted Windows x64 runner,
verifies fixed local NTFS and the retained no-follow temp ancestry, creates an
owner-only random directory without opening existing names, and makes one
ordinary single-link marker in it. It stages its own verified candidate with
the pinned no-replace handle rename. It never calls the research disposition
or recursive removal functions. It creates a different occupant at the old
name, records identities after staging, closes every handle and exits without
restoring or cleaning up. The three marker files stay on the ephemeral runner.

A separate process, compiled without create/write/delete/rename APIs, receives
a read-only parent handle and the receipt. It verifies the parent and stage
identity, private DACL, no-follow pending directory, marker metadata and exact
relative attachments. It reports either **recorded objects present** or
**unverified**, always directing manual inspection. It neither reads document
content nor treats the new occupant as the original. The harness checks two
identical read-only reports, altered receipt fields and the wrong parent, then
verifies the three files' bytes and IDs independently.

The fixture is a controlled exit after the rename, not power-loss durability.
Its trusted test receipt is in memory; no durable journal or full arbitrary
tree audit is claimed. It cannot restore, finish or authorize a removal. The
stage and three fixed names belong only to a generated fixture. Never point
this experiment at an existing user's recovery directory.
