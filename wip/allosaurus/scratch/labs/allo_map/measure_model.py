"""Measure the anatomical Allosaurus in its home pose and write one list of named numbers.

    python measure_model.py [--xml MODEL.xml] [--out FILE.json] [--stations-from skin|hip]

Reads only the compiled MJCF. Every number comes out of MuJoCo's own state at the `home` keyframe, of the skin
mesh posed there, or (where the text says so) of a 10 s run with the home servo targets held.
Axes: x forward with x = 0 under the hip joints, y to the animal's left, z up from the floor, meters.
"""

import argparse
import hashlib
import json
from pathlib import Path

import mujoco
import numpy as np

XML = Path(
    "/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis/anatomical/assets/"
    "allosaurus_fragilis_anatomical.xml"
)
SIDES = ("l", "r")
rows = []


def r(v, n=5):
    if isinstance(v, (list, tuple, np.ndarray)):
        return [r(x, n) for x in v]
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        x = round(float(v), n)
        return 0.0 if x == 0 else x
    return v


def q(id, kind, what, value, unit, how, n=5):
    assert id not in {row["id"] for row in rows}, id
    rows.append({"id": id, "kind": kind, "what": what, "value": r(value, n), "unit": unit, "how": how})


# ---------------------------------------------------------------- geometry of the posed skin


def posed_skin(m, d):
    """World positions of every skin vertex, deformed by MuJoCo itself."""
    scene = mujoco.MjvScene(m, maxgeom=m.ngeom + 200)
    opt = mujoco.MjvOption()
    opt.skingroup[:] = 1
    mujoco.mjv_updateScene(m, d, opt, None, mujoco.MjvCamera(), mujoco.mjtCatBit.mjCAT_ALL, scene)
    return scene.skinvert.reshape(-1, 3).astype(float).copy()


class Skins:
    def __init__(self, m, d):
        self.m = m
        self.v = posed_skin(m, d)
        self.names = [m.skin(i).name for i in range(m.nskin)]

    def verts(self, name):
        i = self.names.index(name)
        a = self.m.skin_vertadr[i]
        return self.v[a : a + self.m.skin_vertnum[i]]

    def tris(self, name):
        i = self.names.index(name)
        a = self.m.skin_faceadr[i]
        f = self.m.skin_face[a : a + self.m.skin_facenum[i]]
        return self.verts(name)[f]

    def rings(self, name, n):
        return self.verts(name).reshape(-1, n, 3)


def cut(tri, axis, c):
    """Points where the triangles' edges cross the plane `axis = c` (n x 3)."""
    out = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        p, s = tri[:, a], tri[:, b]
        u, w = p[:, axis] - c, s[:, axis] - c
        k = (u * w <= 0) & (u != w)
        t = (u[k] / (u[k] - w[k]))[:, None]
        out.append(p[k] + t * (s[k] - p[k]))
    return np.vstack(out)


def ellipsoid_points(m, d, g, n=48):
    th, ph = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n))
    u = np.c_[(np.sin(th) * np.cos(ph)).ravel(), (np.sin(th) * np.sin(ph)).ravel(), np.cos(th).ravel()]
    return d.geom_xpos[g] + (u * m.geom_size[g]) @ d.geom_xmat[g].reshape(3, 3).T


def column_volume(tris_list, step=0.01):
    """Volume of the union of closed surfaces: sum of the filled intervals of vertical lines on a grid."""
    allv = np.vstack([t.reshape(-1, 3) for t in tris_list])
    lo, hi = allv[:, :2].min(0) - step, allv[:, :2].max(0) + step
    nx, ny = (np.ceil((hi - lo) / step)).astype(int)
    spans = [dict() for _ in tris_list]
    for k, tri in enumerate(tris_list):
        for t in tri:
            a, b, c = t
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-14:
                continue
            i0, i1 = np.floor((t[:, 0].min() - lo[0]) / step - 0.5), np.ceil((t[:, 0].max() - lo[0]) / step + 0.5)
            j0, j1 = np.floor((t[:, 1].min() - lo[1]) / step - 0.5), np.ceil((t[:, 1].max() - lo[1]) / step + 0.5)
            I, J = np.meshgrid(np.arange(max(i0, 0), i1), np.arange(max(j0, 0), j1), indexing="ij")
            # A tiny irrational shift keeps the grid lines off shared edges and vertices.
            X, Y = lo[0] + (I + 0.5) * step + 1.234e-7, lo[1] + (J + 0.5) * step + 2.345e-7
            u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den
            v = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den
            k_in = (u >= 0) & (v >= 0) & (u + v <= 1)
            z = u * a[2] + v * b[2] + (1 - u - v) * c[2]
            for i, j, zz in zip(I[k_in].astype(int), J[k_in].astype(int), z[k_in]):
                spans[k].setdefault((i, j), []).append(zz)
    cells = {}
    odd = 0
    for sp in spans:
        for key, zs in sp.items():
            zs = sorted(zs)
            if len(zs) % 2:
                odd += 1
                zs = zs[:-1]
            cells.setdefault(key, []).extend(zip(zs[::2], zs[1::2]))
    total = 0.0
    byx = np.zeros(nx + 1)
    for (i, _), iv in cells.items():
        iv.sort()
        s, e = iv[0]
        length = 0.0
        for a, b in iv[1:]:
            if a > e:
                length += e - s
                s, e = a, b
            else:
                e = max(e, b)
        length += e - s
        total += length
        byx[i] += length
    x = lo[0] + (np.arange(nx + 1) + 0.5) * step
    return total * step**2, x, byx * step**2, odd


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))))


