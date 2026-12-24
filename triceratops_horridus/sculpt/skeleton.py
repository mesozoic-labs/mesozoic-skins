"""The skeleton: the scanned bones in their living pose, and the bodies and joints that will move the skin.

The bones are made from the scan of the mount of the Triceratops "Hatcher" (Smithsonian, CC0). Their pose follows the
joints in adult.json.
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
#: The axis of every kind of joint. A positive turn lowers what lies ahead and carries what hangs down backward.
AXES = dict.fromkeys(("pitch", "swing", "elbow", "wrist", "bend", "knee", "ankle"), "y")
AXES |= {"yaw": "z", "turn": "z", "roll": "x", "spread": "x", "tilt": "x"}


def turned(v, through, axis, turn, moved):
    """A bone turned by turn degrees about an axis through a place, and then moved by some mm."""
    x, y, z = np.array(axis, float) / np.linalg.norm(axis)
    cross, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), np.deg2rad(turn)
    rows = np.eye(3) + np.sin(a) * cross + (1 - np.cos(a)) * cross @ cross
    return (v - through) @ rows.T + through + moved


def body():
    """The bones of the left side and of the midline, without the head, in mm: {name: (vertices, triangles)}.

    They stand as adult.json tells. Two bones of the thumb are turned on the way: in the scan its hoof bone lies on its
    edge, as no hoof bone that carries weight does. That pose is chosen.
    """
    with np.load(HERE / "body_bones.npz", allow_pickle=False) as stored:
        d = dict(stored)
    v = d["low"] + d["size"] * d["v"].astype(float) / 65535
    v = np.split(v, np.cumsum(d["bone_v"])[:-1])
    f = np.split(d["f"].astype(int), np.cumsum(d["bone_f"])[:-1])
    bones = dict(zip(json.loads(str(d["names"])), zip(v, f)))
    for name, step in SPEC["hand"]["thumb"].items():
        bones[name] = turned(bones[name][0], **step), bones[name][1]
    return bones


def _core(around=32):
    """The bony core of the left brow horn.

    The horns of the scanned skull rise the least of six skulls. Only their thickness and length are used.
    """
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
    for name, stored in (("skull", parts_of_head.scan()), ("jaw", parts_of_head.jaw())):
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


def _joints(body, kind=None, mirrored=False):
    """The joints of a body: (name, axis, low, high) for each. Their names begin with that of the body, because MuJoCo
    wants every name only once."""
    out = []
    for name, (low, high) in SPEC["movement"]["limits"][kind or body].items():
        if mirrored and AXES[name] != "y":
            low, high = -high, -low
        out.append((f"{body}_{name}", AXES[name], low, high))
    return tuple(out)


def bodies():
    """The bodies of the rig, in meters. Limits are in degrees from the standing pose. Up and forward turn about -y.

    The section "movement" of adult.json holds the limits and where they come from. rigging.loaded() adds the masses.
    """
    at = {name: joint(name) / 1000 for name in entries("joints")}
    centra = {name: np.array((x, 0, z)) for name, (x, z) in SPEC["skeleton"]["centra"].items()}
    jaw = at["jaw_joint"] * (1, 0, 1)
    beak = head_frame()((-60, 0, 80)) / 1000
    opens = (("dentary_open", "y", 0, SPEC["mouth"]["opens"]),)
    made = {
        "trunk": Bone(None, (0, 0, at["hip"][2]), (), (((-0.55, 0, 1.85), (1.95, 0, 1.45), 0.70),)),
        "cervicals": Bone("trunk", centra["C7"], _joints("cervicals"), ((centra["C7"], at["head"], 0.42),)),
        "skull": Bone("cervicals", at["head"], _joints("skull"), ((at["head"], beak, 0.36),)),
        "dentary": Bone("skull", jaw, opens, ((jaw, beak - (0.1, 0, 0.12), 0.16),)),
    }
    tail = [centra["Ca1"], centra["Ca10"], centra["Ca22"], np.array((*SPEC["tail_tip"][:1], 0, SPEC["tail_tip"][1]))]
    for i in range(3):
        name, parent = f"caudals_{i + 1}", "trunk" if i == 0 else f"caudals_{i}"
        made[name] = Bone(parent, tail[i], _joints(name, "caudals"), ((tail[i], tail[i + 1], 0.3 - 0.1 * i),))
    for side, sign in (("left", 1), ("right", -1)):
        p = {name: place * (1, sign, 1) for name, place in at.items()}
        # Muscles hold the blade. It glides over the ribs and turns about a place in its upper third.
        p["blade"] = p["scapula_top"] + SPEC["movement"]["blade"]["turns_at"] * (p["shoulder"] - p["scapula_top"])
        limbs = [
            ("scapula", "trunk", "blade", "shoulder", 0.20),
            ("fore_upper", "scapula", "shoulder", "elbow", 0.24),
            ("fore_lower", "fore_upper", "elbow", "wrist", 0.17),
            ("manus", "fore_lower", "wrist", "mcp3", 0.17),
            ("fingers", "manus", "mcp3", "finger3_tip", 0.16),
            ("hind_upper", "trunk", "hip", "knee", 0.33),
            ("hind_lower", "hind_upper", "knee", "ankle", 0.21),
            ("pes", "hind_lower", "ankle", "mtp3", 0.20),
            ("toes", "pes", "mtp3", "toe3_tip", 0.20),
        ]
        for kind, parent, start, end, radius in limbs:
            parent, name = parent if parent == "trunk" else f"{side}_{parent}", f"{side}_{kind}"
            made[name] = Bone(parent, p[start], _joints(name, kind, sign < 0), ((p[start], p[end], radius),))
    return ordered(made)
