"""The blunt cones of the large scales, pressed out of the finished mesh. Everything smaller is painted."""

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import ndtri

from sculptkit import surface
from sculptkit.layout import LARGE

#: For a scale 115 mm wide: the height of its cone and half the width of the cone's foot in mm. Chosen: bell2022 prints
#: cones of 10 to 30 mm on HMNS PV.1506, and on a cast (bhi_replica) their foot is 35 to 45 mm wide.
HIGH, HALF = (12.0, 26.0), (22.5, 33.0)
#: How round the tip is, and how far from the middle of the scale it may stand, in mm.
BLUNT, ASIDE = 9.0, 5.0
#: Near the ridge of the back tall cones would show against the sky like a row of spikes: so far from the middle, in mm,
#: none is higher than this.
RIDGE, LOW = 250.0, (14.0, 22.0)


class Cones:
    """One cone on each large scale of a layout."""

    def __init__(self, ground, mosaic):
        self.rows = np.flatnonzero(mosaic.kind == LARGE)
        chance, self.share = mosaic.chance[self.rows], mosaic.width[self.rows] / 115
        normal = mosaic.normal[self.rows]
        side = np.cross(normal, (0.36, 0.48, 0.8))
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        shift = ASIDE * self.share[:, None] * ndtri(np.clip(chance[:, 2:4], 0.02, 0.98))
        middle = mosaic.center[self.rows] + shift[:, :1] * side + shift[:, 1:] * np.cross(normal, side)
        self.middle, self.normal, _, _ = ground.foot(middle) if len(middle) else (middle, normal, 0, 0)
        self.side, self.turn, self.count = (
            side,
            2 * np.pi * chance[:, 1],
            np.rint(np.interp(chance[:, 0], (0, 1), (12, 19))),
        )
        self.high = self.share * np.interp(chance[:, 4], (0, 1), HIGH)
        ridge = (np.abs(self.middle[:, 1]) < RIDGE) & (self.normal[:, 2] > 0.4)
        self.high = np.where(ridge, np.minimum(self.high, np.interp(chance[:, 0], (0, 1), LOW)), self.high)
        #: How much paler than its scale each worn tip is.
        self.paler = np.interp(chance[:, 2], (0, 1), (0.10, 0.20))
        self.half = self.share * np.interp(chance[:, 5], (0, 1), HALF)
        self.tree = cKDTree(self.middle) if len(middle) else None

    def _away(self, points, which):
        """The way from the middle of a cone to each point, along the skin."""
        away = points - self.middle[which]
        return away - (away * self.normal[which]).sum(1, keepdims=True) * self.normal[which]

    def ridges(self, points, which):
        """Faint ridges that run outward from the cone, from -1 to 1, as on the casts of real skin."""
        away, side = self._away(points, which), self.side[which]
        far = np.linalg.norm(away, axis=1) / self.share[which]
        turn = np.arctan2((away * np.cross(self.normal[which], side)).sum(1), (away * side).sum(1))
        waves = np.sin(self.count[which] * turn + self.turn[which] + 0.05 * far)
        return waves * np.clip(1 - far / 56, 0, 1) * np.clip(far / 16, 0, 1)

    def __call__(self, points, which):
        """The height of cone number which over each point."""
        far, blunt = np.linalg.norm(self._away(points, which), axis=1), BLUNT * self.share[which]
        low = np.clip((np.sqrt(far**2 + blunt**2) - blunt) / self.half[which], 0, 1)
        return self.high[which] * (1 - low) ** 1.7


def _middles(v, n, pairs):
    """The point half way between two vertices on the curved skin."""
    a, b = v[pairs[:, 0]], v[pairs[:, 1]]
    m = (a + b) / 2
    lift = sum(((p - m) * n[i]).sum(1, keepdims=True) * n[i] for p, i in ((a, pairs[:, 0]), (b, pairs[:, 1]))) / 2
    return m + 0.5 * lift


def press(v, f, n, cones, fine=8.0):
    """Finer triangles round each cone, and the cone itself.

    Returns the mesh, how far each vertex was raised in mm, and for each vertex the two old ones it lies between.
    """
    parents = np.column_stack([np.arange(len(v))] * 2)
    if cones.tree is None:
        return v, f, np.zeros(len(v)), parents
    reach = 1.1 * cones.half + 6
    for _ in range(3):
        ends = np.stack([f, np.roll(f, -1, axis=1)], -1)
        middle = v[ends].mean(2)
        away, which = cones.tree.query(middle.reshape(-1, 3), workers=2)
        close = (away < reach[which]).reshape(-1, 3)
        length = np.linalg.norm(v[ends[..., 0]] - v[ends[..., 1]], axis=2)
        marks = close & (length > 1.4 * fine)
        if not marks.any():
            break
        key = np.sort(ends, -1).reshape(-1, 2)
        key = key[:, 0] * len(v) + key[:, 1]
        marks = np.isin(key, np.unique(key[marks.ravel()])).reshape(-1, 3)  # Both sides of an edge have to agree.
        pairs, f = surface._split(f, marks, len(v))
        pairs, f = np.array(pairs), np.array(f)
        v = np.vstack([v, _middles(v, n, pairs)])
        n = np.vstack([n, n[pairs].sum(1)])
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        # A vertex between two that are new themselves takes one old one from each.
        parents = np.vstack([parents, np.column_stack([parents[pairs[:, 0], 0], parents[pairs[:, 1], 1]])])
        # Even out the triangles there, along the skin.
        away, which = cones.tree.query(v, workers=2)
        loose = away < reach[which] + fine
        graph = surface.neighbors(f, len(v))
        for _ in range(4):
            pull = 0.5 * (graph @ v - v)
            pull -= (pull * n).sum(1, keepdims=True) * n
            v = np.where(loose[:, None], v + pull, v)
    # The nearest vertex moves under the tip of its cone, and the triangles round it even out once more.
    _, tip = cKDTree(v).query(cones.middle)
    v[tip] = cones.middle
    away, which = cones.tree.query(v, workers=2)
    loose, graph = away < reach[which] + fine, surface.neighbors(f, len(v))
    loose[tip] = False
    for _ in range(6):
        pull = 0.5 * (graph @ v - v)
        v = np.where(loose[:, None], v + pull - (pull * n).sum(1, keepdims=True) * n, v)
    away, which = cones.tree.query(v, workers=2)
    raised = np.where(away < 1.2 * cones.half[which], cones(v, which), 0)
    return v + raised[:, None] * n, f, raised, parents
