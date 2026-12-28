"""Resample the evidence's head cuts to feature lines: roof, crest edge, side, lip, jaw edge, throat (mm, head frame)."""
import json, os
import numpy as np
S = os.environ["S"]
h = json.load(open(S + "/evidence/allosaurus/evidence.json"))["recommendation"]["head"]
U = {float(k): np.array(v, float) for k, v in h["sections_skin_upper"].items()}
L = {float(k): np.array(v, float) for k, v in h["sections_skin_lower_jaw"].items()}
horn = np.array(h["crest"]["outline_with_horn_xz"], float)[::-1]
edge_y = np.array(sorted([float(k), v] for k, v in h["crest"]["outer_edge_y"].items()))
lipline = np.array(h["lips"]["line_mouth_shut_xz"], float)[::-1]
# roof edge (y, z) that runs from the snout to the neck; the crest part comes from its own outline
EDGE = {656: (3, 108), 650: (9, 123), 640: (15, 161), 625: (12, 195), 605: (13, 219), 585: (18, 231), 565: (22, 241), 540: (24, 255),
        515: (24, 268), 490: (26, 276), 460: (31, 285), 430: (44, 291), 400: (56, 292), 370: (63, 294), 340: (67, 299),
        160: (90, 299), 140: (110, 307), 115: (118, 309), 90: (118, 307), 65: (114, 303), 40: (113, 301), 10: (108, 294), -45: (103, 288)}
RF = (.54, .78, .91)
SF = (.06, .2, .36, .53, .7, .86)
JF = (.3, .62, .92)

def polyline_z(p, y):  # height of the roof at y (first crossing from the midline)
    for a, b in zip(p[:-1], p[1:]):
        if a[0] <= y <= b[0] and b[0] > a[0]:
            return a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0])
    return p[-1][1]

def polyline_y(p, z, start=0):  # outermost y at height z on the side
    best = None
    for a, b in zip(p[:-1], p[1:]):
        lo, hi = sorted((a[1], b[1]))
        if lo <= z <= hi and hi > lo:
            y = a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])
            best = y if best is None else max(best, y)
    return best

def edge(x):
    if x in EDGE: return EDGE[x]
    if 166 <= x <= 342:
        return float(np.interp(x, edge_y[:, 0], edge_y[:, 1])), float(np.interp(x, horn[:, 0], horn[:, 1]))
    ks = sorted(EDGE); return tuple(np.interp(x, ks, [EDGE[k][i] for k in ks]) for i in (0, 1))

def at(x):
    """One cut at a table place or between two."""
    ks = np.array(sorted(U))
    if x in U: return feature(x, U[x], *edge(x))
    b = ks[np.searchsorted(ks, x)]; a = ks[np.searchsorted(ks, x) - 1]
    t = (x - a) / (b - a)
    fa, fb = feature(a, U[a], *edge(a)), feature(b, U[b], *edge(b))
    f = [p + (q - p) * t for p, q in zip(fa, fb)]
    f[1], f[5] = edge(x)
    f[4] = f[3] + (f[5] - f[3]) * .72
    return f

def feature(x, p, ye, ze):
    zl = p[-1][1]; yl = p[-1][0]
    roof = [polyline_z(p, r * ye) for r in RF]
    side = []
    for f in SF:
        z = ze + (zl - ze) * f
        q = p[1:]
        y = polyline_y(q, z)
        side.append(y if y is not None else ye)
    return [p[0][1], ye, *roof, ze, *side, yl, zl]

def jaw(x):
    ks = np.array(sorted(L)); x = min(x, 648)
    def f(k):
        p = L[k]
        zl, zb = p[0][1], min(q[1] for q in p[:-1])
        ys = [polyline_y(p, zl + (zb - zl) * g) for g in JF]
        i = int(np.argmin(p[:-1, 1]))
        return [*ys, p[i][0], zb, p[-1][1]]
    if x in L: return f(x)
    b = ks[np.searchsorted(ks, x)]; a = ks[np.searchsorted(ks, x) - 1]; t = (x - a) / (b - a)
    return [m + (n - m) * t for m, n in zip(f(a), f(b))]

if __name__ == "__main__":
    print("#  x  z0  yE  z1  z2  z3  zE |  s1  s2  s3  s4  s5  s6 | yl  zl | j1 j2 j3 j4 z4 zm")
    for x in (656, 650, 640, 625, 605, 585, 565, 540, 515, 490, 460, 430, 400, 370, 340, 318, 297, 278, 260, 243, 228, 214, 200, 188, 177, 169, 160, 140, 115, 90, 65, 40, 10, -45):
        a = at(float(x)); j = jaw(float(x))
        print("(" + ", ".join(f"{v:.0f}" for v in [x, *a, *j]) + "),")
