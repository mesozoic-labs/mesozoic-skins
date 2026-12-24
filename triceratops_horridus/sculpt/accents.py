"""The places on the hide that are not covered with ordinary scales: horn caps on the frill's edge, lids, lips, nostrils.

places() works out once for each vertex how far it lies from each of them, in mm. paint() turns that into pictures.
"""

import numpy as np

import face
import head
from colors import TONE
from sculptkit import surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step
from spec import SPEC

#: How far the caps of horn reach from the edge of the frill onto its faces, in mm.
CAP_REACH = 44.0
FAR = 1e3


def _caps(local, side):
    """The horn cap each place belongs to: how far inside its border, how far along the rim and out from it, and which."""
    best, which = np.full((len(local), 3), -FAR), np.zeros(len(local))
    for own, k, p, axes, half, stand in head.caps(head.skull()):
        along, out, through = (axes @ (local - p).T).astype(float)
        out -= stand
        # The cap is highest in its middle and runs out toward its ends, with a wavy lower border.
        wave = 5 * noise(local * np.column_stack([1 + 0 * side, side, 1 + 0 * side]) + 77 * k, 40, 2, 41 + k)
        share = np.clip(np.abs(along) / half, 0, 1)
        inside = out + CAP_REACH * np.sqrt(1 - share**2.4) + wave
        inside = np.minimum(inside, 1.2 * (half - 5 - np.abs(along)))
        inside[(np.abs(through) > 75) | (side != own)] = -FAR
        better = inside > best[:, 0]
        # The first one lies across the midline and runs on from the left half to the right.
        best[better] = np.column_stack([inside, along * np.where(k == 0, side, 1), out])[better]
        which[better] = k
    return best, which


def places(q, points):
    """What the painter has to know at each vertex. points are the vertices on their own side of the animal."""
    local = q.head
    out = {name: np.full(len(local), FAR) for name in ("lid", "lip", "nose", "slit")}
    out |= {
        "cap": np.full(len(local), -FAR),
        "cap_along": np.zeros(len(local)),
        "cap_out": np.zeros(len(local)),
        "cap_which": np.zeros(len(local)),
    }
    near = np.flatnonzero(points[:, 0] > 2150)
    p = local[near]
    out["lid"][near] = np.linalg.norm(p - face.EYE, axis=1) - face.EYE_RADIUS
    lip = face.LIP[:, [0, 2]]
    away = surface.from_segments(p[:, [0, 2]], lip[:-1], lip[1:])[0].min(1)
    out["lip"][near] = np.where(p[:, 1] > 40, away, FAR)
    out["nose"][near] = np.linalg.norm((p - face.NOSTRIL)[:, [0, 2]], axis=1)
    side = np.where(points[near, 1] < 0, -1.0, 1.0)
    for own, name in face.SIDES:
        line, mine = face.slit(name)[:, [0, 2]], (side == own) & (p[:, 1] > 200)
        out["slit"][near[mine]] = surface.from_segments(p[mine][:, [0, 2]], line[:-1], line[1:])[0].min(1)
    c = SPEC["folds"]["vent"]
    along = np.clip(points[:, 0], c["to"], c["from"])
    under = points[:, 2] < c["under"] + 150
    out["vent"] = np.where(under, np.hypot(points[:, 0] - along, points[:, 1]), FAR)
    rear = p[:, 0] < -1060
    best, which = _caps(p[rear], side[rear])
    for name, values in zip(("cap", "cap_along", "cap_out"), best.T):
        out[name][near[rear]] = values
    out["cap_which"][near[rear]] = which
    return {name: values.astype(np.float32) for name, values in out.items()}


