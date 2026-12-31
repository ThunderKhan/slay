"""Read-only, bounded Win32 enumeration oracle. Not part of Slay's runtime.

Takes an already-open directory HANDLE. Never accepts paths, opens entries,
follows links, creates files, or grants removal authority. Raw names are kept
as exact UTF-16 byte strings; a file ID is opaque, not an integer pathname.
"""
import ctypes as c
import struct

PAGE_SIZE = 1024
MAX_PAGES = 256
MAX_NAMES = 512
# FILE_ID_EXTD_DIR_INFO, fixed offsets in the Windows SDK.
HEADER = 88
RESTART, CONTINUE = 20, 19
NO_MORE_FILES = 18
DOT = {b".\x00", b".\x00.\x00"}


class Incomplete(ValueError):
    """No complete observation is available; discard any accumulated names."""


def entries(page):
    offset = 0
    while True:
        if len(page) - offset < HEADER:
            raise Incomplete("short record")
        step = struct.unpack_from("<I", page, offset)[0]
        attrs, size, _, tag = struct.unpack_from("<4I", page, offset + 56)
        end = offset + step if step else len(page)
        if (step and (step % 8 or step < HEADER or end > len(page) - HEADER)):
            raise Incomplete("invalid offset")
        if size == 0 or size % 2 or size > end - offset - HEADER:
            raise Incomplete("invalid UTF-16 length")
        ident = bytes(page[offset + 72:offset + 88])
        name = bytes(page[offset + HEADER:offset + HEADER + size])
        # No case-folding, normalization, UTF-8 round trip, even-byte trimming,
        # or NUL-terminated reads. Only the two actual dot entries are skipped.
        if name not in DOT:
            if ident == bytes(16) or any(code[0] in (0, 47, 58, 92) for code in struct.iter_unpack("<H", name)):
                raise Incomplete("unusable entry")
            if attrs & 0x400 or tag:
                raise Incomplete("reparse entry outside this proof")
            yield name, ident, attrs
        if not step:
            return
        offset = end


def read_directory(native, handle):
    tag = (c.c_uint32 * 2)()
    if not native.info(handle, 9, c.byref(tag), c.sizeof(tag)):
        raise Incomplete("cannot inspect parent attributes")
    if (tag[0] & 0x410) != 0x10 or tag[1]:
        raise Incomplete("parent is not a plain directory")
    parent = c.create_string_buffer(24)
    if not native.info(handle, 18, c.byref(parent), 24) or parent.raw[8:] == bytes(16):
        raise Incomplete("unknown parent identity")
    # A fresh zeroed buffer for every Win32 call, including the unused tail.
    result = {}
    pages = 0
    while pages < MAX_PAGES:
        data = c.create_string_buffer(PAGE_SIZE)
        if not native.info(handle, RESTART if pages == 0 else CONTINUE, c.byref(data), PAGE_SIZE):
            code = c.get_last_error()
            if code == NO_MORE_FILES:
                return parent.raw, result, pages
            raise Incomplete(f"directory query failed ({code})")
        pages += 1
        for name, ident, attrs in entries(data.raw):
            if name in result or len(result) >= MAX_NAMES:
                raise Incomplete("duplicate name or name limit")
            result[name] = (parent.raw[:8] + ident, attrs)
    raise Incomplete("page limit")
