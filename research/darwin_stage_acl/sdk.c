/* Compile-only SDK contract for the research decoder; no application linkage. */
#include <stddef.h>
#include <sys/types.h>
#include <sys/attr.h>
#include <sys/acl.h>
#include <sys/kauth.h>

_Static_assert(sizeof(struct attrlist) == 24 && ATTR_BIT_MAP_COUNT == 5, "request ABI");
_Static_assert(sizeof(attribute_set_t) == 20 && sizeof(attrreference_t) == 8, "reply ABI");
_Static_assert(ATTR_CMN_RETURNED_ATTRS == 0x80000000 && ATTR_CMN_EXTENDED_SECURITY == 0x00400000 && FSOPT_REPORT_FULLSIZE == 4, "request constants");
_Static_assert(KAUTH_FILESEC_MAGIC == 0x012cc16d && KAUTH_FILESEC_NOACL == 0xffffffffu, "ACL markers");
_Static_assert(offsetof(struct kauth_filesec, fsec_magic) == 0 && offsetof(struct kauth_filesec, fsec_entrycount) == 36 && offsetof(struct kauth_filesec, fsec_flags) == 40 && offsetof(struct kauth_filesec, fsec_ace) == 44, "security packet ABI");
_Static_assert(sizeof(struct kauth_ace) == 24 && KAUTH_ACL_MAX_ENTRIES == 128, "ACE geometry");
_Static_assert(ACL_TYPE_EXTENDED == 0x100 && ACL_FIRST_ENTRY == 0, "independent libc oracle");
