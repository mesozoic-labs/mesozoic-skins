"""Rehearsal only: the present model on the leg joints that skeleton.json recommends now, in a private clone.

    python body_from_evidence.py TREE            legs, hip width and toe base height from the evidence; the rest and all masses as today
    python body_from_evidence.py TREE --masses   also the masses, and trunk, neck, head and tail origins, from the evidence
    ... --shift=0.10                     and move the trunk's mass 0.10 m forward (0.47 of that reaches the whole animal)
    ... --tail=0.9                       and make the tail behind the hips slimmer: width and height x 0.9, mass x 0.81
    ... --thigh=77                       and give each thigh 77 kg, taken from the hip part (what movement.json advises for physics)

    ... --turn=2                         and turn both legs back by 2 degrees about the hip joints, toes flat (hip height follows)

TREE must hold the untouched build_anatomy.py. The skins are not reworked, so tests of the skin mean nothing.
Coarse on purpose: trunk and tail are stacks of ellipses through the 36 body stations, with the densities that
skeleton.json names (chest and belly 740, the rest 1060 kg/m3).
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
from derive_numbers import derive

T = Path(sys.argv[1]).resolve()
FULL = "--masses" in sys.argv
SHIFT = float(([a.split("=")[1] for a in sys.argv if a.startswith("--shift=")] or [0])[0])  # metres, of the trunk alone
TAIL = float(([a.split("=")[1] for a in sys.argv if a.startswith("--tail=")] or [1])[0])   # width and height, share
THIGH = float(([a.split("=")[1] for a in sys.argv if a.startswith("--thigh=")] or [0])[0])  # kg, each side
F = T / "environments/allosaurus_fragilis/scripts/build_anatomy.py"
XML = T / "environments/allosaurus_fragilis/anatomical/assets/allosaurus_fragilis_anatomical.xml"
s = F.read_text()
# EVIDENCE names a frozen copy of the evidence folder, e.g. W/evidence_0227 (state of 02:27 UTC, 28 December)
R = json.load(open(os.environ.get("EVIDENCE", "/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus") + "/skeleton.json"))["recommendation"]
J = {j["name"]: np.array(j["position"]) for j in R["joints"]}
S = {j["name"]: np.array(j["position"]) for j in R["spine_joints"]}
hip, knee, ankle, toe = J["hip"], J["knee"], J["ankle"], J["base of toe III (middle)"]
TURN = np.radians(float(([a.split("=")[1] for a in sys.argv if a.startswith("--turn=")] or [0])[0]))
if TURN:
    back = np.array([[np.cos(TURN), 0, np.sin(TURN)], [0, 1, 0], [-np.sin(TURN), 0, np.cos(TURN)]])  # what hangs down goes backward
    base = toe[2]
    knee, ankle, toe = (hip + back @ (p - hip) for p in (knee, ankle, toe))
    lift = np.array([0, 0, base - toe[2]])  # the toe base keeps its height above the ground
    hip, knee, ankle, toe = (p + lift for p in (hip, knee, ankle, toe))
    print(f"  legs turned back: toe base x {toe[0]:.4f}, hips {hip[2]:.4f} m")


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)


tup = lambda v: "(" + ", ".join(f"{c:.4g}" for c in v) + ")"
OLD = dict(FEMUR=(0.30, -0.015, -0.835), TIBIA=(-0.34, -0.035, -0.66), METATARSUS=(0.115, -0.01, -0.36))
TEXT = dict(FEMUR="(0.30, -0.015, -0.835)", TIBIA="(-0.34, -0.035, -0.66)", METATARSUS="(0.115, -0.01, -0.36)")
new = dict(FEMUR=knee - hip, TIBIA=ankle - knee, METATARSUS=toe - ankle)
for name, v in new.items():
    sub(f"{name} = {TEXT[name]}", f"{name} = ({v[0]:.4f}, {v[1]:.4f}, {v[2]:.4f})")
sub("HIP_Z = 1.8995", f"HIP_Z = {hip[2]:.4f}")
sub("(0, 0.25 * sign, 0)", f"(0, {hip[1]:.4f} * sign, 0)")


def turned(point, name):
    """A point of the segment: same share of its length, same offset from its line, side view turn only."""
    old, now = np.array(OLD[name]), new[name]
    k = np.linalg.norm(now) / np.linalg.norm(old)
    a = np.arctan2(old[0], -old[2]) - np.arctan2(now[0], -now[2])
    x, y, z = point
    share = z / old[2]
    c, d = np.cos(a), np.sin(a)
    return np.array([(x * c + z * d) * k, y - share * old[1] + share * now[1], (-x * d + z * c) * k])


for text, name in [("(0.106, 0.02, -0.27)", "FEMUR"), ("(-0.135, -0.014, -0.26)", "TIBIA"), ("(0.051, -0.005, -0.157)", "METATARSUS")]:
    sub(f"mirror({text}, sign)", f"mirror({tup(turned([float(c) for c in text.strip('()').split(',')], name))}, sign)")
for text, (p, q), name in [
    ("(0.03, 0.02 * sign, -0.09, 0.23, 0, -0.67)", ((0.03, 0.02, -0.09), (0.23, 0, -0.67)), "FEMUR"),
    ("(-0.045, 0, -0.1, -0.29, -0.025 * sign, -0.56)", ((-0.045, 0, -0.1), (-0.29, -0.025, -0.56)), "TIBIA"),
    ("(0, 0, -0.04, 0.09, -0.005 * sign, -0.28)", ((0, 0, -0.04), (0.09, -0.005, -0.28)), "METATARSUS"),
]:
    p, q = turned(p, name), turned(q, name)
    sub(text, f"({p[0]:.4f}, {p[1]:.4f} * sign, {p[2]:.4f}, {q[0]:.4f}, {q[1]:.4f} * sign, {q[2]:.4f})")
drop = toe[2] - 0.0445  # the foot's shapes reach as far below the toe base as the joint stands above the ground
sub('pos=".014 0 -.002"', f'pos=".014 0 {-0.002 - drop:.4f}"')
sub("z = -0.045 + radius", f"z = {-0.045 - drop:.4f} + radius")
sub("pos=vec((end[0], end[1] * sign, -0.045))", f"pos=vec((end[0], end[1] * sign, {-0.045 - drop:.4f}))")
sub('pos=".105 0 -.0445"', f'pos=".105 0 {-0.0445 - drop:.4f}"')
sub("5.6, (0.1, 0, -0.006)", f"5.6, (0.1, 0, {-0.006 - drop / 2:.4f})")
k = np.linalg.norm(new["METATARSUS"]) / np.linalg.norm(OLD["METATARSUS"])
sub("(-0.05, -0.10 * sign, -0.29)", f"({-0.05 * k:.3f}, {-0.10 * k:.3f} * sign, {-0.29 * k:.3f})")

if FULL:
    P = dict(R["weight"]["parts_kg"])
    # Until 02:27 UTC `parts_kg` held BOTH sides under the names "..._each". The volumes were right all along, so take each limb from them.
    P.update({k: v * 1060 for k, v in R["weight"]["parts_m3"].items() if k.endswith("_each")})
    if THIGH:
        P["hip_part"] -= 2 * (THIGH - P["thigh_each"])
        P["thigh_each"] = THIGH
    P["tail"] *= TAIL ** 2
    B = np.array(sorted((b["x"], b["top"], b["bottom"], b["half_width"]) for b in R["body_stations"]))
    x = np.linspace(B[0, 0], B[-1, 0], 4000)
    top, bottom, half = (np.interp(x, B[:, 0], B[:, i]) for i in (1, 2, 3))
    mid, high = (top + bottom) / 2, (top - bottom) / 2
    slim = np.where(x < S["tail 1"][0], TAIL, 1.0)
    half, high = half * slim, high * slim
    area = np.pi * half * high
    dx = x[1] - x[0]

    def part(lo, hi, mass, origin):
        """Center and inertia of a stack of ellipses between lo and hi, brought to `mass`, in a frame at `origin`."""
        i = (x >= lo) & (x < hi)
        rho = np.where(x[i] > 0.25, 740.0, 1060.0)
        m = area[i] * dx * rho
        raw = m.sum()
        m = m * mass / raw
        cx, cz = (m * x[i]).sum() / mass, (m * mid[i]).sum() / mass
        yy, zz, xx = (m * half[i] ** 2 / 4).sum(), (m * (high[i] ** 2 / 4 + (mid[i] - cz) ** 2)).sum(), (m * (x[i] - cx) ** 2).sum()
        print(f"  part {lo:+.2f} to {hi:+.2f}: {mass:.1f} kg (ellipses {raw:.1f}), center x {cx:+.3f} z {cz:.3f}")
        return mass, (cx - origin[0], 0, cz - origin[2]), (yy + zz, xx + zz, xx + yy)

    t1, t2 = S["tail 1"], S["tail 6"]
    neck, skull = S["neck 1 (base)"], S["skull on neck"]
    i = (x >= t2[0]) & (x < t1[0]); j = x < t2[0]
    share = area[j].sum() / (area[i].sum() + area[j].sum())
    arms = 2 * (P["upper_arm_each"] + P["forearm_each"] + P["hand_each"])
    trunk = part(t1[0], B[-1, 0], P["hip_part"] + P["chest_and_belly"] + arms, hip * [1, 0, 1])
    trunk = (trunk[0], (trunk[1][0] + SHIFT, 0, trunk[1][2]), trunk[2])
    tb = part(t2[0], t1[0], P["tail"] * (1 - share), t1)
    td = part(B[0, 0], t2[0], P["tail"] * share, t2)
    g3 = lambda v: tup(v)
    sub("621, (0.64, 0, 0.025), (88, 234, 218)", f"{trunk[0]:.1f}, {g3(trunk[1])}, {g3(trunk[2])}")
    o = neck - hip * [1, 0, 1]
    sub("(1.20, 0, 0.21), 104, (0.44, 0, 0.18), (2.3, 9.1, 8.5)", f"{g3(o)}, {P['neck']:.1f}, {g3((skull - neck) * [.45, 0, .5])}, (1.7, 5.7, 5.4)")
    o = skull - neck
    sub("(0.82, 0, 0.42), 61, (0.36, 0, 0.013), (1.7, 4.4, 4.1)", f"{g3(o)}, {P['head']:.1f}, (0.25, 0, -0.03), (0.9, 2.4, 2.2)")
    sub('pos=".40 0 .02" size=".42 .115 .15"'.replace('" size', '", size'), 'pos=".28 0 -.03", size=".31 .10 .15"')
    sub('pos=".84 0 .025"', 'pos=".6 0 -.026"')
    o = t1 - hip * [1, 0, 1]
    sub("(-0.52, 0, 0.15), 233, (-0.62, 0, -0.075), (8.3, 57, 55)", f"{g3(o)}, {tb[0]:.1f}, {g3(tb[1])}, {g3(tb[2])}")
    o = t2 - t1
    sub("(-1.53, 0, -0.135), 88, (-0.73, 0, -0.065), (1.5, 30.4, 30.1)", f"{g3(o)}, {td[0]:.1f}, {g3(td[1])}, {g3(td[2])}")
    sub('fromto="-.04 0 -.015 -1.43 0 -.14"', f'fromto="-.04 0 -.015 {o[0] + .1:.3f} 0 {o[2]:.3f}"')
    # legs: the evidence's masses, inertia in proportion to mass and length squared
    for text, name, key, length in (("139, mirror", "thigh", "thigh_each", "FEMUR"), ("35, mirror", "shin", "shank_each", "TIBIA"),
                                    ("8, mirror", "mt", "metatarsus_each", "METATARSUS"), ("5.6, (0.1", "foot", "toes_each", None)):
        head_, tail_ = text.split(", ")
        sub(text, f"{P[key]:.1f}, {tail_}")
    for text, mass_old, key, length in (("(9.3, 10.8, 4.0)", 139, "thigh_each", "FEMUR"), ("(2.15, 2.30, 0.90)", 35, "shank_each", "TIBIA"),
                                        ("(0.098, 0.128, 0.052)", 8, "metatarsus_each", "METATARSUS"), ("(0.028, 0.077, 0.092)", 5.6, "toes_each", None)):
        q = P[key] / mass_old * ((np.linalg.norm(new[length]) / np.linalg.norm(OLD[length])) ** 2 if length else 1)
        sub(text, tup([float(c) * q for c in text.strip("()").split(",")]))

F.write_text(s)
build = [sys.executable, str(F)]
subprocess.run(build, check=True, cwd=T)
n = derive(XML)
sub("left_hold = (445.91355, 995.32260, -898.16436, 1481.98689, 656.235045)", "left_hold = (" + ", ".join(f"{h:.5f}" for h in n["hold"]) + ")")
for old_kv, limit, now in zip((6390, 7510, 2970, 964, 313), (9500, 12500, 11000, 8500, 4000), n["kv3"]):
    sub(f"{limit}, {old_kv}),", f"{limit}, {now:g}),")
F.write_text(s)
subprocess.run(build, check=True, cwd=T)
n = derive(XML)
for q, v in n.items():
    print(f"  {q:8s}", np.round(v, 5).tolist() if hasattr(v, "__len__") else round(float(v), 5))