def polyline(p):
    return float(np.linalg.norm(np.diff(np.asarray(p), axis=0), axis=1).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml", type=Path, default=XML)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    m = mujoco.MjModel.from_xml_path(str(args.xml))
    d = mujoco.MjData(m)
    key = m.key("home").id
    mujoco.mj_resetDataKeyframe(m, d, key)
    mujoco.mj_forward(m, d)
    B = lambda n: d.body(n).xpos.copy()  # noqa: E731
    J = lambda n: d.xanchor[m.joint(n).id].copy()  # noqa: E731
    P = lambda n: d.site(n).xpos.copy()  # noqa: E731
    s = Skins(m, d)
    AX = "axial_hide"
    ax = s.verts(AX)
    axt = s.tris(AX)
    HOME = "read from the compiled model at the `home` keyframe"

    # ------------------------------------------------------------ joints
    hip, knee, ankle, mtp = (J(f"l_{n}") for n in ("hip_pitch", "knee", "ankle", "mtp"))
    for name, text in [
        ("hip_pitch", "hip joint (roll and pitch hinges share this center)"),
        ("knee", "knee joint"),
        ("ankle", "ankle joint"),
        ("mtp", "toe base: the one hinge on which toes II, III and IV pitch together (metatarsophalangeal joint)"),
    ]:
        for side, long in (("l", "left"), ("r", "right")):
            q(f"joint_{side}_{name}", "joint", f"Position of the {long} {text}", J(f"{side}_{name}"), "m", HOME + ", data.xanchor")
    q("joint_tail_base", "joint", "Position of the first tail joint (passive yaw hinge, spring and damper)", J("tail_base_yaw"), "m", HOME + ", data.xanchor")
    q("joint_tail_distal", "joint", "Position of the second tail joint (passive yaw hinge, spring and damper)", J("tail_distal_yaw"), "m", HOME + ", data.xanchor")
    neck0, head0 = B("neck"), B("head")
    q("frame_neck_base", "body frame, no joint", "Origin of the neck body: the place where neck and trunk would meet. The model has NO joint here, neck and trunk are one rigid piece", neck0, "m", HOME + ", data.xpos")
    q("frame_head", "body frame, no joint", "Origin of the head body: the place where skull and neck meet (occipital condyle). The model has NO joint here", head0, "m", HOME + ", data.xpos")

    # ------------------------------------------------------------ spacings
    f, t, mt = np.linalg.norm(knee - hip), np.linalg.norm(ankle - knee), np.linalg.norm(mtp - ankle)
    side = lambda a, b: float(np.hypot(*(b - a)[[0, 2]]))  # noqa: E731
    SP = "distance between the two joint centers in space, home pose (left; the right side is its mirror image)"
    q("hip_knee", "joint spacing", "Hip joint to knee joint", f, "m", SP)
    q("knee_ankle", "joint spacing", "Knee joint to ankle joint", t, "m", SP)
    q("ankle_mtp", "joint spacing", "Ankle joint to toe base (MTP) joint", mt, "m", SP)
    for i, a, b in (("hip_knee_side", hip, knee), ("knee_ankle_side", knee, ankle), ("ankle_mtp_side", ankle, mtp)):
        q(i, "joint spacing", f"{i.replace('_side', '').replace('_', ' to ')}, as seen from the side", side(a, b), "m", "the same distance in the x-z plane")
    q("leg_sum", "joint spacing", "Hip-knee + knee-ankle + ankle-toe base", f + t + mt, "m", "sum of the three joint spacings")
    for i, whole, val, text in (
        ("hip_knee_over_femur", 0.880, f, "femur"),
        ("knee_ankle_over_tibia", 0.730, t, "tibia"),
        ("ankle_mtp_over_mt3", 0.375, mt, "metatarsal III"),
    ):
        q(i, "ratio, joint spacing to whole bone", f"Joint spacing divided by the WHOLE length of the {text} of UUVP 6000r that the model's own test quotes ({whole:.3f} m)", val / whole, "1", "spacing above / Persons and Currie 2016, Table 2, as quoted in environments/allosaurus_fragilis/tests/test_anatomy.py line 22-26. A joint spacing should be shorter than the bone, so a value at or above 1 is the error in question")
    q("tibia_over_femur", "ratio of joint spacings", "Knee-ankle divided by hip-knee", t / f, "1", "from the joint spacings")
    q("metatarsus_over_femur", "ratio of joint spacings", "Ankle-toe base divided by hip-knee", mt / f, "1", "from the joint spacings")

    # ------------------------------------------------------------ widths between joints
    for n, text in (("hip_pitch", "hip joints (hip width)"), ("knee", "knee joints"), ("ankle", "ankle joints"), ("mtp", "toe base joints (track width between the middles of the feet)")):
        q(f"width_{n}", "joint spacing", f"Left to right distance between the {text}", J(f"l_{n}")[1] - J(f"r_{n}")[1], "m", "difference of y of the two joint centers")
    q("hips_to_tail_joint", "joint spacing", "Middle of the hips to the first tail joint", np.linalg.norm(J("tail_base_yaw") - B("pelvis")), "m", "distance in space")
    q("tail_joint_1_to_2", "joint spacing", "First to second tail joint", np.linalg.norm(J("tail_distal_yaw") - J("tail_base_yaw")), "m", "distance in space")
    q("hips_to_neck_base", "body frames", "Trunk length: middle of the hips to the origin of the neck body, in space", np.linalg.norm(neck0 - B("pelvis")), "m", "distance between body origins; no joint at the front end")
    q("hips_to_neck_base_x", "body frames", "The same, measured forward only", neck0[0] - B("pelvis")[0], "m", "difference of x")
    q("neck_chord", "body frames", "Neck length, straight line from the neck body's origin to the head body's origin", np.linalg.norm(head0 - neck0), "m", "distance between body origins; no joints")
    q("neck_chord_angle", "body frames", "Slope of that line above the horizontal", np.degrees(np.arctan2(head0[2] - neck0[2], head0[0] - neck0[0])), "deg", "atan2 of the height and forward difference")

    # ------------------------------------------------------------ angles
    vert = np.array([0, 0, -1.0])
    seg = {"thigh (hip to knee)": ("thigh", knee - hip), "shank (knee to ankle)": ("shank", ankle - knee), "foot (ankle to toe base)": ("metatarsus", mtp - ankle)}
    for text, (i, v) in seg.items():
        q(f"angle_{i}_from_vertical", "joint angle", f"Standing angle of the {text} from the vertical, side view; positive = lower end in front of upper end", np.degrees(np.arctan2(v[0], -v[2])), "deg", "atan2(dx, -dz) between joint centers, home pose")
        q(f"angle_{i}_inward", "joint angle", f"Lean of the {text} seen from the front; positive = lower end nearer the midline", np.degrees(np.arctan2(-v[1], -v[2])), "deg", "atan2(-dy, -dz), left leg")
    sv = [np.array([x[0], 0, x[2]]) for x in (hip - knee, ankle - knee, knee - ankle, mtp - ankle)]
    q("angle_knee_inside", "joint angle", "Angle inside the knee, side view (180 = straight)", angle(sv[0], sv[1]), "deg", "between the hip-knee and ankle-knee lines")
    q("angle_ankle_inside", "joint angle", "Angle inside the ankle, side view (180 = straight)", angle(sv[2], sv[3]), "deg", "between the knee-ankle and toe base-ankle lines")
    q("angle_toes", "joint angle", "Slope of the toes: they lie flat on the floor", 0.0, "deg", "the foot body is not rotated at home; the toe capsules are parallel to the floor")
    q("hip_height_over_leg_sum", "ratio", "Hip height divided by the sum of the three leg spacings (1 = straight leg)", hip[2] / (f + t + mt), "1", "from the joints")

    # ------------------------------------------------------------ heights
    q("height_hip", "joint", "Height of the hip joints above the floor", hip[2], "m", "z of the joint center")
    q("height_knee", "joint", "Height of the knee joint", knee[2], "m", "z of the joint center")
    q("height_ankle", "joint", "Height of the ankle joint", ankle[2], "m", "z of the joint center")
    q("height_mtp", "joint", "Height of the toe base joint", mtp[2], "m", "z of the joint center")
    top_i = np.argmax(ax[:, 2] * (ax[:, 0] < 1.3))
    at_hip = cut(axt, 0, 0.0)
    q("height_back_over_hips", "skin", "Height of the back over the hips (x = 0)", at_hip[:, 2].max(), "m", "highest point of the trunk skin cut at x = 0")
    q("height_back_max", "skin", "Highest point of the back (behind the neck)", ax[top_i, 2], "m", f"highest trunk skin vertex with x < 1.3 m; it lies at x = {ax[top_i, 0]:.3f}")
    trunk = ax[(ax[:, 0] > -0.4) & (ax[:, 0] < 1.2)]
    low = trunk[np.argmin(trunk[:, 2])]
    q("height_belly_min", "skin", "Lowest point of belly and chest", low[2], "m", f"lowest trunk skin vertex between x = -0.4 and 1.2; it lies at x = {low[0]:.3f}")
    headv = ax[ax[:, 0] > 1.9]
    ht = headv[np.argmax(headv[:, 2])]
    q("height_head_top", "skin", "Highest point of the head: the paired crests in front of the eyes, and of the whole animal", ht[2], "m", f"highest skin vertex with x > 1.9; at x = {ht[0]:.3f}, y = {abs(ht[1]):.3f}")
    q("height_eye", "skin", "Height of the eye", d.geom("l_eye").xpos[2], "m", "center of the drawn eye (ellipsoid l_eye)")
    q("height_head_site", "marker", "Height of the marker head_tip at the snout", P("head_tip")[2], "m", HOME + ", site")
    q("height_snout_skin", "skin", "Height of the foremost point of the snout", ax[np.argmax(ax[:, 0]), 2], "m", "foremost skin ring")
    tipring = ax[ax[:, 0] < ax[:, 0].min() + 1e-6]
    q("height_tail_tip", "skin", "Height of the tail tip", tipring[:, 2].mean(), "m", "center of the last skin ring; the marker tail_tip stands at " + f"{P('tail_tip')[2]:.4f}")
    allp = np.vstack([s.v] + [ellipsoid_points(m, d, g) for g in range(m.ngeom) if m.geom_group[g] == 1])
    q("height_lowest_skin", "skin", "Lowest visible point (sole)", allp[:, 2].min(), "m", "all skins and drawn ellipsoids; slightly below 0 is the sole pressed into the floor")

    # ------------------------------------------------------------ lengths
    xmin, xmax = allp[:, 0].min(), allp[:, 0].max()
    q("total_length", "skin", "Total length, snout to tail tip, straight along x", xmax - xmin, "m", "extent of everything visible")
    q("x_snout", "skin", "Foremost point of the snout", xmax, "m", "extent of the skin")
    q("x_tail_tip", "skin", "Rearmost point of the tail", xmin, "m", "extent of the skin")
    q("total_height", "skin", "Total height", allp[:, 2].max() - 0.0, "m", "highest visible point above the floor")
    q("total_width", "skin", "Greatest width (over arms, thighs and feet)", np.ptp(allp[:, 1]), "m", "extent of everything visible in y")
    q("tail_length_from_hips", "skin", "Tail, hips to tail tip, along x", -xmin, "m", "x of the hips (0) minus x of the last skin point")
    q("tail_length_from_joint", "skin to joint", "Tail, first tail joint to tail tip, along x", J("tail_base_yaw")[0] - xmin, "m", "from the joint to the last skin point")
    cent = lambda x: np.array([x, 0, (cut(axt, 0, x)[:, 2].max() + cut(axt, 0, x)[:, 2].min()) / 2])  # noqa: E731
    xs = np.linspace(xmin + 1e-4, -0.52, 120)
    q("tail_length_along_curve", "skin", "Tail along the middle line of its skin, first tail joint to tip", polyline([cent(x) for x in xs]), "m", "sum over 120 cuts; the tail hangs in a slight arc")
    q("tail_share_of_length", "skin", "Tail behind its first joint as a share of total length", (J("tail_base_yaw")[0] - xmin) / (xmax - xmin), "1", "quotient of two lengths above")
    q("hip_height_over_length", "ratio, joint to skin", "Hip height divided by total length", hip[2] / (xmax - xmin), "1", "quotient")

    # ------------------------------------------------------------ head
    q("head_length_to_neck_joint", "skin to body frame", "Head: snout to the origin of the head body (where the skull meets the neck)", xmax - head0[0], "m", "x of the snout skin minus x of the head body")
    q("head_length_marker", "marker to body frame", "The same to the marker head_tip", np.linalg.norm(P("head_tip") - head0), "m", "distance in space")
    # The neck is narrowest just behind the head swelling.
    xsn = np.linspace(1.6, 2.2, 601)
    hw = np.array([cut(axt, 0, x)[:, 1].max() for x in xsn])
    x_back = float(xsn[np.argmin(np.where(xsn < 2.05, hw, 9))])
    q("x_head_swelling_begins", "skin", "Place where the head starts to swell out of the neck (narrowest neck)", x_back, "m", "narrowest cut between x = 1.6 and 2.05")
    q("head_length_visible", "skin", "Head: snout to that place, the closest thing to 'back of the skull' that the skin shows. The model draws no skull and marks no occiput", xmax - x_back, "m", "difference of x")
    q("x_ear", "skin", "x of the drawn ear", d.geom("l_ear").xpos[0], "m", "center of the ellipsoid l_ear")
    q("head_length_to_ear", "skin", "Snout to ear", xmax - d.geom("l_ear").xpos[0], "m", "difference of x")
    q("snout_to_eye", "skin", "Snout to the middle of the eye", xmax - d.geom("l_eye").xpos[0], "m", "difference of x")
    q("snout_to_nostril", "skin", "Snout to the middle of the nostril", xmax - d.geom("l_naris").xpos[0], "m", "difference of x")
    q("eye_width_height", "skin", "Drawn eye: length and height of the visible iris", [2 * m.geom("l_eye").size[0], 2 * m.geom("l_eye").size[2]], "m", "full axes of the ellipsoid l_eye")
    q("eyes_apart", "skin", "Outer face of the left eye to outer face of the right eye", 2 * (d.geom("l_eye").xpos[1] + m.geom("l_eye").size[1]), "m", "from the ellipsoids")
    for k, frac in enumerate((0.05, 0.25, 0.50, 0.75, 0.95), 1):
        x = xmax - frac * (xmax - head0[0])
        c = cut(axt, 0, x)
        where = f"{100 * frac:.0f} % of the way from snout to head-neck joint, x = {x:.3f}"
        how = "cut of the head skin; jaw closed, crests included. The model has no separate lower jaw"
        q(f"head_height_{k}", "skin", f"Head height at {where}", np.ptp(c[:, 2]), "m", how)
        q(f"head_width_{k}", "skin", f"Head width at {where}", np.ptp(c[:, 1]), "m", how)
    xh = np.linspace(head0[0], xmax - 0.002, 400)
    prof = np.array([[np.ptp(c[:, 2]), np.ptp(c[:, 1])] for c in (cut(axt, 0, x) for x in xh)])
    q("head_height_max", "skin", "Greatest head height, crests included", prof[:, 0].max(), "m", f"at x = {xh[prof[:, 0].argmax()]:.3f}")
    q("head_width_max", "skin", "Greatest head width", prof[:, 1].max(), "m", f"at x = {xh[prof[:, 1].argmax()]:.3f}")
    gape = s.verts("l_gape")
    q("mouth_line_length", "skin", "Drawn mouth line, corner to front", np.ptp(gape[:, 0]), "m", "extent of the skin l_gape along x")
    q("mouth_line_height", "skin", "Height of the mouth line at the corner and at the front", [gape[gape[:, 0].argmin(), 2], gape[gape[:, 0].argmax(), 2]], "m", "skin l_gape")

    # ------------------------------------------------------------ neck
    xs = np.linspace(neck0[0], head0[0], 9)
    line = np.array([cent(x) for x in xs])
    q("neck_curve_points", "skin", "Middle line of the neck, 9 points [x, z] from the neck base to the head", line[:, [0, 2]], "m", "middle between the top and the bottom of the neck skin at 9 cuts")
    fine = np.array([cent(x) for x in np.linspace(neck0[0], head0[0], 200)])
    q("neck_length_along_curve", "skin", "Neck length along that middle line", polyline(fine), "m", "sum over 200 cuts")
    chord = fine[-1] - fine[0]
    sag = ((fine - fine[0]) @ np.array([-chord[2], 0, chord[0]])) / np.linalg.norm(chord)
    q("neck_bow", "skin", "Greatest distance of the middle line below (-) and above (+) its chord", [sag.min(), sag.max()], "m", "the curve is an S: it sags at the base and rises to the head")
    sl = np.degrees(np.arctan2(np.diff(fine[:, 2]), np.diff(fine[:, 0])))
    q("neck_slope", "skin", "Slope of the middle line at the base, its steepest and at the head", [sl[:5].mean(), sl.max(), sl[-5:].mean()], "deg", "from the same cuts")
    for name, x in (("base", neck0[0]), ("middle", (neck0[0] + head0[0]) / 2), ("behind_head", x_back)):
        c = cut(axt, 0, x)
        q(f"neck_{name}_height_width", "skin", f"Neck cut upright at x = {x:.3f} ({name.replace('_', ' ')}): height and width", [np.ptp(c[:, 2]), np.ptp(c[:, 1])], "m", "vertical cut; the neck slopes, so the thickness square to its axis is smaller")

    # ------------------------------------------------------------ stations of the body
    stations = [-4.38, -4.2, -4.0, -3.75, -3.5, -3.25, -3.0, -2.75, -2.5, -2.25, -2.05, -1.8, -1.6, -1.4, -1.2, -1.0, -0.8, -0.65, -0.52, -0.4, -0.25, -0.1, 0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.02, 2.15, 2.3, 2.45, 2.6, 2.75, 2.86]
    limbs = [n for n in s.names if n != AX and "gape" not in n]
    table = []
    for x in stations:
        c = cut(axt, 0, x)
        outer = c[:, 1].max()
        for n in limbs:
            tri = s.tris(n)
            if tri[..., 0].min() < x < tri[..., 0].max():
                k = cut(tri, 0, x)
                if len(k):
                    outer = max(outer, np.abs(k[:, 1]).max())
        top, bottom, half = c[:, 2].max(), c[:, 2].min(), c[:, 1].max()
        table.append([x, top, bottom, half, outer])
        q(f"station_{x:+.2f}", "skin", f"Body cut at x = {x:.2f}: [top, bottom, half width] of trunk, neck, head or tail, without the limbs", [top, bottom, half], "m", "highest, lowest and outermost point where the plane x = const cuts the skin axial_hide")
    T = np.array(table)
    k = T[:, 0] > -0.6
    q("trunk_depth_max", "skin", "Greatest depth of the trunk", (T[k & (T[:, 0] < 1.3), 1] - T[k & (T[:, 0] < 1.3), 2]).max(), "m", "largest top minus bottom of the stations between x = -0.6 and 1.3")
    q("trunk_width_max", "skin", "Greatest width of the trunk without limbs", 2 * T[k & (T[:, 0] < 1.3), 3].max(), "m", "twice the largest half width of the same stations")

    # ------------------------------------------------------------ hind limb skin
    n = 22
    ring = s.rings("l_hindlimb_hide", n)
    c_ = ring.mean(1)

    def limb_cut(p, axis):
        """Size of the leg skin square to the bone: [fore-aft, side to side] through point p."""
        axis = axis / np.linalg.norm(axis)
        tri = s.tris("l_hindlimb_hide")
        Q = np.c_[tri.reshape(-1, 3) @ axis].reshape(-1, 3)
        R = np.dstack([Q, tri @ np.array([0, 1.0, 0]), tri @ np.cross(np.array([0, 1.0, 0]), axis)])
        c = cut(R, 0, float(p @ axis))
        return np.ptp(c[:, 2]), np.ptp(c[:, 1])

    for name, a, b, frac in (("thigh", hip, knee, 0.5), ("knee", hip, knee, 1.0), ("shank_calf", knee, ankle, 0.25), ("shank", knee, ankle, 0.5), ("shank_low", knee, ankle, 0.8), ("metatarsus", ankle, mtp, 0.5)):
        fa, lr = limb_cut(a + frac * (b - a), b - a)
        q(f"leg_{name}_thickness", "skin", f"Leg skin at the {name.replace('_', ' ')}, {100 * frac:.0f} % down that segment: [front to back, side to side]", [fa, lr], "m", "cut of the skin square to the line between the joints")
    q("legs_outer_width", "skin", "Outer face of the left thigh to outer face of the right thigh", np.ptp(np.r_[s.verts("l_hindlimb_hide")[:, 1], s.verts("r_hindlimb_hide")[:, 1]]), "m", "extent of the two leg skins in y")
    q("thighs_gap", "skin", "Inner gap between the two leg skins below the belly (closest place under z = 1.3)", 2 * s.verts("l_hindlimb_hide")[s.verts("l_hindlimb_hide")[:, 2] < 1.3][:, 1].min(), "m", "twice the smallest y of the left leg skin below z = 1.3 m")

    # ------------------------------------------------------------ feet
    end = {2: "ii", 3: "iii", 4: "iv"}
    for k in (2, 3, 4):
        g = m.geom(f"l_pad_d{k}").id
        half, rad = m.geom_size[g, 1], m.geom_size[g, 0]
        axis = d.geom_xmat[g].reshape(3, 3)[:, 2]
        ends = [d.geom_xpos[g] - half * axis, d.geom_xpos[g] + half * axis]
        ends.sort(key=lambda p: p[0])
        site = P(f"l_toe_d{k}")
        q(f"toe_{end[k]}_length_contact", "joint to contact shape", f"Toe {end[k].upper()}: toe base joint to the front end of its contact capsule's axis, flat on the floor", np.hypot(*(site - mtp)[:2]), "m", f"joint to marker l_toe_d{k} (= capsule end; the capsule's radius {rad:.3f} m comes on top)")
        cl = s.verts(f"l_ungual_{k}")
        tip = cl[cl.reshape(-1, 12, 3).shape[0] * 12 - 12 :].mean(0)
        q(f"toe_{end[k]}_length_skin", "joint to skin", f"Toe {end[k].upper()}: toe base joint to the tip of the claw, flat on the floor", np.hypot(*(tip - mtp)[:2]), "m", "joint to the last ring of the claw skin")
        dg = s.rings(f"l_digit_{k}", 14).mean(1)
        v = dg[-1] - dg[0]
        q(f"toe_{end[k]}_direction_skin", "skin", f"Direction of toe {end[k].upper()} from straight ahead, outward positive", np.degrees(np.arctan2(v[1], v[0])), "deg", "middle line of the toe's skin, first to last ring (left foot: + is to the animal's left, away from the midline)")
        v = ends[1] - ends[0]
        q(f"toe_{end[k]}_direction_contact", "contact shape", f"Direction of the contact capsule of toe {end[k].upper()}", np.degrees(np.arctan2(v[1], v[0])), "deg", "axis of the capsule")
    val = {row["id"]: row["value"] for row in rows}
    q("toe_spread_ii_iv_skin", "skin", "Angle between toes II and IV", val["toe_iv_direction_skin"] - val["toe_ii_direction_skin"], "deg", "from the skin directions")
    q("toe_spread_ii_iv_contact", "contact shape", "Angle between the contact capsules of toes II and IV", val["toe_iv_direction_contact"] - val["toe_ii_direction_contact"], "deg", "from the capsule directions")
    footskin = np.vstack([s.verts(x) for x in s.names if x.startswith(("l_digit", "l_ungual"))] + [ellipsoid_points(m, d, m.geom("l_plantar_hide").id)])
    q("foot_length_skin", "skin", "Length of the foot on the floor, heel pad to the tip of the middle claw", np.ptp(footskin[:, 0]), "m", "x extent of toes, claws and drawn sole of the left foot")
    q("foot_width_skin", "skin", "Width of the foot, inner to outer claw tip", np.ptp(footskin[:, 1]), "m", "y extent of the same parts")
    lo, hi = np.full(3, 9.0), np.full(3, -9.0)
    for name in ("l_pad", "l_pad_d2", "l_pad_d3", "l_pad_d4"):
        g = m.geom(name).id
        size, R = m.geom_size[g], d.geom_xmat[g].reshape(3, 3)
        e = np.linalg.norm(R * size, axis=1) if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_ELLIPSOID else size[0] + size[1] * np.abs(R[:, 2])
        lo, hi = np.minimum(lo, d.geom_xpos[g] - e), np.maximum(hi, d.geom_xpos[g] + e)
    q("foot_length_contact", "contact shape", "Length of the foot's contact shapes, back of the pad to front of toe III", hi[0] - lo[0], "m", "x extent of the 4 contact shapes")
    q("foot_width_contact", "contact shape", "Width of the foot's contact shapes, toe II to toe IV", hi[1] - lo[1], "m", "y extent of the 4 contact shapes")
    q("foot_contact_x_range", "contact shape", "Where that foot stands relative to the hips: rear and front end", [lo[0], hi[0]], "m", "x of the same extent")
    q("feet_outer_width", "skin", "Outer edge of the left foot to outer edge of the right foot", 2 * footskin[:, 1].max(), "m", "twice the outermost y of the left foot's skin")
    q("feet_inner_gap", "skin", "Gap between the inner claw tips of the two feet", 2 * footskin[:, 1].min(), "m", "twice the innermost y of the left foot's skin")

    def claw(name, n):
        g = s.rings(name, n)
        c = g.mean(1)
        base = g[1]
        return [np.linalg.norm(c[-1] - c[0]), polyline(c), np.ptp((base - c[1]) @ np.array([0, 0, 1.0])), np.linalg.norm(base - np.roll(base, n // 2, 0), axis=1).max()]

    for k in (2, 3, 4):
        a = claw(f"l_ungual_{k}", 12)
        q(f"claw_toe_{end[k]}", "skin", f"Claw of toe {end[k].upper()}: [straight length, length along the curve, height at the base]", a[:3], "m", "middle line of the claw's skin rings, first ring to tip; the first 13 mm sit inside the toe")
    a = claw("l_hallux_claw", 12)
    q("claw_toe_i", "skin", "Claw of the raised toe I: [straight length, length along the curve]", a[:2], "m", "middle line of the claw's skin rings")
    hx = s.verts("l_hallux_claw")
    q("hallux_height", "skin", "Lowest point of the raised toe I above the floor", hx[:, 2].min(), "m", "claw skin")
    hr = s.rings("l_hallux_hide", 12).mean(1)
    q("hallux_length", "skin", "Raised toe I from the metatarsus to the tip of its claw", polyline(np.vstack([hr, hx.reshape(-1, 12, 3).mean(1)[-1:]])), "m", "middle line of toe and claw skins")

    # ------------------------------------------------------------ arms (drawn on the trunk: no bodies, no joints)
    A, F, M = s.rings("l_brachium", 16).mean(1), s.rings("l_antebrachium", 14).mean(1), s.rings("l_manus", 14).mean(1)
    sh, el, wr = A[0], F[1], M[1]
    note = "center of a skin ring; the arm is skin on the pelvis body, with no body, joint, mass or contact of its own"
    q("arm_shoulder", "skin", "Shoulder: middle of the first ring of the upper arm, inside the trunk", sh, "m", note)
    q("arm_elbow", "skin", "Elbow: middle of the second ring of the forearm", el, "m", note)
    q("arm_wrist", "skin", "Wrist: middle of the second ring of the hand", wr, "m", note)
    q("arm_upper_length", "skin", "Upper arm, shoulder to elbow (chord)", np.linalg.norm(el - sh), "m", "between those ring centers")
    q("arm_forearm_length", "skin", "Forearm, elbow to wrist (chord)", np.linalg.norm(wr - el), "m", "between those ring centers")
    q("arm_elbow_angle", "skin", "Angle inside the elbow", angle(sh - el, wr - el), "deg", "between the two chords, in space")
    q("hips_to_shoulder", "skin", "Middle of the hips to the shoulder, forward and down (-)", [sh[0], sh[2] - hip[2]], "m", "x and height difference")
    q("shoulders_apart", "skin", "Left to right distance between the shoulders", 2 * sh[1], "m", "twice y")
    q("arm_upper_thickness", "skin", "Upper arm at its thickest free ring: [side to side, front to back] half axes doubled", [2 * np.linalg.norm(s.rings("l_brachium", 16)[2, 0] - A[2]), 2 * np.linalg.norm(s.rings("l_brachium", 16)[2, 4] - A[2])], "m", "ring 3 of the skin l_brachium")
    knuckle = M[-1]
    q("hand_palm_length", "skin", "Hand, wrist to the end of the palm", np.linalg.norm(knuckle - wr), "m", "ring centers of l_manus")
    tips = []
    for k in (1, 2, 3):
        fr, cr = s.rings(f"l_finger_{k}", 10).mean(1), s.rings(f"l_hand_claw_{k}", 10).mean(1)
        tips.append(cr[-1])
        q(f"finger_{k}_length", "skin", f"Finger {k}: base to claw tip along its middle line", polyline(np.vstack([fr[1:], cr[2:]])), "m", "ring centers of finger and claw")
        q(f"claw_finger_{k}", "skin", f"Claw of finger {k}: [straight length, length along the curve]", [np.linalg.norm(cr[-1] - cr[0]), polyline(cr)], "m", "ring centers of the claw skin, first ring (inside the finger) to tip")
    tips = np.array(tips)
    q("hand_length", "skin", "Hand, wrist to the farthest claw tip", np.linalg.norm(tips - wr, axis=1).max(), "m", "straight line; finger 2 reaches farthest")
    q("arm_length", "skin", "Upper arm + forearm + hand", np.linalg.norm(el - sh) + np.linalg.norm(wr - el) + np.linalg.norm(tips - wr, axis=1).max(), "m", "sum of three chords")
    q("hand_lowest", "skin", "Lowest point of the hand above the floor", min(s.verts(f"l_hand_claw_{k}")[:, 2].min() for k in (1, 2, 3)), "m", "claw skins")

    # ------------------------------------------------------------ joint limits
    limits = {
        "hip_roll": "leg swings out to the side (+ moves the left foot inward, the right foot outward)",
        "hip_pitch": "+ swings the leg back, - forward",
        "knee": "+ bends the knee, - straightens it",
        "ankle": "+ straightens the ankle, - bends it",
        "mtp": "+ pushes the toes down, - lifts them",
    }
    for n, text in limits.items():
        lohi = np.degrees(m.joint(f"l_{n}").range)
        q(f"limit_{n}", "joint limit", f"Range of the {n.replace('_', ' ')} from the standing pose, where every joint reads 0; {text}", lohi, "deg", "jnt_range of the left joint; the right one has the same numbers")
    th = val["angle_thigh_from_vertical"]
    kn, an = val["angle_knee_inside"], val["angle_ankle_inside"]
    a, b = val["limit_hip_pitch"] if "limit_hip_pitch" in val else np.degrees(m.joint("l_hip_pitch").range)
    q("range_thigh_from_vertical", "joint limit", "Thigh from the vertical at the two ends of the hip pitch range [back, front]", [th - b, th - a], "deg", "standing angle minus the joint angle")
    a, b = np.degrees(m.joint("l_knee").range)
    q("range_knee_inside", "joint limit", "Angle inside the knee, fully bent and fully straightened", [kn - b, kn - a], "deg", "standing angle minus the joint angle")
    a, b = np.degrees(m.joint("l_ankle").range)
    q("range_ankle_inside", "joint limit", "Angle inside the ankle, fully bent and fully straightened", [an + a, an + b], "deg", "standing angle plus the joint angle")
    for n in ("tail_base_yaw", "tail_distal_yaw"):
        jn = m.joint(n)
        q(f"limit_{n}", "joint limit", f"Range of the passive {n.replace('_', ' ')}", np.degrees(jn.range), "deg", "jnt_range")
        q(f"spring_{n}", "joint spring", f"[stiffness N m/rad, damping N m s/rad, armature kg m2] of the {n.replace('_', ' ')}", [jn.stiffness[0], jn.damping[0], jn.armature[0]], "mixed", "model values")

    # ------------------------------------------------------------ servos
    M_ = np.zeros((m.nv, m.nv))
    mujoco.mj_fullM(m, d, M_)
    for n in limits:
        u, jn = m.actuator(f"l_{n}"), m.joint(f"l_{n}")
        kp, kv, lim = u.gainprm[0], -u.biasprm[2], u.forcerange[1]
        q(f"servo_{n}", "servo", f"Position servo of the {n.replace('_', ' ')}: [kp N m/rad, kv N m s/rad, torque limit N m]", [kp, kv, lim], "mixed", "model values. kp = limit / 0.1 rad and kv = 2 sqrt(kp I) with the inertia of the next line")
        q(f"servo_{n}_inertia", "servo", f"Inertia that the {n.replace('_', ' ')} servo's damping was tuned to: diagonal of the mass matrix, armature included", M_[jn.dofadr[0], jn.dofadr[0]], "kg m2", "mj_fullM at home, free root")
        q(f"servo_{n}_passive", "servo", f"[joint damping N m s/rad, armature kg m2] of the {n.replace('_', ' ')}", [jn.damping[0], jn.armature[0]], "mixed", "model values")
        c = m.key_ctrl[key][u.id]
        q(f"servo_{n}_hold", "servo", f"Torque with which the {n.replace('_', ' ')} holds the standing pose, and its share of the limit", [c * kp, c * kp / lim], "N m, 1", f"kp x home target ({c:.6f} rad, left); every home joint angle is 0")

    # ------------------------------------------------------------ masses
    total = m.body("pelvis").subtreemass[0]
    names = {"pelvis": "trunk with the arms", "neck": "neck", "head": "head", "tail_base": "front half of the tail", "tail_distal": "rear half of the tail", "l_thigh": "one thigh", "l_shin": "one shank", "l_metatarsus": "one metatarsus", "l_foot": "one foot (toes)"}
    for b, text in names.items():
        q(f"mass_{b}", "mass", f"Mass of the body `{b}`: {text}", m.body(b).mass[0], "kg", "model value, given by hand in build_anatomy.py (not computed from a shape)")
    q("mass_total", "mass", "Mass of the whole animal", total, "kg", "sum of 13 bodies")
    leg = sum(m.body(f"l_{b}").mass[0] for b in ("thigh", "shin", "metatarsus", "foot"))
    q("mass_leg", "mass", "Mass of one leg, and both legs as a share of the animal", [leg, 2 * leg / total], "kg, 1", "sum")
    q("mass_tail", "mass", "Mass of the tail behind its first joint, and its share", [m.body("tail_base").subtreemass[0], m.body("tail_base").subtreemass[0] / total], "kg, 1", "sum")
    q("mass_head_neck", "mass", "Mass of head and neck, and its share", [m.body("neck").subtreemass[0], m.body("neck").subtreemass[0] / total], "kg, 1", "sum")
    com = d.subtree_com[m.body("pelvis").id].copy()
    q("com", "mass", "Center of mass of the whole animal", com, "m", "data.subtree_com at home")
    q("com_from_hips", "mass", "Center of mass ahead of the hips and above (+) or below (-) them", [com[0], com[2] - hip[2]], "m", "difference")
    q("com_ahead_of_toe_base", "mass", "Center of mass ahead of the toe base joints", com[0] - mtp[0], "m", "difference of x")
    g_ = -m.opt.gravity[2]
    q("mgh", "mass", "Weight times height of the center of mass: the stiffness that tips the standing animal over", total * g_ * com[2], "N m/rad", "mass x gravity x height")
    q("weight", "mass", "Weight", total * g_, "N", "mass x 9.81")
    for b in ("pelvis", "neck", "head", "tail_base", "tail_distal", "l_thigh", "l_shin", "l_metatarsus", "l_foot"):
        q(f"com_{b}", "mass", f"Center of mass of `{b}`", d.body(b).xipos, "m", "data.xipos at home")

    # ------------------------------------------------------------ volumes of the skin
    closed = {"trunk, neck, head and tail": [axt], "legs, arms and feet too": [s.tris(n) for n in s.names if "gape" not in n]}
    v1, x1, b1, odd1 = column_volume(closed["trunk, neck, head and tail"])
    v2, _, _, odd2 = column_volume(closed["legs, arms and feet too"])
    q("volume_axial", "skin", "Volume inside the skin of trunk, neck, head and tail", v1, "m3", f"vertical lines on a 1 cm grid ({odd1} lines with an odd number of crossings)", 4)
    q("volume_all", "skin", "Volume inside all skins, overlaps counted once", v2, "m3", f"the same with legs, feet and arms ({odd2} odd lines)", 4)
    q("density_implied", "mass and skin", "Density that the masses imply for the visible body", total / v2, "kg/m3", "total mass / volume of all skins", 1)
    parts = (("tail_distal", -9, -2.05, "tail_distal"), ("tail_base", -2.05, -0.52, "tail_base"), ("trunk", -0.52, 1.20, "pelvis"), ("neck", 1.20, 2.02, "neck"), ("head", 2.02, 9, "head"))
    for name, a, b, body in parts:
        vol = b1[(x1 >= a) & (x1 < b)].sum()
        q(f"volume_{name}", "skin", f"Skin volume of the {name.replace('_', ' ')} (x from {max(a, -4.4):.2f} to {min(b, 2.874):.2f}, limbs not counted), and the density its mass would have", [vol, m.body(body).mass[0] / vol], "m3, kg/m3", f"mass of `{body}` / this volume" + ("; the arms' and the upper thighs' volume is not in it" if name == "trunk" else ""), 4)

    # ------------------------------------------------------------ contact
    col = [m.geom(g).name for g in range(m.ngeom) if m.geom_contype[g] and g != m.geom("floor").id]
    q("colliding_shapes", "contact shape", "Shapes of the animal that can touch the FLOOR. They never touch each other: no pair of its own shapes can collide", col, "names", "contype 2 / conaffinity 1 on the animal, 1 / 2 on the floor; no contact pairs, no exclusions")
    q("weight_bearing_shapes", "contact shape", "Of these, the ones that are feet (allowed to carry weight). A touch of any other one ends an episode", [f"{a}_pad{b}" for a in SIDES for b in ("", "_d2", "_d3", "_d4")], "names", "environments/allosaurus_fragilis/base_env.py lines 264-269")
    q("drawn_only_shapes", "skin", "Drawn ellipsoids without contact or mass", [m.geom(g).name for g in range(m.ngeom) if m.geom_group[g] == 1], "names", "geom group 1; all skins are in skin group 2 and also carry nothing")
    sizes = {}
    for name in ("thorax_collision", "pelvic_collision", "head_collision", "tail_collision", "tail_distal_collision", "l_thigh_collision", "l_shin_collision", "l_mt_collision", "l_pad", "l_pad_d2", "l_pad_d3", "l_pad_d4"):
        g = m.geom(name).id
        kind = mujoco.mjtGeom(m.geom_type[g]).name[7:].lower()
        sizes[name] = [kind, r(d.geom_xpos[g]), r(m.geom_size[g][: 3 if kind == "ellipsoid" else 2])]
    q("contact_shape_sizes", "contact shape", "Every contact shape: [type, center, half axes of the ellipsoid or radius and half length of the capsule]", [[k, *v] for k, v in sizes.items()], "m", "left side; the right one mirrors it")
    q("contact_shape_floor_gap", "contact shape", "How deep every foot shape is pressed into the floor at home", 0.0005, "m", "contact distance -0.0005 at each of 14 contact points")
    assert all(abs(c.dist + 0.0005) < 1e-6 for c in d.contact), [c.dist for c in d.contact]

    def loads(d):
        f6, out = np.zeros(6), {}
        for i, c in enumerate(d.contact):
            g = c.geom2 if c.geom1 == m.geom("floor").id else c.geom1
            mujoco.mj_contactForce(m, d, i, f6)
            out[m.geom(g).name] = out.get(m.geom(g).name, 0) + f6[0]
        return out

    # ------------------------------------------------------------ ten seconds of standing with the home targets
    d.ctrl[:] = m.key_ctrl[key]
    for _ in range(5000):
        mujoco.mj_step(m, d)
    mujoco.mj_forward(m, d)
    R = d.body("pelvis").xmat.reshape(3, 3)
    how = "10 s of free standing from home with the ten servo targets of the keyframe held"
    q("settled_hip_height", "joint, simulated", "Hip height after settling", d.body("pelvis").xpos[2], "m", how)
    q("settled_pitch", "joint, simulated", "Lean of the trunk after settling, nose down positive", np.degrees(np.arctan2(-R[2, 0], R[0, 0])), "deg", how, 4)
    q("settled_joint_change", "joint, simulated", "Largest change of a leg joint from home", np.degrees(np.abs(d.qpos[7:]).max()), "deg", how, 4)
    q("settled_speed", "joint, simulated", "Largest joint or body speed left after 10 s", np.abs(d.qvel).max(), "m/s or rad/s", how, 6)
    L = loads(d)
    tot = sum(L.values())
    q("settled_load_shares", "contact shape, simulated", "Share of the weight on each shape of ONE foot (left): [pad, toe II, toe III, toe IV]", [L[f"l_pad{b}"] / tot for b in ("", "_d2", "_d3", "_d4")], "1", how, 4)
    q("settled_load_total", "contact shape, simulated", "Total floor load divided by the weight", tot / (total * g_), "1", how, 4)
    pts = np.array([c.pos[:2] for c in d.contact])
    c0 = d.subtree_com[m.body("pelvis").id]
    q("settled_support_margin", "contact shape, simulated", "Center of mass behind the front end and ahead of the rear end of the contacts", [pts[:, 0].max() - c0[0], c0[0] - pts[:, 0].min()], "m", how)

    out = {
        "species": "Allosaurus fragilis",
        "model": str(args.xml),
        "model_sha256": hashlib.sha256(args.xml.read_bytes()).hexdigest(),
        "mujoco": mujoco.__version__,
        "pose": "home keyframe; every joint reads 0 there, the trunk is level",
        "axes": "x forward with x = 0 under the hip joints, y to the animal's left, z up from the floor; meters",
        "kinds": {
            "joint": "center of a hinge of the simulated skeleton, or a distance or angle between such centers. These stand for bones: compare them with joint centers, not with whole bone lengths",
            "body frame, no joint": "origin of a body that is welded to its neighbor (neck, head)",
            "marker": "a named point (site) without mass or contact",
            "skin": "the visible surface: skin meshes and drawn ellipsoids. No mass, no contact, no bone drawn in it",
            "contact shape": "the hidden ellipsoids and capsules that touch the floor",
            "mass / servo / joint limit": "numbers written in the model",
            "simulated": "result of a 10 s run",
        },
        "missing": "The model has no bones, no skull, no lower jaw that opens, no neck or head joint, no arm bodies and no separate toe joints. Lengths of bones can not be read from it.",
        "made_by": "/tmp/claude-0/s/175075497205/scratchpad/labs/allo_map/measure_model.py",
        "count": len(rows),
        "quantities": rows,
        "station_table": {"columns": ["x", "top", "bottom", "half_width_without_limbs", "half_width_with_limbs"], "unit": "m", "kind": "skin", "rows": r(T.tolist(), 4)},
        "model_counts": {k: int(getattr(m, k)) for k in ("nq", "nv", "nu", "nbody", "njnt", "ngeom", "nsite", "nsensor", "nskin", "nskinvert", "nskinface", "nkey", "ntex", "nmat")},
    }
    text = json.dumps(out, indent=1, ensure_ascii=False)
    if args.out:
        args.out.write_text(text + "\n")
    print(len(rows), "quantities")
    for row in rows:
        print(f"{row['id']:34s} {str(row['value'])[:110]:112s} {row['unit']}")


if __name__ == "__main__":
    main()
