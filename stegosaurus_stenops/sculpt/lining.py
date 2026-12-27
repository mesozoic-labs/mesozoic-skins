"""Paint the inside of the mouth: moist flesh, darker toward the throat, and the tongue. All of it is chosen."""

from functools import cache

import numpy as np
from scipy.spatial import cKDTree

from adult import SPEC, head_frame
from colors import TONE
from mouth import mouth
from sculptkit.pattern import mix, noise
from sculptkit.surface import step


def places(v, f):
    """Which vertices lie on the palate (1) and which on the floor of the mouth (0), and how far they are from the lips."""
    local = head_frame().back(v)
    sides, count = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0, return_counts=True)
    lips = v[np.unique(sides[count == 1])]
    return {"above": (local[:, 2] > mouth().middle(local)).astype(float), "inside": cKDTree(lips).query(v)[0]}


@cache
def _tongue():
    """Where the tongue lies along the head, from its tip backward in mm, and half its width there. In the cuts through the
    floor of the mouth it is the mound in the middle, which ends in a groove."""
    rows = []
    for x, cut in SPEC["mouth"]["floor"]:
        y, z = np.array(cut, float).T
        low = 1 + np.flatnonzero((z[1:-1] < z[:-2]) & (z[1:-1] < z[2:]) & (z[1:-1] < z[0] - 5))
        if len(low):
            rows.append((-x, y[low[0]]))
    return np.array(rows).T


def charts(v, f, where):
    """Palate and floor lie flat, each as one piece."""
    return (where["above"][f].mean(1) > 0.5).astype(int), None


class Lining:
    """The painter of the lining."""

    def __call__(self, spot):
        p = np.asarray(spot.p, np.float32)
        x, y, _ = head_frame().back(p).T
        fine, coarse, broad = noise(p, 1.6, 2, 91), noise(p, 5, 2, 92), noise(p, 18, 3, 93)
        at, half = _tongue()
        tongue = (np.abs(y) < np.interp(-x, at, half)) * step(-x, at[0] - 4, at[0] + 4) * (spot.above < 0.5)
        folds = np.sin(2 * np.pi * (x + 0.16 * np.abs(y) + 3 * coarse) / 8) * (spot.above > 0.5)
        color = mix(np.tile(TONE["mouth"], (len(p), 1)), TONE["mouth"] * (1.06, 0.98, 0.95), tongue)
        color = color * (1 + 0.08 * fine + 0.10 * coarse + 0.12 * broad + 0.04 * folds)[:, None]
        # The skin runs on over the lips before the moist lining begins, so none of it shows in a closed mouth.
        moist = step(spot.inside + 3 * coarse, 4, 11)
        color = mix(0.8 * TONE["head_mask"] * (1 + 0.1 * fine)[:, None], color, moist)
        back = -SPEC["mouth"]["lip"][-1][0]
        depth = step(-x + 0.5 * np.abs(y), 0.75 * back, 1.7 * back)
        return {
            "color": np.clip(color * (1 - 0.35 * depth)[:, None], 0.01, 0.9),
            "relief": 0.20 * fine * (1 + tongue) + 0.25 * coarse + 0.25 * folds,
            "rough": np.clip(0.62 - 0.33 * moist + 0.05 * coarse, 0.1, 0.9),
            "hollow": 1 - 0.55 * depth,  # MuJoCo does not know how little light reaches the throat.
        }
