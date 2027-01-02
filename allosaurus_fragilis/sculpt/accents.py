"""The places on the hide that are not covered with ordinary scales: lids, lips, nostrils, ears and the skin beside horn.

places() works out once for each vertex how far it lies from each of them, in mm, from nostril and ear in half openings.
paint() turns that into pictures.
"""

import numpy as np
from scipy.spatial import cKDTree

import head
import regions
from adult import SPEC
from colors import TONE
from sculptkit import surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

FAR = 1e3


def places(q):
    """What the painter has to know at each vertex."""
    c, eye = SPEC["nostril"], regions.eye()
    rise, out = np.deg2rad(c["rises"]), np.array(c["out"], float) / np.linalg.norm(c["out"])
    long = np.array([-np.cos(rise), 0, np.sin(rise)])
    away = q.head - np.array(c["center"], float)
    nose = np.hypot(away @ long / (c["length"] / 2), away @ np.cross(out, long) / (c["height"] / 2))
    near = (q.y > 6) & (np.linalg.norm(away, axis=1) < 60)
    # The passage runs inward and then back. The skin outside over its end must not count as its wall.
    path = np.array([14 * out, -2 * out, -11 * out + 6 * long, -18 * out + 22 * long])
    wall, at = surface.from_segments(away, path[:-1], path[1:])
    which = wall.argmin(1)
    half = np.interp(which + at[np.arange(len(at)), which], range(4), np.array([0.5, 0.5, 0.36, 0.14]) * c["length"])
    near &= (wall.min(1) < half + 3) | (nose < 2.4)
    deep = np.where(wall.min(1) < half + 3, -(away @ out), 0.0)
    made = {
        "lid": q.lid,
        "lip": q.lip,
        "ear": q.ear,
        "nose": np.where(near, nose, FAR),
        # How deep a place lies in the passage behind the nostril, and in the hollow of the ear.
        "passage": np.where(near, deep, 0.0),
        "drum": np.where(q.ear < 3, SPEC["ear"]["center"][1] - q.head[:, 1], 0.0),
        "horn": np.where(q.head[:, 0] > 0, cKDTree(head.crests()[0]).query(q.there, distance_upper_bound=60)[0], FAR),
        # How high over the eyeball, and how far behind the front corner of the eye, where the third lid lies.
        "ball": np.where(q.lid < 20, np.linalg.norm(q.head - eye.center, axis=1) - eye.radius, FAR),
        "corner": np.where(q.lid < 20, eye.opening[0] / 2 - (q.head - eye.center) @ eye.ahead, FAR),
    }
    return {name: np.minimum(values, FAR).astype(np.float32) for name, values in made.items()}


def paint(p, spot, color, relief, rough):
    """Lay the accents over the finished scales. Changes the three arrays."""
    # Where the lids touch the eyeball they are dark, bare and moist. Their folds are rubbed a little paler.
    margin = 1 - step(spot.ball + 0.4 * noise(p, 4, 2, 47), 0.7, 2.0)
    pale = step(spot.lid, 2.4, 5) * (1 - step(spot.lid + 3 * noise(p, 14, 2, 39), 9, 18))
    color *= (1 + 0.26 * pale)[:, None]
    color[:] = mix(color, TONE["lid_rim"], 0.94 * margin)
    third = (1 - step(spot.lid, -1.5, 0.5)) * (1 - step(spot.corner, 5, 9))
    color[:] = mix(color, TONE["lip_inner"] * 1.15, 0.7 * third)
    relief *= 1 - 0.8 * margin
    rough[:] = mix(rough, 0.46, margin)
    # The nostril is a dark hole with a narrow smooth rim.
    beside = 1 - step(spot.nose + 0.25 * noise(p, 6, 2, 49), 1.15, 2.3)
    color *= (1 - 0.20 * beside)[:, None]
    relief *= 1 - 0.6 * (1 - step(spot.nose, 1.2, 1.7))
    hole = np.maximum(1 - step(spot.nose, 0.74, 1.04), step(spot.passage, 3.5, 8) * (1 - step(spot.nose, 2.2, 3.2)))
    color[:] = mix(color, TONE["nostril"] * np.interp(spot.passage, (2, 14), (1.0, 0.35))[:, None], 0.96 * hole)
    relief *= 1 - hole
    rough[:] = mix(rough, 0.35, np.maximum(0.5 * beside, hole))
    # Where the lips meet they turn inward and get bare and moist. Shut, they show a fine dark line.
    inner = np.exp(-((spot.lip / 2.2) ** 2))
    color[:] = mix(color, TONE["lip_inner"] * 0.8, 0.85 * inner)
    color *= (1 - 0.45 * np.exp(-((spot.lip / 0.9) ** 2)))[:, None]
    relief *= 1 - 0.8 * inner
    rough[:] = mix(rough, 0.28, inner)
    # The drum of the ear lies in shade at the bottom of its hollow.
    ear = (1 - step(spot.ear, 0.7, 1.1)) * step(spot.drum, 1, 5)
    color[:] = mix(color, TONE["ear"] * 0.55, 0.85 * ear)
    relief *= 1 - 0.8 * ear
    rough[:] = mix(rough, 0.45, ear)
    # Dirt stays in the angle between skin and horn.
    angle = np.exp(-((np.maximum(spot.horn, 0) / 5.0) ** 2))
    color *= (1 - 0.40 * angle)[:, None]
