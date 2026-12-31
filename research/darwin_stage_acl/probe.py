"""Read-only, fd-only Darwin ACL evidence; nothing here grants mutation."""
import ctypes as C
import struct

RETURNED = 0x80000000
SECURITY = 0x00400000
MAGIC = 0x012CC16D
NOACL = 0xFFFFFFFF
MAX_ACE = 128
CAPACITY = 32 + 44 + 24 * MAX_ACE


def decode(buf):
    """Decode only the single-attribute, native-endian request below."""
    unknown = "unavailable"
    if len(buf) < 32:
        return unknown
    size, common, vol, directory, file, fork, offset, length = struct.unpack_from("=6IiI", buf)
    if (common != RETURNED | SECURITY or any((vol, directory, file, fork))
            or not 32 <= size <= min(len(buf), CAPACITY)):
        return unknown
    # We requested a single variable attribute. Any gap, alias, negative
    # displacement, trailing bytes or truncation is outside this contract.
    if offset != 8 or length < 44 or size != 32 + length:
        return unknown
    magic, = struct.unpack_from("=I", buf, 32)
    count, flags = struct.unpack_from("=II", buf, 32 + 36)
    if magic != MAGIC:
        return unknown
    if count == NOACL or count == 0:
        if length != 44 or flags:
            return unknown
        return "explicit-no-acl" if count == NOACL else "explicit-empty-acl"
    if count > MAX_ACE or length != 44 + count * 24:
        return unknown
    # Positive observation only; refuse every ACE without trying to model
    # effective rights, ownership, inheritance, or same-UID interference.
    return "entries-present"


class AttrList(C.Structure):
    _fields_ = [("bitmapcount", C.c_uint16), ("reserved", C.c_uint16),
                ("common", C.c_uint32), ("vol", C.c_uint32),
                ("directory", C.c_uint32), ("file", C.c_uint32), ("fork", C.c_uint32)]


def read_fd(fd):
    attr = AttrList(5, 0, RETURNED | SECURITY, 0, 0, 0, 0)
    buffer = C.create_string_buffer(CAPACITY)
    getter = C.CDLL(None, use_errno=True).fgetattrlist
    getter.argtypes = [C.c_int, C.POINTER(AttrList), C.c_void_p, C.c_size_t, C.c_ulong]
    getter.restype = C.c_int
    if getter(fd, C.byref(attr), buffer, len(buffer), 4) != 0:
        return "unavailable"
    return decode(buffer.raw)
