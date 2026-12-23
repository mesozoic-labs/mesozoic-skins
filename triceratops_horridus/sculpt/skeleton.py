"""The skeleton: the scanned bones in their living pose, and the bodies and joints that will move the skin.

The bones come from the mount of the Triceratops "Hatcher" (Smithsonian, CC0). Their pose follows the joints in adult.json.
"""

import json
from pathlib import Path

import numpy as np
from skimage.measure import marching_cubes

import head as parts_of_head
import horn
from sculptkit.rig import Bone, ordered
from spec import SPEC, entries, head_frame, joint

HERE = Path(__file__).resolve().parent


def body():
    """The bones of the left side and of the midline, without the head, in mm: {name: (vertices, triangles)}."""
    with np.load(HERE / "body_bones.npz", allow_pickle=False) as stored:
        d = dict(stored)
    v = d["low"] + d["size"] * d["v"].astype(float) / 65535
    v = np.split(v, np.cumsum(d["bone_v"])[:-1])
    f = np.split(d["f"].astype(int), np.cumsum(d["bone_f"])[:-1])
    return dict(zip(json.loads(str(d["names"])), zip(v, f)))


def _core(around=32):
    """The bony core of the left brow horn. The scanned cores are the flattest known and are not used."""
    at, diameter = np.array(SPEC["brow_horn"]["core"], float).T
    horn_line = horn.CONES["brow_horn"]()
    share = np.interp(at, horn_line.at, horn_line.long + horn_line.high) / diameter
    line = horn.Cone(horn_line.at, horn_line.center, horn_line.long, horn_line.high, horn_line.ahead, horn_line.up)
    turn = 2 * np.pi * np.arange(around) / around
    middle = np.stack([np.interp(at, line.at, line.center[:, k]) for k in range(3)], 1)[:, None]
    v = middle + (line(at[:, None], turn[None]) - middle) / share[:, None, None]
    n = np.arange(v.size // 3).reshape(v.shape[:2])
    a, b, c, d = n[:-1], np.roll(n, -1, 1)[:-1], np.roll(n, -1, 1)[1:], n[1:]
    sides = np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, d], -1)]).reshape(-1, 3)
    tip = np.stack([np.full(around, n.size), n[-1], np.roll(n[-1], -1)], -1)
    return np.vstack([v.reshape(-1, 3), middle[-1]]), np.vstack([sides, tip])


def head():
    """The skull, the bony cores of its brow horns and the lower jaw, both sides, as the living head is held."""
    out, frame = {}, head_frame()
    for name, stored in (("skull", parts_of_head.skull(whole=True)), ("jaw", parts_of_head.jaw())):
        d, spacing = stored["distance"], stored["spacing"]
        zero = int(round(-stored["origin"][1] / spacing))
        d = np.concatenate([d[:, :zero:-1], d[:, zero:]], axis=1)
        v, f, _, _ = marching_cubes(d, 0.0, spacing=(spacing,) * 3)
        v += stored["origin"] * (1, 0, 1) - (0, spacing * (stored["distance"].shape[1] - 1 - zero), 0)
        out[name] = frame(v), f
    v, f = _core()
    out["brow_horn_core_L"], out["brow_horn_core_R"] = (frame(v), f), (frame(v * (1, -1, 1)), f[:, ::-1])
    return out


def standing():
    """Every bone of the animal in mm: {name: (vertices, triangles)}."""
    out = {}
    for name, (v, f) in body().items():
        out[name] = v, f
        if name.endswith("_L"):
            out[name[:-1] + "R"] = v * (1, -1, 1), f[:, ::-1]
    return out | head()


def bodies():
    """The bodies of the rig, in metres. Limits are in degrees from the standing pose. Up and forward turn about -y."""
    at = {name: joint(name) / 1000 for name in entries("joints")}
    centra = {name: np.array((x, 0, z)) for name, (x, z) in SPEC["skeleton"]["centra"].items()}
    jaw = at["jaw_joint"] * (1, 0, 1)
    beak = head_frame()((-60, 0, 80)) / 1000
    made = {
        "trunk": Bone(None, (0, 0, at["hip"][2]), (), (((-0.55, 0, 1.85), (1.95, 0, 1.45), 0.70),)),
        "cervicals": Bone(
            "trunk", centra["C7"], (("pitch", "y", -10, 12), ("yaw", "z", -14, 14)), ((centra["C7"], at["head"], 0.42),)
        ),
        "skull": Bone(
            "cervicals",
            at["head"],
            (("pitch", "y", -28, 22), ("yaw", "z", -28, 28), ("roll", "x", -18, 18)),
            ((at["head"], beak, 0.36),),
        ),
        "dentary": Bone("skull", jaw, (("open", "y", 0, 22),), ((jaw, beak - (0.1, 0, 0.12), 0.16),)),
    }
    tail = [centra["Ca1"], centra["Ca10"], centra["Ca22"], np.array((*SPEC["tail_tip"][:1], 0, SPEC["tail_tip"][1]))]
    for i in range(3):
        limits = (("pitch", "y", -10, 10), ("yaw", "z", -16, 16))
        made[f"caudals_{i + 1}"] = Bone(
            "trunk" if i == 0 else f"caudals_{i}", tail[i], limits, ((tail[i], tail[i + 1], 0.3 - 0.1 * i),)
        )
    for side, sign in (("left", 1), ("right", -1)):
        flip = np.array((1, sign, 1))
        p = {name: place * flip for name, place in at.items()}
        out = (-6, 14) if sign > 0 else (-14, 6)  # A leg swings farther outward than inward.
        limbs = [
            (
                "fore_upper",
                "trunk",
                "shoulder",
                "elbow",
                (("swing", "y", -38, 30), ("spread", "x", *out), ("turn", "z", -14, 14)),
                0.24,
            ),
            ("fore_lower", "fore_upper", "elbow", "wrist", (("elbow", "y", -42, 26),), 0.17),
            ("manus", "fore_lower", "wrist", "mcp3", (("wrist", "y", -30, 65), ("tilt", "x", -12, 12)), 0.17),
            ("fingers", "manus", "mcp3", "finger3_tip", (("fingers", "y", -55, 25),), 0.16),
            (
                "hind_upper",
                "trunk",
                "hip",
                "knee",
                (("swing", "y", -34, 26), ("spread", "x", *out), ("turn", "z", -10, 10)),
                0.33,
            ),
            ("hind_lower", "hind_upper", "knee", "ankle", (("knee", "y", -22, 48),), 0.21),
            ("pes", "hind_lower", "ankle", "mtp3", (("ankle", "y", -38, 34), ("tilt", "x", -10, 10)), 0.20),
            ("toes", "pes", "mtp3", "toe3_tip", (("toes", "y", -55, 25),), 0.20),
        ]
        for name, parent, start, end, limits, radius in limbs:
            parent = parent if parent == "trunk" else f"{side}_{parent}"
            made[f"{side}_{name}"] = Bone(parent, p[start], limits, ((p[start], p[end], radius),))
    return ordered(made)
