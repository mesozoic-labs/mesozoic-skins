"""Which horn there is besides the plates and what colors it has: both halves of the beak, the four spikes, the hooves.

The kit paints it: see its fibers.py. All colors are chosen.
"""

import numpy as np

import beak
import feet
import hide
import plates
from adult import SPEC, head_frame
from colors import TONE
from sculptkit import fibers, surface
from sculptkit.fibers import Piece
from sculptkit.pattern import mix, noise, shade

BEAK = TONE["beak"], TONE["beak_edge"]


def _spike(t):
    """Brown at the foot, pale in the middle and dark at the tip."""
    foot, middle, tip = (TONE[f"spike_{name}"] for name in ("base", "middle", "tip"))
    return shade(t, [(0.0, 0.92 * foot), (0.16, foot), (0.36, middle), (0.62, middle), (0.86, tip), (1.0, 0.9 * tip)])


#: The patterns of the kit fit a horn 90 cm long and a beak 25 cm long.
KINDS = (
    Piece(BEAK, middle=True, beak=True, size=0.36),
    Piece(BEAK, middle=True, beak=True, size=0.36),
    *(Piece(_spike, size=0.55) for _ in range(4)),
)


def _cutting(name):
    """The cutting edge of a beak on the left side."""
    c = SPEC["beak"][name]
    if name == "upper":
        return np.array(c["rim"]["edge"], float)
    edge = np.array(SPEC["beak"]["upper"]["rim"]["edge"], float)  # The lower one closes inside the upper one.
    x, z = np.array(c["top"], float).T
    order = np.argsort(x)
    return np.column_stack([edge[:, 0] - 3, 0.8 * edge[:, 1], np.interp(edge[:, 0] - 3, x[order], z[order])])


def horn_places(v, number):
    """What fibers.Horn has to know of each vertex: a dict with one value per vertex under each name."""
    side = np.where(v[:, 1] < 0, -1.0, 1.0)
    out = {name: np.zeros(len(v)) for name in ("side", "along", "left", "ahead", "up", "wide")} | {
        "piece": number * 1.0
    }
    local = head_frame().back(v * np.column_stack([1 + 0 * side, side, 1 + 0 * side]))
    for k, name in enumerate(beak.BOX):
        own, line = number == k, _cutting(name)
        p = local[own]
        out["side"][own], out["wide"][own] = side[own], 30
        out["along"][own] = -beak.beside(name, p[:, 0], p[:, 2])
        out["left"][own] = surface.from_segments(p, line[:-1], line[1:])[0].min(1)
        out["ahead"][own], out["up"][own] = -(p[:, 0] + 40), p[:, 2]
    for k in range(2, 6):
        own, one, sign = number == k, plates.spikes()[(k - 2) // 2], 1 if k % 2 == 0 else -1
        at, ahead, up, wide = one.cone.find(v[own] * (1, sign, 1))
        out["side"][own], out["along"][own], out["left"][own] = sign, at - one.c["edge"], one.cone.at[-1] - at
        out["ahead"][own], out["up"][own], out["wide"][own] = ahead, up, wide
    length = np.maximum(np.hypot(out["ahead"], out["up"]), 1e-6)
    out["ahead"], out["up"] = out["ahead"] / length, out["up"] / length
    return out


def horn_charts(v, f, places):
    """Every piece is cut lengthwise into two halves that lie flat."""
    n, piece = surface.normals(v, f)[f].mean(1), places["piece"][f[:, 0]].astype(int)
    half = np.where(piece < 2, places["side"][f].mean(1) > 0, n[:, 2] > 0)
    return 2 * piece + half, np.array([1.5, 1.4, 1.0, 1.0, 1.0, 1.0])[piece]


def horn_painter():
    return fibers.Horn(KINDS, head_frame().back, polish=TONE["spike_tip"], shade=TONE["collar"], dust=TONE["dust"])


def hoof_places(v, f):
    return fibers.hoof_places(v, f, [one for part in feet.PARTS for one in feet.digits(part).values()])


class Hooves:
    """The painter of the hooves: worn horn of the kit, and the same mud on it as on the skin beside it, but dry."""

    def __init__(self):
        self.horn = fibers.Hoof(TONE["hoof"], TONE["hoof_rim"], TONE["mud_dry"], TONE["mud_wet"], size=0.75)

    def __call__(self, spot):
        out, p = self.horn(spot), np.asarray(spot.p, np.float32)
        # The grooves are deeper than those of the kit, and dust lies in them.
        worn = 1.4 * out["relief"]
        color, relief, _ = hide.muddy(p, spot.n, out["color"], worn, out["rough"], clings=0.4)
        # Dry mud does not shine. Only the upper edge does, faintly, where it is rubbed clean.
        clean = surface.step(spot.high, 0.65, 1.05)
        dust = (0.45 - 0.27 * clean) * surface.step(noise(p, 26, 3, 95) - worn, -0.5, 0.6)
        color, rough = mix(color, TONE["mud_dry"], dust), 0.86 - 0.30 * clean
        # Dirt stays in the angle between horn and skin. So each hoof can be told from its toe.
        angle = np.exp(-(((spot.behind + 0.04 * noise(p, 14, 2, 93) - 0.96) / 0.08) ** 2))
        return out | {"color": color * (1 - 0.55 * angle)[:, None], "relief": relief - 0.6 * angle, "rough": rough}
