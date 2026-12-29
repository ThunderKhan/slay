/* Compile-only SDK contract. This contains no filesystem mutation. */
#include <stdint.h>
#include <stddef.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/attr.h>
#include <sys/mount.h>

struct proof_packet {
    uint32_t bytes;
    attribute_set_t returned;
    fsid_t fsid;
};

_Static_assert(sizeof(unsigned long) == 8 && sizeof(size_t) == 8, "LP64 required");
_Static_assert(sizeof(struct attrlist) == 24, "attrlist layout changed");
_Static_assert(offsetof(struct attrlist, commonattr) == 4, "attrlist bitmap offset");
_Static_assert(sizeof(attribute_set_t) == 20, "returned bitmap layout changed");
_Static_assert(sizeof(fsid_t) == 8, "fsid representation changed");
_Static_assert(sizeof(struct proof_packet) == 32 && offsetof(struct proof_packet, fsid) == 24,
               "attribute reply layout changed");
_Static_assert(ATTR_BIT_MAP_COUNT == 5 && ATTR_CMN_FSID == 4 && ATTR_CMN_RETURNED_ATTRS == 0x80000000,
               "attribute bits changed");
_Static_assert(FSOPT_RETURN_REALDEV == 0x200, "physical-volume request flag changed");
_Static_assert(RENAME_EXCL == 4, "no-overwrite rename flag changed");
_Static_assert(AT_SYMLINK_NOFOLLOW == 32 && AT_REMOVEDIR == 128, "no-follow/unlink flags changed");
_Static_assert(O_SYMLINK == 0x00200000 && O_EVTONLY == 0x00008000 && O_NONBLOCK == 4 &&
               O_CLOEXEC == 0x01000000 && O_NOFOLLOW == 0x100, "pin flags changed");
