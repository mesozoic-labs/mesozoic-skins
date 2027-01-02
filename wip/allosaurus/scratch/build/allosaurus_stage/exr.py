"""Reads an uncompressed multi-part .exr as Blender writes it: a dictionary of arrays."""
import struct, numpy as np
def read(path):
    b = open(path, "rb").read(); i, heads = 8, []
    multi = struct.unpack_from("<i", b, 4)[0] & 0x1000
    def text(i): j = b.index(b"\0", i); return b[i:j].decode("latin1"), j + 1
    while b[i]:
        head = {}
        while b[i]:
            name, i = text(i); kind, i = text(i); n, = struct.unpack_from("<i", b, i); head[name] = b[i + 4:i + 4 + n]; i += 4 + n
        i += 1; heads.append(head)
        if not multi: break
    if multi: i += 1
    made, tables = {}, []
    for head in heads:
        c, names, k = head["channels"], [], 0
        while c[k]:
            j = c.index(b"\0", k); names.append((c[k:j].decode(), struct.unpack_from("<i", c, j + 1)[0])); k = j + 17
        x0, y0, x1, y1 = struct.unpack("<4i", head["dataWindow"]); w, h = x1 - x0 + 1, y1 - y0 + 1
        tables.append((names, w, h, y0, np.frombuffer(b, "<u8", h, i))); i += 8 * h
    for names, w, h, y0, at in tables:
        for n, _ in names: made[n] = np.zeros((h, w))
        for o in at:
            p = int(o) + 4 * bool(multi); y, size = struct.unpack_from("<2i", b, p); p += 8
            for n, t in names:
                d = {0: "<u4", 1: "<f2", 2: "<f4"}[t]; made[n][y - y0] = np.frombuffer(b, d, w, p); p += w * np.dtype(d).itemsize
    return made
