"""The places on the hide that are not covered with ordinary scales: horn caps on the frill's edge, lids, lips, nostrils.

places() works out once for each vertex how far it lies from each of them, in mm. paint() turns that into pictures.
"""

from functools import cache

import numpy as np
from scipy.spatial import cKDTree

import face
import folds
import head
from colors import TONE
from sculptkit import surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

#: How far the caps of horn reach from the edge of the frill onto its faces, in mm, and how much of that is left at their
#: ends. Without blunt ends the gaps between them would open into wide notches below the edge.
CAP_REACH, CAP_ENDS = 44.0, 0.62
FAR = 1e3


@cache
def _rim():
    """The curved edge of the frill every 2 mm: the places, how far along it they lie, and the directions along it, out
    of it and through the frill."""
    path = head.rim(head.skull())
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    at = np.arange(0, way[-1], 2.0)
    line = np.stack([np.interp(at, way, path[:, k]) for k in range(3)], 1)
    along, out = np.gradient(line, axis=0), (line - (0, 0, 330)) * (0, 1, 1)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    out -= along * (along * out).sum(1, keepdims=True)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    return line, at, np.stack([along, out, np.cross(along, out)], 1)


def _caps(local, side):
    """The horn cap each place belongs to: how far inside its border, how far along the rim and out from it, and which."""
    best, which = np.full((len(local), 3), -FAR), np.zeros(len(local))
    line, at, axes = _rim()
    near = cKDTree(line).query(local)[1]
    along, out, through = np.einsum("nij,nj->in", axes[near], local - line[near])
    along += at[near]
    own_side = local * np.column_stack([1 + 0 * side, side, 1 + 0 * side])
    for own, k, p, _, half, stand in head.caps(head.skull()):
        away, high = along - at[np.linalg.norm(line - p, axis=1).argmin()], out - stand
        # The cap is highest in its middle and lower toward its ends, with a wavy lower border.
        share = np.clip(np.abs(away) / half, 0, 1)
        reach = CAP_REACH * (CAP_ENDS + (1 - CAP_ENDS) * np.sqrt(1 - share**2.4))
        inside = high + reach + 5 * noise(own_side + 77 * k, 40, 2, 41 + k)
        inside = np.minimum(inside, 1.2 * (half - 1.5 - np.abs(away)))
        inside[(np.abs(through) > 75) | (side != own)] = -FAR
        better = inside > best[:, 0]
        # The first one lies across the midline and runs on from the left half to the right.
        best[better] = np.column_stack([inside, away * np.where(k == 0, side, 1), high])[better]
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
    slit = folds.slit()
    away = surface.from_segments(points[:, :2], slit[:-1, :2], slit[1:, :2])[0].min(1)
    out["vent"] = np.where(points[:, 2] < slit[0, 2] + 150, away, FAR)
    rear = p[:, 0] < -1060
    best, which = _caps(p[rear], side[rear])
    for name, values in zip(("cap", "cap_along", "cap_out"), best.T):
        out[name][near[rear]] = values
    out["cap_which"][near[rear]] = which
    return {name: values.astype(np.float32) for name, values in out.items()}


