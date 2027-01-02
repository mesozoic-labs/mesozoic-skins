"""drawn.py: a simple skeleton out of the evidence's tables (mm), to draw it inside the body. bones() returns {name: (v, f, color)}."""
import json
from pathlib import Path
import numpy as np
import tables as T
import evidence_table as E

R, H = T.R, T.H
J = {k: 1000 * np.array(p, float) for k, p in R["joints"]["points"].items()}
BONE = (0.80, 0.74, 0.60)


def tube(points, radii, wide=None, side=(0, 1, 0), n=10):
    """A closed tube through the points. radii across, wide the half axis along side."""
    p = np.array(points, float); r = np.broadcast_to(np.asarray(radii, float), len(p)); w = r if wide is None else np.broadcast_to(np.asarray(wide, float), len(p))
    way = np.gradient(p, axis=0); way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    a = np.array(side, float) - (way @ np.array(side, float))[:, None] * way
    bad = np.linalg.norm(a, axis=1) < 0.05
    a[bad] = np.cross(way[bad], (1, 0, 0))
    a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(way, a)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = p[:, None] + w[:, None, None] * np.cos(t)[None, :, None] * a[:, None] + r[:, None, None] * np.sin(t)[None, :, None] * b[:, None]
    m = len(p); v = np.vstack([v.reshape(-1, 3), p[0], p[-1]])
    f = []
    for i in range(m - 1):
        for k in range(n):
            q = (k + 1) % n
            f += [(i * n + k, i * n + q, (i + 1) * n + q), (i * n + k, (i + 1) * n + q, (i + 1) * n + k)]
    for k in range(n):
        q = (k + 1) % n
        f += [(m * n, q, k), (m * n + 1, (m - 1) * n + k, (m - 1) * n + q)]
    return v, np.array(f)


