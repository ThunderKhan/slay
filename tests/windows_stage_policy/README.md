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