def _paint_caps(p, spot, own, color, relief, rough):
    """Worn horn on the edge of the frill, its fibers running outward.

    own tells how deep in the horn the scale of each place lies. The horn has no outline: scale by scale the skin turns
    into it.
    """
    use = np.flatnonzero((spot.cap > -16) | (own > -8))
    if not len(use):
        return
    inside, along, out, p = spot.cap[use], spot.cap_along[use], spot.cap_out[use], p[use]
    which = np.rint(spot.cap_which[use])
    seed = 23.0 * which + 7 * ((p[:, 1] > 0) & (which > 0))
    fine = noise(np.column_stack([along, out / 11, seed]).astype(np.float32), 2.8, 2, 42)
    coarse = noise(np.column_stack([along, out / 8, seed + 9]).astype(np.float32), 9, 2, 43)
    thread = step(noise(np.column_stack([along, out / 40, seed + 5]).astype(np.float32), 2.2, 2, 40), 0.02, 0.5)
    broad = noise(p, 34, 3, 44)
    rings = noise(np.column_stack([out + 0.0014 * along**2 + 3 * broad, seed, 0 * out]).astype(np.float32), 7, 2, 45)
    tone = mix(np.tile(0.80 * TONE["cap"], (len(use), 1)), 1.16 * TONE["cap"], step(out, -34, 2))
    tone = tone * (0.74 + 0.20 * ((0.618 * seed) % 1))[:, None]  # No two caps are alike.
    # Low on the face of the frill the horn is hardly paler than the skin that it grows from.
    tone = mix(1.1 * spot.tone[use], tone, step(inside, 0, 30))
    tone = tone * (1 + 0.08 * fine + 0.10 * coarse + 0.12 * broad + 0.08 * rings - 0.13 * thread)[:, None]
    worn = step(noise(p, 13, 2, 46) + 0.6 * step(out, -9, 3), 0.55, 0.8)
    tone = mix(tone, 1.2 * TONE["cap"], 0.35 * worn)
    dirt = np.exp(-((np.maximum(inside, 0) / 4.5) ** 1.5))
    tone = mix(tone, 0.8 * TONE["groove"], 0.30 * dirt)
    share = step(0.3 * inside + 0.7 * own[use], -6, 8)
    color[use] = mix(color[use], tone, share)
    height = 2.0 * step(inside, -2, 16) + 0.18 * fine + 0.24 * coarse + 0.40 * broad + 0.26 * rings
    height += -0.3 * worn - 0.18 * thread
    relief[use] = relief[use] * (1 - share) + height * share
    rough[use] = rough[use] * (1 - share) + share * (0.52 - 0.09 * step(out, -10, 3) + 0.05 * fine + 0.1 * dirt)


def paint(p, spot, own, color, relief, rough):
    """Lay the accents over the finished scales. Changes the three arrays. own is explained at _paint_caps()."""
    _paint_caps(p, spot, own, color, relief, rough)
    # The margin of the lids is dark, bare and wet. It touches the eye.
    margin = 1 - step(spot.lid + 1.0 * noise(p, 9, 2, 47), 2.0, 4.5)
    # Beside it the lids are rubbed paler than the dark skin round them. That lets their rim and their folds be seen.
    pale = step(spot.lid, 3, 6) * (1 - step(spot.lid + 5 * noise(p, 24, 2, 39), 16, 46))
    shade = 1 - step(spot.lid + 3 * noise(p, 16, 2, 48), 9, 34)
    color *= ((1 - 0.05 * shade) * (1 + 0.62 * pale))[:, None]
    color[:] = mix(color, TONE["black"] * 1.5, 0.93 * margin)
    relief *= 1 - 0.8 * margin
    rough[:] = mix(rough[:, None], np.full(1, 0.22), margin)[:, 0]
    # The nostril is a dark hole. Moist red skin shows only as a narrow rim, and the skin round it is dark.
    round_nose = 1 - step(spot.nose + 5 * noise(p, 22, 2, 49), 30, 62)
    color *= (1 - 0.22 * round_nose)[:, None]
    hole = spot.nose + 40 * (spot.open - 0.55)
    deep = 1 - step(hole, 16, 36)
    color[:] = mix(color, TONE["nostril"], 0.4 * step(hole, 24, 32) * (1 - step(hole, 34, 42)))
    color[:] = mix(color, 0.28 * TONE["nostril"], 0.97 * deep)
    relief *= 1 - deep
    rough[:] = mix(rough[:, None], np.full(1, 0.38), np.maximum(0.6 * round_nose, deep))[:, 0]
    # The seam of the lips is dark, and the skin along it finer.
    lips = np.exp(-((spot.lip / 7.0) ** 2))
    color[:] = mix(color, 0.45 * TONE["mask"], 0.85 * lips)
    relief *= 1 - 0.7 * lips
    # So are the slit of the ear and the vent, in skin that is a little darker.
    color *= (1 - 0.10 * (1 - step(spot.vent + 14 * noise(p, 40, 2, 38), 50, 150)))[:, None]
    slit = np.maximum(np.exp(-((spot.slit / 5.0) ** 2)), 0.9 * np.exp(-((spot.vent / 4.5) ** 2)))
    color[:] = mix(color, 0.35 * TONE["mask"], 0.85 * slit)
    relief *= 1 - 0.7 * slit
