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

#include <sys/stat.h>
#include <time.h>
struct __attribute__((packed, aligned(4))) proof_name_packet {
    uint32_t bytes;
    attribute_set_t returned;
    fsid_t fsid;
    fsobj_type_t kind;
    struct timespec birth;
    struct timespec change;
    uint64_t file_id;
};
_Static_assert(sizeof(struct proof_name_packet) == 76 &&
               offsetof(struct proof_name_packet, kind) == 32 &&
               offsetof(struct proof_name_packet, birth) == 36 &&
               offsetof(struct proof_name_packet, change) == 52 &&
               offsetof(struct proof_name_packet, file_id) == 68 &&
               sizeof(mode_t)==2 && sizeof(struct timespec)==16,
               "metadata-only name attribute packet ABI changed");
_Static_assert(ATTR_CMN_FILEID==0x02000000 && ATTR_CMN_OBJTYPE==8 &&
               ATTR_CMN_CRTIME==0x200 && ATTR_CMN_CHGTIME==0x800 &&
               FSOPT_NOFOLLOW==1,
               "metadata-only attribute masks changed");

_Static_assert(FSOPT_REPORT_FULLSIZE == 4 && ATTR_CMN_EXTENDED_SECURITY == 0x00400000,
               "extended security query changed");
_Static_assert(sizeof(attrreference_t) == 8 && offsetof(attrreference_t, attr_length) == 4,
               "security reference layout changed");
_Static_assert(sizeof(uid_t) == 4 && RENAME_EXCL == 4, "fixture types or flags changed");