def _paint_caps(p, spot, color, relief, rough):
    """Worn horn on the edge of the frill, its fibers running outward."""
    use = np.flatnonzero(spot.cap > -9)
    if not len(use):
        return
    inside, along, out, p = spot.cap[use], spot.cap_along[use], spot.cap_out[use], p[use]
    which = np.rint(spot.cap_which[use])
    seed = 23.0 * which + 7 * ((p[:, 1] > 0) & (which > 0))
    fine = noise(np.column_stack([along, out / 11, seed]).astype(np.float32), 2.8, 2, 42)
    coarse = noise(np.column_stack([along, out / 8, seed + 9]).astype(np.float32), 9, 2, 43)
    broad = noise(p, 34, 3, 44)
    rings = noise(np.column_stack([out + 0.0014 * along**2 + 3 * broad, seed, 0 * out]).astype(np.float32), 7, 2, 45)
    tone = mix(np.tile(0.80 * TONE["cap"], (len(use), 1)), 1.16 * TONE["cap"], step(out, -34, 2))
    tone = tone * (0.72 + 0.22 * ((0.618 * seed) % 1))[:, None]  # No two caps are alike.
    tone = tone * (1 + 0.13 * fine + 0.17 * coarse + 0.14 * broad + 0.08 * rings)[:, None]
    worn = step(noise(p, 13, 2, 46) + 0.6 * step(out, -9, 3), 0.55, 0.8)
    tone = mix(tone, 1.25 * TONE["cap"], 0.5 * worn)
    dirt = np.exp(-((np.maximum(inside, 0) / 4.5) ** 1.5))
    tone = mix(tone, 0.8 * TONE["groove"], 0.62 * dirt)
    share = step(inside, -1.2, 1.2)
    color[use] = mix(color[use], tone, share)
    height = 2.6 * step(inside, 0, 9) + 0.22 * fine + 0.34 * coarse + 0.45 * broad + 0.26 * rings - 0.5 * worn
    relief[use] = relief[use] * (1 - share) + height * share
    rough[use] = rough[use] * (1 - share) + share * (0.52 - 0.09 * step(out, -10, 3) + 0.05 * fine + 0.2 * dirt)


def paint(p, spot, color, relief, rough):
    """Lay the accents over the finished scales. Changes the three arrays."""
    _paint_caps(p, spot, color, relief, rough)
    # The margin of the lids is dark, bare and wet. It touches the eye.
    margin = 1 - step(spot.lid + 1.2 * noise(p, 9, 2, 47), 4.5, 8.5)
    color[:] = mix(color, TONE["black"] * 1.5, 0.93 * margin)
    relief *= 1 - 0.8 * margin
    rough[:] = mix(rough[:, None], np.full(1, 0.22), margin)[:, 0]
    shade = 1 - step(spot.lid + 3 * noise(p, 16, 2, 48), 9, 34)
    color *= (1 - 0.20 * shade)[:, None]
    # Bare moist skin inside the nostril, and dark skin round it.
    round_nose = 1 - step(spot.nose + 5 * noise(p, 22, 2, 49), 30, 62)
    color *= (1 - 0.22 * round_nose)[:, None]
    deep = 1 - step(spot.nose + 40 * (spot.open - 0.55), 6, 22)
    color[:] = mix(color, TONE["nostril"] * 0.8, 0.95 * deep)
    relief *= 1 - 0.7 * deep
    rough[:] = mix(rough[:, None], np.full(1, 0.38), np.maximum(0.6 * round_nose, deep))[:, 0]
    # The seam of the lips is dark, and the skin along it finer.
    lips = np.exp(-((spot.lip / 7.0) ** 2))
    color[:] = mix(color, 0.45 * TONE["mask"], 0.85 * lips)
    relief *= 1 - 0.7 * lips
    # So are the slit of the ear and the vent.
    slit = np.maximum(np.exp(-((spot.slit / 5.0) ** 2)), 0.9 * np.exp(-((spot.vent / 9.0) ** 2)))
    color[:] = mix(color, 0.35 * TONE["mask"], 0.85 * slit)
    relief *= 1 - 0.7 * slit
