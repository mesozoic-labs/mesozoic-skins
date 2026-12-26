"""Which horn there is and what colors it has: brow, nose and cheek horns, both halves of the beak, and the hooves.

The kit paints it: see its fibers.py.
"""

import numpy as np

import horn
from colors import TONE
from sculptkit import fibers, surface
from sculptkit.fibers import Piece
from sculptkit.pattern import mix
from sculptkit.surface import step
from spec import SPEC, foot_frame, head_frame

BEAK = TONE["beak"], TONE["beak_edge"]


def _long_horn(t):
    color = mix(TONE["horn_root"], TONE["horn_middle"], step(t, 0.14, 0.46))
    return mix(color, TONE["horn_tip"], step(t, 0.46, 0.82))


def _nose_horn(t):
    return mix(TONE["cap"], TONE["horn_middle"], step(t, 0.2, 0.9))


def _cheek_horn(t):
    return mix(TONE["cap"], TONE["horn_middle"], 0.7 * step(t, 0.1, 0.9))


KINDS = {
    "brow_horn": Piece(_long_horn),
    "nose_horn": Piece(_nose_horn, middle=True),
    "cheek_horn": Piece(_cheek_horn),
    "upper_beak": Piece(BEAK, middle=True, beak=True),
    "lower_beak": Piece(BEAK, middle=True, beak=True),
}
PIECES = tuple(KINDS)


def horn_places(v, f):
    """What fibers.Horn has to know of each vertex: a dict with one value per vertex under each name."""
    count, label = surface.pieces(f, len(v))
    local = head_frame().back(v)
    side = np.where(local[:, 1] < 0, -1.0, 1.0)
    local[:, 1] = np.abs(local[:, 1])
    out = {name: np.zeros(len(v)) for name in ("piece", "side", "along", "left", "ahead", "up", "wide")}
    cones = {name: make() for name, make in horn.CONES.items()}
    middles = {name: cone.center[len(cone.center) // 2] for name, cone in cones.items()}
    middles |= {"upper_beak": np.array((-120.0, 0, 90)), "lower_beak": np.array((-240.0, 0, -80))}
    for k in range(count):
        own = label == k
        p = local[own]
        name = min(PIECES, key=lambda n: np.linalg.norm(p.mean(0) * (1, not KINDS[n].middle, 1) - middles[n]))
        out["piece"][own] = PIECES.index(name)
        out["side"][own] = side[own] if KINDS[name].middle else np.sign(v[own, 1].mean())
        if name in cones:
            at, out["ahead"][own], out["up"][own], out["wide"][own] = cones[name].find(p)
            out["along"][own] = at - SPEC[name]["collar"]["edge"]
            out["left"][own] = cones[name].at[-1] - at
            if name == "nose_horn":  # It has no mirror image either.
                out["up"][own] *= side[own]
        else:
            outline = horn.SEAMS[0 if name == "upper_beak" else 1]
            edge = horn.UPPER_EDGE if name == "upper_beak" else horn.LOWER_EDGE
            out["along"][own] = surface.from_segments(p[:, [0, 2]], outline[:-1], outline[1:])[0].min(1)
            drop = -SPEC["beak"]["edge"][0] if name == "upper_beak" else SPEC["beak"]["edge"][1]
            line = edge[:, :3] + np.array((0, 0, 1.0)) * drop * edge[:, 3:]
            out["left"][own] = surface.from_segments(p, line[:-1], line[1:])[0].min(1)
            out["ahead"][own], out["up"][own] = -(p[:, 0] + 200), p[:, 2] - 60
            out["wide"][own] = 100
    length = np.maximum(np.hypot(out["ahead"], out["up"]), 1e-6)
    out["ahead"], out["up"] = out["ahead"] / length, out["up"] / length
    return out


def horn_charts(v, f, places):
    """Every piece is cut lengthwise into two halves that lie flat."""
    n = surface.normals(v, f)
    local = head_frame().back(v + n) - head_frame().back(v)
    piece, side = places["piece"][f[:, 0]].astype(int), places["side"][f].mean(1)
    face = local[f].mean(1)
    half = face[:, 1] * side > 0
    half = np.where(np.isin(piece, (1, 3, 4)), side > 0, half)
    label = 4 * piece + 2 * (side > 0) * np.isin(piece, (0, 2)) + half
    return label, np.array([1.0, 1.3, 1.3, 1.45, 1.35])[piece]


def horn_painter():
    return fibers.Horn(
        tuple(KINDS.values()), head_frame().back, polish=TONE["horn_middle"], shade=TONE["groove"], dust=TONE["dust"]
    )


def hoof_places(v, f):
    feet = [(foot_frame(part), SPEC[part]["digits"].values()) for part in ("hind_foot", "hand")]
    return fibers.hoof_places(v, f, [(frame, digit) for frame, digits in feet for digit in digits])


def hoof_painter():
    return fibers.Hoof(TONE["hoof"], worn=TONE["beak_edge"], mud=TONE["dust"], shade=TONE["groove"])
