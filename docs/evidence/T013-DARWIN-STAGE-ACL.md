# T013 · Darwin recovery ACL check

**Verdict for this bounded check: PASS. Project verdict: T013 remains open.**

The [macOS 15 job](https://github.com/ThunderKhan/slay/actions/runs/52907992991/job/163798339911)
ran against [`ab381e1`](https://github.com/ThunderKhan/slay/commit/ab381e1049a6dbb35c3e4c925f67ed71c16ea2eb).
It compiled the SDK layout assertions and ran four decoder tests plus one
native test on a new temporary directory. A separate Linux run passed the
four synthetic decoder tests; it is not macOS evidence.

| Observation | Native result |
| --- | --- |
| Fetch ACL on invalid fd | Unavailable, not empty |
| Directory after removing its fixture ACL | Unavailable, not an affirmative claim of no ACL |
| Same held directory, mode `0700`, explicit ACE installed | Entries present; independently confirmed by `acl_get_fd_np` and `acl_get_entry` |
| Remove fixture ACE and re-query same descriptor | Returned to original unavailable state |
| Sibling sentinel | Contents unchanged |

The parser distinguishes explicit empty and explicit no-ACL records **in synthetic
fixtures**; the native ordinary-directory result above was neither one. Neither
this read-only result nor mode bits prove protection from another same-user
writer. No production code, automatic recovery, deletion, release, or merge to
main was exercised or authorized by this research. See the [procedure and
Apple references](../../research/darwin_stage_acl/README.md).
