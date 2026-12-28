"""The skeleton of the evidence as a stick model with the same names as stick.py: joints, masses and the sole of the
left foot come from skeleton.json and surface.json. Meters, kg."""

import json
import os
from pathlib import Path

import numpy as np

from sculptkit import biped, rig, walk
from sculptkit.joints import joints

E = Path("/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus")
BONES = json.loads((E / "skeleton.json").read_text())["recommendation"]
AT = {row["name"]: np.array(row["position"], float) for row in BONES["joints"]}
SPINE = {row["name"]: np.array(row["position"], float) for row in BONES["spine_joints"]}
FLESH = {toe: rows for toe, rows in BONES["limb_slices"]["toes"].items() if isinstance(rows, list)}
#: Which real joint of each toe becomes the middle one in the rig.
MIDDLE = dict(zip("324", map(int, os.environ.get("MIDDLE", "1,1,2").split(","))))
ROMAN = {"2": "II", "3": "III", "4": "IV"}

LEG = biped.Leg(
    bones=("thigh", "shin", "foot"),
    joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt"),
    effort=(2, 2, 2, 1, 1.5, 1, 0.6),
    digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")),
)
NECK = tuple(f"neck_{i}" for i in range(1, 6))
TAIL = tuple(f"tail_{i}" for i in range(1, 1 + sum(name.startswith("tail") for name in SPINE)))
NAMES = walk.Names(legs={"hind": LEG}, neck=NECK, tail=TAIL, head="skull")
LIMITS = {
    "thigh": {"swing": (-45, 50), "spread": (-15, 25), "turn": (-20, 20)},
    "shin": {"knee": (-45, 70)},
    "foot": {"ankle": (-60, 45), "tilt": (-15, 15)},
    "toe": {"bend": (-85, 45)},
    "tip": {"bend": (-60, 45)},
    "neck": {"yaw": (-15, 15), "pitch": (-15, 15)},
    "skull": {"yaw": (-30, 30), "pitch": (-30, 30), "roll": (-20, 20)},
    "tail": {"yaw": (-10, 10), "pitch": (-8, 8)},
}
HIP = AT["hip"][2]
THIGH, SHANK, FOOT = (float(np.linalg.norm(AT[b] - AT[a])) for a, b in (("hip", "knee"), ("knee", "ankle"), ("ankle", "base of toe III (middle)")))


def _toe(name):
    return [np.array(row["centre"], float) for row in FLESH[ROMAN[name]]]


def _leg():
    at, ends = {"thigh": AT["hip"], "shin": AT["knee"], "foot": AT["ankle"]}, {}
    for toe, middle in MIDDLE.items():
        row = _toe(toe)
        at[f"toe_{toe}"], at[f"tip_{toe}"], ends[toe] = row[0], row[middle], row[-1]
        if os.environ.get("LEVEL"):  # All roots of the toes as high as that of toe III.
            at[f"toe_{toe}"] = row[0] * (1, 1, 0) + (0, 0, _toe("3")[0][2])
    return at, ends


def _trunk():
    """How heavy the stiff part of the body is and where its middle lies, from the sections of the evidence."""
    kg = BONES["weight"]["parts_kg"]
    rows = sorted(BONES["body_stations"], key=lambda r: r["x"])
    x, area, high = (np.array(a) for a in zip(*((r["x"], r["half_width"] * (r["top"] - r["bottom"]), (r["top"] + r["bottom"]) / 2) for r in rows)))
    out = []
    for part, low, up in (("hip_part", -0.29, 0.30), ("chest_and_belly", 0.30, 1.50)):
        fine = np.linspace(low, up, 400)
        a, z = np.interp(fine, x, area), np.interp(fine, x, high)
        out.append((kg[part], (a * fine).sum() / a.sum(), (a * z).sum() / a.sum()))
    arms = kg["upper_arm_each"] + kg["forearm_each"] + kg["hand_each"]
    out.append((arms, 1.27, 1.2))
    out = np.array(out)
    return out[:, 0].sum(), (out[:, :1] * out[:, 1:]).sum(0) / out[:, 0].sum()


