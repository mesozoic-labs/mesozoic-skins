"""A stick model of a heavy two-legged hunter: bones with masses, and the skin of its left foot. Meters, kg."""

import numpy as np

from sculptkit import biped, rig, walk
from sculptkit.joints import joints

import os

HIP, OUT = 1.60, 0.18
if os.environ.get("STEEP") == "2":  # The leg of the evidence as it stands: its hips are 1.62 m high.
    HIP, THIGH, SHANK, FOOT = 1.623, 0.675, 0.695, 0.325
    LEAN = np.deg2rad((25.0, -25.0, 13.0))
elif os.environ.get("STEEP"):  # The angles of the evidence, with bones that fit under the same hip.
    THIGH, SHANK, FOOT = 0.80 * 0.934, 0.66 * 0.934, 0.34 * 0.934
    LEAN = np.deg2rad((25.0, -23.0, 15.0))
else:
    THIGH, SHANK, FOOT = 0.80, 0.66, 0.34
    LEAN = np.deg2rad((28.0, -32.0, 33.0))  # From upright, the lower end ahead: thigh, shin, foot.
#: Each toe: where its root lies from that of the middle toe, its length, how far along it bends, and where it points.
TOES = {"3": ((0, 0), 0.36, 0.45, 0), "2": ((-0.03, -0.065), 0.27, 0.5, -18), "4": ((-0.04, 0.065), 0.27, 0.5, 22)}
LEG = biped.Leg(
    bones=("thigh", "shin", "foot"),
    joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt"),
    effort=(2, 2, 2, 1, 1.5, 1, 0.6),
    digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")),
)
NECK = tuple(f"neck_{i}" for i in range(1, 5))
TAIL = tuple(f"tail_{i}" for i in range(1, 11))
NAMES = walk.Names(legs={"hind": LEG}, neck=NECK, tail=TAIL, head="skull")
LIMITS = {
    "thigh": {"swing": (-45, 50), "spread": (-12, 25), "turn": (-20, 20)},
    "shin": {"knee": (-35, 70)},
    "foot": {"ankle": (-60, 45), "tilt": (-15, 15)},
    "toe": {"bend": (-85, 45)},
    "tip": {"bend": (-60, 45)},
    "neck": {"yaw": (-20, 20), "pitch": (-20, 20)},
    "skull": {"yaw": (-30, 30), "pitch": (-30, 30), "roll": (-20, 20)},
    "tail": {"yaw": (-10, 10), "pitch": (-8, 8)},
}


def _leg():
    """The joints of the left leg and the ends of its toes in the sculpture."""
    at, place = {}, np.array((0, OUT, HIP))
    for name, length, lean in zip(LEG.bones, (THIGH, SHANK, FOOT), LEAN):
        at[name] = place
        place = place + length * np.array((np.sin(lean), 0, -np.cos(lean)))
    ends = {}
    for toe, (off, length, part, points) in TOES.items():
        a, way = np.deg2rad(points), np.array((np.cos(np.deg2rad(points)), np.sin(np.deg2rad(points)), 0))
        root = place + (*off, 0.0)
        middle = root + part * length * way
        middle[2] = 0.036
        end = root + length * way
        end[2] = 0.02
        at[f"toe_{toe}"], at[f"tip_{toe}"], ends[toe] = root, middle, end
    return at, ends


def bones():
    """{name: rig.Bone}."""
    out = {"trunk": rig.Bone(None, (0, 0, HIP), (), (), 840, (0.36, 0, -0.10), (1.6, 0.6, 0.9))}
    parent, place = "trunk", np.array((1.15, 0, HIP + 0.18))
    for name, slope in zip(NECK, np.deg2rad((45, 38, 25, 8))):
        way = np.array((np.cos(slope), 0, np.sin(slope)))
        out[name] = rig.Bone(parent, tuple(place), joints(name, LIMITS["neck"]), (), 25, tuple(0.12 * way), (0.26, 0.26, 0.4))
        parent, place = name, place + 0.24 * way
    out["skull"] = rig.Bone(parent, tuple(place), joints("skull", LIMITS["skull"]), (), 60, (0.35, 0, -0.10), (0.8, 0.25, 0.35))
    parent, x, weights = "trunk", -0.45, np.linspace(1, 0.12, 10) ** 1.5
    for name, mass in zip(TAIL, 240 * weights / weights.sum()):
        out[name] = rig.Bone(parent, (x, 0, HIP + 0.02), joints(name, LIMITS["tail"]), (), mass, (-0.18, 0, 0), (0.36, 0.3 * (mass / 50) ** 0.5, 0.3 * (mass / 50) ** 0.5))
        parent, x = name, x - 0.36
    at, ends = _leg()
    for side, way in (("left", 1), ("right", -1)):
        def add(name, parent, mass, middle, size):
            kind = name.split("_")[0]
            place = at[name] * (1, way, 1)
            limits = joints(f"{side}_{name}", LIMITS[kind], mirrored=way < 0)
            out[f"{side}_{name}"] = rig.Bone(parent, tuple(place), limits, (), mass, tuple(np.asarray(middle) * (1, way, 1)), size)
        half = {a: (at[b] - at[a]) / 2 for a, b in (("thigh", "shin"), ("shin", "foot"), ("foot", "toe_3"))}
        add("thigh", "trunk", 130, 0.9 * half["thigh"], (0.35, 0.25, 0.8))
        add("shin", f"{side}_thigh", 35, 0.8 * half["shin"], (0.2, 0.16, 0.65))
        add("foot", f"{side}_shin", 10, half["foot"], (0.12, 0.12, 0.34))
        for toe in TOES:
            add(f"toe_{toe}", f"{side}_foot", 1.1, (at[f"tip_{toe}"] - at[f"toe_{toe}"]) / 2, (0.15, 0.06, 0.06))
            add(f"tip_{toe}", f"{side}_toe_{toe}", 0.57, (ends[toe] - at[f"tip_{toe}"]) / 2, (0.15, 0.05, 0.05))
    return rig.ordered(out)


def skin():
    """Places all over the left foot, {bone: places}: pads that are flat below, and claws that touch the ground."""
    at, ends = _leg()
    rng, out = np.random.default_rng(1), {}

    def rod(a, b, thick, thin, count=1500):
        s, turn = rng.random(count), 2 * np.pi * rng.random(count)
        way = (b - a) / np.linalg.norm(b - a)
        across = np.cross((0, 0, 1), way)
        across /= np.linalg.norm(across)
        up = np.cross(way, across)
        r = thick + (thin - thick) * s
        v = a + s[:, None] * (b - a) + (r * np.cos(turn))[:, None] * across + (r * np.sin(turn))[:, None] * up
        v[:, 2] = np.maximum(v[:, 2], 0)
        return v

    ankle, root = at["foot"], at["toe_3"]
    # Below its joint the foot has a pad that reaches 6 cm behind it.
    out["foot"] = np.vstack([rod(ankle, root, 0.055, 0.05), rod(root - (0.05, 0.05, 0), root + (-0.05, 0.05, 0), 0.05, 0.05)])
    for toe in TOES:
        a, b, c = at[f"toe_{toe}"], at[f"tip_{toe}"], ends[toe]
        claw = c + 0.35 * (c - b)
        claw[2] = 0.004
        out[f"toe_{toe}"] = rod(a, b, 0.05, 0.038)
        out[f"tip_{toe}"] = np.vstack([rod(b, c, 0.038, 0.022), rod(c, claw, 0.018, 0.003, 400)])
    return out
