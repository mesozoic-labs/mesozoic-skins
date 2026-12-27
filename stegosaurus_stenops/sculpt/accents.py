"""The places on the hide that are not covered with ordinary scales: lids, lips, nostrils, ears, the rough scales over
each eye, and the vent.

places() works out once for each vertex how far it lies from each of them, in mm, from nostril and ear in half openings.
paint() turns that into pictures.
"""

import numpy as np

import mouth
import regions
from adult import SPEC, head_frame
from colors import TONE
from sculptkit import folding, surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

FAR = 1e3


def places(q, points):
    """What the painter has to know at each vertex. points are the vertices on their own side of the animal."""
    out = {
        "lid": q.lid,
        "lip": np.where((q.y > 8) & (q.head[:, 0] < mouth.LIPS), q.lip, FAR),
        "back": np.minimum(q.collar, FAR),
    }
    out["ruff"] = regions.ruff(q)
    nose = SPEC["nostril"]
    slope, away = np.deg2rad(nose["slope"]), q.head - np.array(nose["center"], float)
    along, over = (
        away[:, 0] * np.cos(slope) + away[:, 2] * np.sin(slope),
        away[:, 2] * np.cos(slope) - away[:, 0] * np.sin(slope),
    )
    long, high = nose["opening"]
    out["nose"] = np.where(q.y > 6, np.hypot(along / (long / 2), over / (high / 2)), FAR)
    ear = np.array(SPEC["ear"]["place"], float)
    far = np.hypot(
        (q.head[:, 0] - ear[0]) / (SPEC["ear"]["size"][0] / 2), (q.head[:, 2] - ear[2]) / (SPEC["ear"]["size"][1] / 2)
    )
    out["ear"] = np.where(q.y > 30, far, FAR)
    slit = folding.slit(SPEC["folds"]["vent"])
    away = surface.from_segments(points[:, :2], slit[:-1, :2], slit[1:, :2])[0].min(1)
    out["vent"] = np.where((points[:, 2] < slit[0, 2] + 150) & (np.abs(points[:, 0]) < 900), away, FAR)
    return {name: np.minimum(values, FAR).astype(np.float32) for name, values in out.items()}


def _brow(p, color, relief, rough):
    """The rough scales over each eye. Their form is in the mesh, so they only get their surface and their color, which go
    over softly into the scales round them. No line is drawn round them."""
    c, left = SPEC["brow"], p * np.where(p[:, 1:2] < 0, (1, -1, 1), 1)
    middle = head_frame()(np.array(SPEC["eye"]["center"], float))
    near = np.flatnonzero(((left - middle) ** 2).sum(1) < 150.0**2)
    local = head_frame().back(left[near])
    way = np.array(c["way"], float) / np.linalg.norm(c["way"])
    up = np.cross((1, 0, 0), way)
    up = -up if up[2] < 0 else up
    for k, (x, z, long, high, tilt, _) in enumerate(c["scales"]):
        # Seen along the direction in which face.py lays them on the skin.
        root = np.array((x, 40.0, z))
        away, slant = local - root, np.deg2rad(tilt)
        a, b = away[:, 0], away @ up
        a, b = a * np.cos(slant) + b * np.sin(slant), b * np.cos(slant) - a * np.sin(slant)
        far = (np.abs(a / long) ** 2.8 + np.abs(b / high) ** 2.8) ** (1 / 2.8)
        use = np.flatnonzero((far < 1.3) & (local[:, 1] > 15))
        own, some = near[use], p[near[use]] + 50 * k
        inside = 1 - step(far[use] + 0.10 * noise(some, 14, 2, 124), 0.80, 1.08)
        # Their horn is rough: knobs and pits, and creases that run from the middle to the rim.
        rugged = noise(some, 3.4, 3, 121) + 0.6 * noise(some, 9, 2, 122)
        spokes = np.column_stack(
            [np.arctan2(b[use] / high, a[use] / long) * 9, 0.22 * far[use] * long, 0 * a[use] + 9 * k]
        )
        creases = step(noise(spokes, 2.6, 2, 123), 0.05, 0.45) * step(far[use], 0.25, 0.6)
        tone = TONE["head_mask"] * 1.16 * (1 + 0.20 * rugged - 0.16 * creases)[:, None]
        color[own] = mix(color[own], tone, 0.9 * inside)
        relief[own] = relief[own] * (1 - 0.9 * inside) + inside * (0.55 * rugged - 0.45 * creases)
        rough[own] = mix(rough[own], 0.50, inside)


def paint(p, spot, color, relief, rough):
    """Lay the accents over the finished scales. Changes the three arrays."""
    _brow(p, color, relief, rough)
    # The margin of the lids is dark, bare and moist. It touches the eye. Beside it the lids are rubbed paler than the
    # dark skin round them. That lets their rim and their folds be seen.
    margin = 1 - step(spot.lid + 0.5 * noise(p, 5, 2, 47), 0.8, 2.6)
    pale = step(spot.lid, 2.4, 5) * (1 - step(spot.lid + 3 * noise(p, 14, 2, 39), 9, 20))
    color *= (1 + 0.42 * pale)[:, None]
    color[:] = mix(color, TONE["lid_rim"], 0.92 * margin)
    relief *= 1 - 0.8 * margin
    rough[:] = mix(rough, 0.33, margin)
    # The nostril is a dark hole with a narrow moist rim.
    round_nose = 1 - step(spot.nose + 0.25 * noise(p, 6, 2, 49), 1.1, 2.2)
    color *= (1 - 0.22 * round_nose)[:, None]
    hole = 1 - step(spot.nose, 0.78, 1.12)
    color[:] = mix(color, 0.5 * TONE["nostril"], 0.96 * hole)
    relief *= 1 - hole
    rough[:] = mix(rough, 0.36, np.maximum(0.5 * round_nose, hole))
    # The seam of the lips is dark, and the skin along it finer and rubbed a little paler.
    lips, beside = np.exp(-((spot.lip / 1.5) ** 2)), np.exp(-(((spot.lip - 5.5) / 3.5) ** 2))
    color *= (1 + 0.16 * beside)[:, None]
    color[:] = mix(color, 0.55 * TONE["head_mask"], 0.85 * lips)
    relief *= 1 - 0.7 * lips
    # So are the dent of the ear with its dull drum, and the slit of the vent.
    ear = 1 - step(spot.ear, 0.65, 1.25)
    color[:] = mix(color, 0.62 * TONE["head_mask"], 0.7 * ear)
    relief *= 1 - 0.8 * ear
    slit = np.exp(-((spot.vent / 3.0) ** 2))
    color *= (1 - 0.12 * (1 - step(spot.vent + 14 * noise(p, 40, 2, 38), 20, 70)))[:, None]
    color[:] = mix(color, 0.45 * TONE["head_mask"], 0.8 * slit)
