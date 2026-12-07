"""Low-level, read-only parsing of Skyrim SE plugin files (.esm/.esp/.esl)."""
import struct
import zlib

FLAG_MASTER = 0x1
FLAG_LOCALIZED = 0x80
FLAG_LIGHT = 0x200
FLAG_COMPRESSED = 0x40000


class Header:
    def __init__(self, path):
        with open(path, "rb") as f:
            head = f.read(24)
            if head[:4] != b"TES4":
                raise ValueError(f"not a Skyrim plugin: {path}")
            size, self.flags = struct.unpack_from("<II", head, 4)
            data = f.read(size)
        self.masters = [zstr(d) for s, d in subrecords(data) if s == "MAST"]
        self.light = bool(self.flags & FLAG_LIGHT) or path.lower().endswith(".esl")
        self.localized = bool(self.flags & FLAG_LOCALIZED)
        self.header_size = 24 + size


def zstr(d):
    return d.split(b"\0", 1)[0].decode("cp1252", "replace") if d else ""


def subrecords(data):
    """[(sig, bytes)] for a record body, handling XXXX large-size subrecords."""
    out, i, big, n = [], 0, None, len(data)
    while i + 6 <= n:
        sig = data[i:i + 4].decode("latin1")
        size = struct.unpack_from("<H", data, i + 4)[0]
        i += 6
        if sig == "XXXX":
            big = struct.unpack_from("<I", data, i)[0]
            i += size
            continue
        if big is not None:
            size, big = big, None
        out.append((sig, bytes(data[i:i + size])))
        i += size
    return out


def scan(path):
    """Yield (type, fid, flags, offset, edid) for every record in the file, in file order."""
    with open(path, "rb") as f:
        b = f.read()
    mv = memoryview(b)
    i = 24 + struct.unpack_from("<I", b, 4)[0]
    n = len(b)
    while i < n:
        t = b[i:i + 4]
        size = struct.unpack_from("<I", b, i + 4)[0]
        if t == b"GRUP":
            i += 24  # step into the group; its records follow
            continue
        flags, fid = struct.unpack_from("<II", b, i + 8)
        start = i + 24
        if flags & FLAG_COMPRESSED:
            try:
                head = zlib.decompressobj().decompress(mv[start + 4:start + size], 1024)
            except zlib.error:
                head = b""
        else:
            head = mv[start:start + min(size, 1024)]
        edid = None
        if bytes(head[:4]) == b"EDID":
            ln = struct.unpack_from("<H", head, 4)[0]
            edid = zstr(bytes(head[6:6 + ln])) or None
        yield t.decode("latin1"), fid, flags, i, edid
        i = start + size


def walk(path):
    """Yield (type, fid, flags, offset, groups) for every record, where groups is the tuple of enclosing
    (group type, raw 4-byte label) from the top group down. Raises ValueError on a broken group size."""
    with open(path, "rb") as f:
        b = f.read()
    n = len(b)
    stack = []  # (end offset, group type, label)
    i = 24 + struct.unpack_from("<I", b, 4)[0]
    while i < n:
        while stack and i >= stack[-1][0]:
            if i > stack[-1][0]:
                raise ValueError(f"{path}: record at {i:#x} runs past the end of its group")
            stack.pop()
        t = b[i:i + 4]
        size = struct.unpack_from("<I", b, i + 4)[0]
        if t == b"GRUP":
            gtype = struct.unpack_from("<i", b, i + 12)[0]
            if size < 24 or i + size > (stack[-1][0] if stack else n):
                raise ValueError(f"{path}: group at {i:#x} has a bad size {size}")
            stack.append((i + size, gtype, bytes(b[i + 8:i + 12])))
            i += 24
            continue
        flags, fid = struct.unpack_from("<II", b, i + 8)
        if i + 24 + size > (stack[-1][0] if stack else n):
            raise ValueError(f"{path}: record {t!r} {fid:08X} at {i:#x} runs past the end of its group")
        yield t.decode("latin1"), fid, flags, i, tuple((g, lab) for _, g, lab in stack)
        i += 24 + size


def read_record(path, offset):
    """(type, fid, flags, body bytes) of the record at offset, decompressed."""
    with open(path, "rb") as f:
        f.seek(offset)
        head = f.read(24)
        t = head[:4].decode("latin1")
        size, flags, fid = struct.unpack_from("<III", head, 4)
        body = f.read(size)
    if flags & FLAG_COMPRESSED:
        body = zlib.decompress(body[4:])
    return t, fid, flags, body