def plate(rows, thick):
    """A thin plate whose outline is x, y, z; triangles by ear cutting in the side view."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    p = np.array(rows, float); n = len(p)
    tri = np.array(tessellate_polygon([[Vector((a[0], a[2], 0)) for a in p]]))
    v = np.vstack([p + (0, thick / 2, 0), p - (0, thick / 2, 0)])
    rim = [q for i in range(n) for k in [(i + 1) % n] for q in ((i, k, n + k), (i, n + k, n + i))]
    return v, np.vstack([tri, tri[:, ::-1] + n, rim])


def joined(parts):
    v, f, at = [], [], 0
    for a, b in parts:
        v.append(a); f.append(np.asarray(b) + at); at += len(a)
    return np.vstack(v), np.vstack(f)


def both(parts):
    return parts + [(v * (1, -1, 1), f[:, ::-1]) for v, f in parts]


def rod(a, b, ends, middle, bow=(0, 0, 0)):
    """A long bone: thick ends, slim shaft, bowed by so many mm in its middle."""
    t = np.array([0, 0.06, 0.16, 0.35, 0.5, 0.65, 0.84, 0.94, 1.0])
    line = a + t[:, None] * (b - a) + (np.sin(np.pi * t)[:, None] * np.array(bow, float))
    k = np.array([0.55, 1, 0.72, 0, 0, 0, 0.72, 1, 0.55])
    e = np.where(t < 0.5, ends[0], ends[1])
    return tube(line, np.where(k > 0, k * e, middle))


def limb_bones():
    out = []
    hip, knee, ankle = J["hip_L"], J["knee_L"], J["ankle_L"]
    out.append(tube([hip - (0, 20, 0), hip + (0, 25, 4), (0, 215, 1718), (-6, 240, 1690)], [44, 40, 42, 30]))
    out.append(tube([(-10, 236, 1712), (20, 236, 1640), (70, 236, 1540), (130, 232, 1420), (190, 222, 1300), (240, 208, 1190), (268, 196, 1130), (282, 192, 1099)], [26, 36, 34, 32, 33, 40, 54, 44]))
    out.append(rod(knee + (0, -12, -10), ankle + (0, -8, 12), (62, 46), 27, (18, 0, 0)))
    out.append(tube([(262, 268, 1039), (190, 250, 900), (90, 232, 680), (0, 222, 470)], [22, 13, 10, 13]))
    for toe, off in (("II", -34), ("III", 0), ("IV", 32)):
        base = J[f"toe_{toe}_base_L"]
        out.append(rod(ankle + (4, off, 6), base, (24, 28), 17 if toe != "III" else 14))
        names = [f"toe_{toe}_base_L"] + [f"toe_{toe}_joint_{i}_L" for i in (1, 2, 3) if f"toe_{toe}_joint_{i}_L" in J] + [f"toe_{toe}_claw_joint_L"]
        for a, b in zip(names[:-1], names[1:]):
            out.append(rod(J[a], J[b], (20, 17), 13))
        out.append(tube([J[names[-1]], 0.55 * J[names[-1]] + 0.45 * J[f"toe_{toe}_claw_tip_bone_L"] + (0, 0, 9), J[f"toe_{toe}_claw_tip_bone_L"]], [17, 12, 2]))
    out.append(rod(J["toe_I_base_L"], J["toe_I_claw_joint_L"], (10, 9), 6)); out.append(tube([J["toe_I_claw_joint_L"], J["toe_I_claw_tip_bone_L"]], [9, 2]))
    s, e, w = J["shoulder_L"], J["elbow_L"], J["wrist_L"]
    out.append(rod(s, e, (42, 36), 21)); out.append(rod(e + (0, -14, 0), w + (0, -8, 0), (24, 18), 12)); out.append(tube([(1044, 260, 1304), e + (0, 16, 0), 0.5 * (e + w) + (-16, 14, 0), w + (-14, 6, 0)], [16, 24, 13, 16]))
    for f, n in (("I", 0), ("II", 1), ("III", 2)):
        names = [f"finger_{f}_base_L"] + [f"finger_{f}_joint_{i}_L" for i in (1, 2) if f"finger_{f}_joint_{i}_L" in J] + [f"finger_{f}_claw_joint_L"]
        big = {"I": 17, "II": 18, "III": 10}[f]
        out.append(rod(w + ((14, 0, -14), (2, 0, -20), (-12, 0, -18))[n], J[names[0]], (0.9 * big, big), 0.7 * big))
        for a, b in zip(names[:-1], names[1:]):
            out.append(rod(J[a], J[b], (big, 0.85 * big), 0.62 * big))
        tip = J[f"finger_{f}_claw_tip_bone_L"]; root = J[names[-1]]
        out.append(tube([root, 0.5 * (root + tip) + (0.16 * np.linalg.norm(tip - root) * np.array((0, 0, -1)) if f != "I" else 0.12 * np.linalg.norm(tip - root) * np.array((0.6, 0, -0.8))), tip], [1.1 * big, 0.75 * big, 2]))
    return both(out)


def spine():
    out, rows = [], R["spine_centres"]["rows"]
    c = np.array([[r[1], 0, r[2]] for r in rows]) * 1000.0
    tips = np.array(sorted([p["position"] for p in R["bony_points"]["points"] if p["name"].startswith("tip of the spine")])) * 1000
    chev = np.array(sorted([p["position"] for p in R["bony_points"]["points"] if "chevron" in p["name"]])) * 1000
    for r, p in zip(rows, c):
        a = np.deg2rad(r[3]); way = np.array((np.cos(a), 0, np.sin(a))); long = 0.43 * r[4]
        tall = {"C": 30, "B": 44, "S": 44}.get(r[0][0], 40)
        if r[0].startswith("Ca"):
            tall = np.interp(int(r[0][2:]), (1, 15, 48), (46, 34, 9))
        out.append(tube([p - long * way, p - 0.5 * long * way, p, p + 0.5 * long * way, p + long * way], np.array([1, 0.85, 0.75, 0.85, 1]) * tall))
        if p[0] < tips[:, 0].max() + 10:
            x = p[0] - (14 if r[0].startswith("Ca") else 0)
            top = np.array((x - (30 if r[0].startswith("Ca") else 0), 0, np.interp(p[0], tips[:, 0], tips[:, 2])))
        else:
            top = p + 150 * np.array((-np.sin(a), 0, np.cos(a))) * (0.9 if r[0] not in ("C1",) else 0.4)
        out.append(tube([p + (0, 0, 0.6 * tall), 0.5 * (p + top), top], [0.32 * r[4], 0.26 * r[4], 0.30 * r[4]], 6, n=8))
        if r[0].startswith("Ca") and int(r[0][2:]) < 41:
            low = np.array((p[0] - 50, 0, np.interp(p[0], chev[:, 0], chev[:, 2])))
            out.append(tube([p + (-0.45 * r[4], 0, -0.7 * tall), low], [14, 10], 7, n=8))
        if r[0][0] == "C" and r[0][1] != "a" and r[0] not in ("C1", "C2"):
            for s in (1, -1):
                out.append(tube([p + (0, 40 * s, -40), p + (-60, 62 * s, -66), p + (-170, 74 * s, -90)], [10, 7, 3], n=6))
    return out


def skull():
    rows = [(float(x), np.array(c["yz"], float)) for x, c in H["sections_bone"].items() if x != "-45"]
    side = []
    for x, yz in rows:
        way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(yz, axis=0).T))]); at = np.linspace(0, way[-1], 110)
        side.append(np.column_stack([np.full(110, x), np.interp(at, way, yz[:, 0]), np.interp(at, way, yz[:, 1])]))
    side = np.array(side); n = side.shape[1]
    order = np.argsort(side[:, 0, 0]); side = side[order]; fine = np.linspace(side[0, 0, 0], side[-1, 0, 0], 210)
    from scipy.interpolate import PchipInterpolator
    side = PchipInterpolator(side[:, 0, 0], side)(fine)[::-1]
    idx = np.arange(len(side) * n).reshape(len(side), n)
    f = np.concatenate([np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:]], -1).reshape(-1, 3), np.stack([idx[:-1, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 3)])
    # Holes: eye socket, the large opening before it, the one behind it, and the nostril.
    v = side.reshape(-1, 3); mid = v[f].mean(1)
    def egg(x, z, a, b, turn=0): 
        c, s = np.cos(np.deg2rad(turn)), np.sin(np.deg2rad(turn)); dx, dz = mid[:, 0] - x, mid[:, 2] - z
        return ((c * dx + s * dz) / a) ** 2 + ((-s * dx + c * dz) / b) ** 2 < 1
    hole = egg(172, 215, 40, 62) | egg(340, 208, 86, 58, -8) | egg(88, 150, 34, 96) | egg(564, 190, 62, 18, 33)
    f = f[~(hole & (mid[:, 1] > 12))]
    lj = H["lower_jaw_front_bone"]; jaw = []
    xs = np.array(lj["x"], float); lo, hi, w = (np.array(lj[k], float) for k in ("lower_edge_z", "tooth_edge_z", "half_width_middle"))
    line = np.column_stack([xs, w - 9, (lo + hi) / 2]); jaw.append((line, (hi - lo) / 2))
    s = H["section_summary"]["rows"]
    back = np.array([[r[0], r[5] - 8, 0.5 * (r[6] + np.interp(r[0], (0, 120, 250, 343), (0, 62, 70, 45)))] for r in s if r[5] and 0 <= r[0] < 340]); tall = np.array([0.5 * abs(np.interp(r[0], (0, 120, 250, 343), (0, 62, 70, 45)) - r[6]) for r in s if r[5] and 0 <= r[0] < 340])
    line = np.vstack([jaw[0][0], back]); tall = np.concatenate([jaw[0][1], tall])
    import sys
    sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
    from adult import head_frame
    place = head_frame()
    parts = both([(v, f)]) + both([tube(line, tall, 9)])
    c = np.array(H["crest"]["outline_bone_side_xz"], float)
    y = np.interp(c[:, 0], (172, 190, 205, 230, 255, 280, 310, 340), (89, 94, 97, 94, 90, 82, 71, 62)) - 12
    parts += both([plate(np.column_stack([c[:, 0], y, c[:, 1]]), 9)])
    return [(place(a), b) for a, b in parts]


def bones():
    side = both([plate(rows, 16 if name != "shoulder_blade_and_coracoid" else 12) for name, rows in E.bones().items()])
    ribs = both([tube(1000 * np.array(line), np.linspace(20, 13, 8), 7) for line in R["ribs"]["lines"].values()])
    return {"spine": (*joined(spine()), BONE), "ribs": (*joined(ribs), BONE), "girdles": (*joined(side), BONE), "limbs": (*joined(limb_bones()), BONE), "skull": (*joined(skull()), BONE)}


if __name__ == "__main__":
    import sys
    sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
    import clay
    from sculptkit import studio
    studio.clay_page(sys.argv[1], bones(), [((1100, 460), [clay.VIEWS["side"]]), ((545, 420), [clay.VIEWS["face"], clay.VIEWS["front"]])], 8)