def bones():
    """{name: rig.Bone}. The rows "..._each" of the evidence hold both sides together."""
    kg = BONES["weight"]["parts_kg"]
    mass, (x, z) = _trunk()
    out = {"trunk": rig.Bone(None, (0, 0, HIP), (), (), mass, (x, 0, z - HIP), (1.6, 0.6, 0.9))}
    row = [SPINE[n] for n in ("neck 1 (base)", "neck 2", "neck 3", "neck 4", "neck 5", "skull on neck")]
    long = np.array([np.linalg.norm(b - a) for a, b in zip(row, row[1:])])
    weigh, parent = long * np.linspace(1.5, 0.8, 5), "trunk"
    for name, a, b, w in zip(NECK, row, row[1:], weigh / weigh.sum()):
        out[name] = rig.Bone(parent, tuple(a), joints(name, LIMITS["neck"]), (), kg["neck"] * w, tuple((b - a) / 2), (0.26, 0.26, 0.4))
        parent = name
    out["skull"] = rig.Bone(parent, tuple(row[-1]), joints("skull", LIMITS["skull"]), (), kg["head"], (0.27, 0, -0.08), (0.7, 0.25, 0.3))
    names = [n for n in SPINE if n.startswith("tail")]
    row = [SPINE[n] for n in names] + [np.array(BONES["main_numbers"]["tail_tip"])]
    long = np.array([np.linalg.norm(b - a) for a, b in zip(row, row[1:])])
    along = -np.array([(a[0] + b[0]) / 2 for a, b in zip(row, row[1:])])
    stations = np.array([(r["x"], r["half_width"] * (r["top"] - r["bottom"])) for r in BONES["body_stations"]])
    stations = stations[np.argsort(stations[:, 0])]
    weigh, parent = long * np.interp(-along, *stations.T), "trunk"
    for name, a, b, w in zip(TAIL, row, row[1:], weigh / weigh.sum()):
        m = max(kg["tail"] * w, 0.3)  # The last piece ends in a point.
        out[name] = rig.Bone(parent, tuple(a), joints(name, LIMITS["tail"]), (), m, tuple((b - a) / 2), (0.36, 0.3 * (m / 50) ** 0.5, 0.3 * (m / 50) ** 0.5))
        parent = name
    at, ends = _leg()
    for side, way in (("left", 1), ("right", -1)):
        def add(name, parent, mass, middle, size):
            kind = name.split("_")[0]
            limits = joints(f"{side}_{name}", LIMITS[kind], mirrored=way < 0)
            out[f"{side}_{name}"] = rig.Bone(parent, tuple(at[name] * (1, way, 1)), limits, (), mass, tuple(np.asarray(middle) * (1, way, 1)), size)
        half = {a: (at[b] - at[a]) / 2 for a, b in (("thigh", "shin"), ("shin", "foot"), ("foot", "toe_3"))}
        add("thigh", "trunk", kg["thigh_each"] / 2, 0.9 * half["thigh"], (0.35, 0.25, 0.8))
        add("shin", f"{side}_thigh", kg["shank_each"] / 2, 0.8 * half["shin"], (0.2, 0.16, 0.65))
        add("foot", f"{side}_shin", kg["metatarsus_each"] / 2, half["foot"], (0.12, 0.12, 0.34))
        for toe in MIDDLE:
            add(f"toe_{toe}", f"{side}_foot", kg["toes_each"] / 9, (at[f"tip_{toe}"] - at[f"toe_{toe}"]) / 2, (0.15, 0.06, 0.06))
            add(f"tip_{toe}", f"{side}_toe_{toe}", kg["toes_each"] / 18, (ends[toe] - at[f"tip_{toe}"]) / 2, (0.15, 0.05, 0.05))
    return rig.ordered(out)


TOES = {t: None for t in MIDDLE}


def skin():
    """Places on the left foot, {bone: places}: the pads of the evidence, flat on the ground, the flesh over them, and
    the claws, whose tips touch the ground."""
    at, ends = _leg()
    out = {k: [] for k in ("foot", *(f"toe_{t}" for t in MIDDLE), *(f"tip_{t}" for t in MIDDLE))}
    pads = json.loads((E / "surface.json").read_text())["outlines"]["pads_left_foot_of_this_animal"]["polygons"]
    # The drawing of the sole starts at the heel. Its joint III-1 lies over the middle of the pad III_1.
    zero = _toe("3")[1][:2] - np.array(next(p for p in pads if p["id"] == "III_1")["centre_mm"]) / 1000
    for pad in pads:
        edge = np.array(pad["points"]) / 1000 + zero
        mid = edge.mean(0)
        toe, number = pad["id"].split("_")
        toe = {v: k for k, v in ROMAN.items()}[toe]
        for share, z in ((0, 0), (0.5, 0), (0.85, 0), (0.95, 0.004), (1.0, 0.014), (1.0, 0.028)):
            p = np.column_stack([mid + share * (edge - mid), np.full(len(edge), z)])
            if pad["id"] == "IV_1":
                out["foot"].append(p)
            else:  # Before or behind the joint in the middle of the toe.
                a, b, c = at[f"toe_{toe}"], at[f"tip_{toe}"], ends[toe]
                beyond = (p - b) @ (c - a) > 0
                out[f"tip_{toe}"].append(p[beyond]); out[f"toe_{toe}"].append(p[~beyond])
    for toe in MIDDLE:  # The tips of the claws, blunt, with their horn a little beyond the bone.
        way = ends[toe] - at[f"tip_{toe}"]
        way = way * (1, 1, 0) / np.linalg.norm(way[:2])
        turn = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        side = np.array((-way[1], way[0], 0))
        tip = ends[toe] * (1, 1, 0) + 0.012 * way + (0, 0, 0.007)
        out[f"tip_{toe}"].append(np.vstack([tip - k * way + r * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * np.array((0, 0, 1))) for k, r in ((0, 0.004), (0.006, 0.007), (0.03, 0.007))]))
    return {k: np.vstack(v) for k, v in out.items()}


if __name__ == "__main__":
    at, ends = _leg()
    print("bones of the leg", round(THIGH, 3), round(SHANK, 3), round(FOOT, 3), "sum", round(THIGH + SHANK + FOOT, 3))
    print("middle joints ahead", {t: round(float(at[f"tip_{t}"][0]), 3) for t in MIDDLE})
    model_bones = bones()
    m = np.array([b.mass for b in model_bones.values()]); c = np.array([np.array(b.at) + b.middle for b in model_bones.values()])
    print("mass", m.sum().round(1), "center", ((m[:, None] * c).sum(0) / m.sum()).round(3), "evidence", BONES["weight"]["centre_of_mass_ahead_of_hip_m"])
    print({k: (len(v), v.min(0).round(3).tolist(), v.max(0).round(3).tolist()) for k, v in skin().items()})
