"""Paint the inside of the mouth: palate and floor, the tongue, and one row of teeth in each half of the jaws.

The distance and height of the teeth follow Hatcher et al. 1907, pp. 43-45, Fig. 44 (YPM 1821). Everything else here is
chosen: no soft part of a mouth is preserved.
"""

import numpy as np
from scipy.spatial import cKDTree

from colors import TONE
from mouth import mouth
from sculptkit.pattern import mix, noise
from sculptkit.surface import step
from spec import SPEC, head_frame

HALVES = "lower", "upper"


def places(v, f):
    """Which vertices lie on the palate (1) and which on the floor of the mouth (0), and how far they are from the lips."""
    local = head_frame().back(v)
    sides, count = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0, return_counts=True)
    lips = v[np.unique(sides[count == 1])]
    return {"above": (local[:, 2] > mouth().middle(local)).astype(float), "inside": cKDTree(lips).query(v)[0]}


def charts(v, f, where):
    """Palate and floor lie flat, each as one piece."""
    return (where["above"][f].mean(1) > 0.5).astype(int), None


class Lining:
    """The painter of the lining: moist flesh, darker toward the throat, and the crowns of the teeth on their ridges."""

    def __init__(self):
        self.back, c = head_frame().back, SPEC["mouth"]["teeth"]
        self.rows = [np.array(c[half], float)[::-1] for half in HALVES]
        # The teeth grow wider toward the middle of the row. count tells how many lie in front of a place.
        x = np.arange(0, 400.0)
        self.count = x, np.cumsum(1 / np.interp(x, (0, 160), c["apart"]))
        self.high = c["high"]

    def _teeth(self, x, y, above):
        """Where the crowns stand and where the row runs, from 0 to 1, how far a place lies from the middle of its row, and
        the number of the tooth."""
        out, there, across, number = (np.zeros(len(x)) for _ in range(4))
        for half, row in enumerate(self.rows):
            use = np.flatnonzero((above > 0.5) == half)
            front, rear = row[-1, 0], row[0, 0]
            many = np.interp(front - x[use], *self.count) + 0.5 * half
            away = (np.abs(y[use]) - np.interp(x[use], row[:, 0], row[:, 1])) / (0.5 * self.high)
            crown = 1 - step(np.abs(many % 1 - 0.5) + 0.05 * away**2, 0.44, 0.50)  # Narrower toward the gum.
            there[use] = step(front - x[use], -2, 6) * step(x[use] - rear, -2, 10)
            out[use] = crown * (1 - step(np.abs(away), 0.8, 1.15)) * there[use]
            across[use], number[use] = away, np.floor(many) + 90 * half
        return out, there, across, number

    def __call__(self, spot):
        p = np.asarray(spot.p, np.float32)
        x, y, _ = self.back(p).T
        crown, there, across, number = self._teeth(x, y, spot.above)
        fine, coarse, broad = noise(p, 2.6, 2, 91), noise(p, 9, 2, 92), noise(p, 38, 3, 93)
        # The tongue is broad and rough. Low folds run across the palate.
        tongue = (1 - step(np.abs(y), 32, 44)) * (spot.above < 0.5) * step(-x, 368, 396)
        folds = np.sin(2 * np.pi * (x + 0.16 * np.abs(y) + 5 * coarse) / 17) * (spot.above > 0.5)
        folds = folds * (1 - step(np.abs(y), 48, 66))
        color = mix(np.tile(TONE["flesh"], (len(p), 1)), TONE["tongue"], tongue)
        color = color * (1 + 0.10 * fine + 0.12 * coarse + 0.16 * broad + 0.05 * folds)[:, None]
        tooth = np.tile(TONE["tooth"], (len(p), 1)) * (0.88 + 0.24 * ((0.618 * number) % 1))[:, None]
        # Crowns are worn pale along their crest and stained toward the gum.
        tooth = tooth * (1.08 - 0.42 * np.clip(np.abs(across), 0, 1.1) ** 2 + 0.08 * fine)[:, None]
        gap = np.clip(1.15 - np.abs(across), 0, 1) * there
        # The teeth stand close together. The seams between them are dark, not red.
        color = mix(color, 0.5 * TONE["tooth"], 0.85 * gap * (1 - crown))
        color = mix(color, tooth, crown)
        # The skin runs on over the lips before the moist lining begins, so none of it shows in a closed mouth.
        moist = step(spot.inside + 7 * coarse, 9, 26)
        color = mix(mix(TONE["mask"], TONE["cheek"], 0.5) * (0.9 + 0.1 * fine)[:, None], color, moist)
        relief = 1.3 * crown + (0.35 + 0.35 * tongue) * fine * (1 - crown) + 0.5 * coarse * (1 - crown) + 0.55 * folds
        depth = step(-x + 0.5 * np.abs(y), 330, 640)
        rough = 0.62 - 0.35 * moist + 0.05 * coarse - 0.04 * crown
        return {
            "color": np.clip(color * (1 - 0.35 * depth)[:, None], 0.01, 0.9),
            "relief": relief,
            "rough": np.clip(rough, 0.1, 0.9),
            "hollow": 1 - 0.55 * depth,  # MuJoCo does not know how little light reaches the throat.
        }
