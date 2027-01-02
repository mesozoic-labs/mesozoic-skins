"""Claws: the horn over the last bones of toes and fingers. A curved tooth is the same without the grooves.

All lengths are in one unit, mm while sculpting. None of them is hidden in here, so a claw may have any size. It gets
thinner all the way. A tooth like a blade stays broad almost to its tip: make a class of its own from Claw for it, with
another size().
"""

import numpy as np

from . import horns


class Claw:
    """A claw that follows a circle along its upper edge. Places on it are a share of its length from base to tip.

    base is a place in the middle of its root, tip any place in the direction in which its end lies from there, and up
    the side of its back. More exactly, the upper edge leads in this direction, and it begins 0.42 of the height above
    base. So aim a claw that has to touch the ground a little lower. length is that of the horn along the back, and arc
    by how many degrees it bends on the way.

    height and width are those of the root, where the horn leaves the skin. If it is higher than the radius of its bend,
    it runs through itself there. The rest are shares: blunt says how high the worn tip is, against the root, keel how
    much narrower the claw is along its lower edge, and groove how deep the one along each side is, against half the
    width. Both take away from the width: with the numbers given here 0.82 of it are left.
    """

    def __init__(self, base, tip, up, length, arc, height, width, blunt=0.05, keel=0.30, groove=0.10):
        chord = np.asarray(tip, float) - np.asarray(base, float)
        chord = chord / np.linalg.norm(chord)
        up = np.asarray(up, float) - (np.asarray(up, float) @ chord) * chord
        up /= np.linalg.norm(up)
        half = np.deg2rad(arc or 0.01) / 2  # A straight one would have no circle to follow.
        self.along = np.cos(half) * chord + np.sin(half) * up  # The way it leaves the toe.
        self.up = np.cos(half) * up - np.sin(half) * chord
        self.side = np.cross(self.up, self.along)
        self.radius, self.arc = length / (2 * half), 2 * half
        self.height, self.width, self.blunt, self.keel, self.groove = height, width, blunt, keel, groove
        self.top = np.asarray(base, float) + 0.42 * height * self.up

    def ridge(self, t):
        """The upper edge, the way the claw runs there and its upward side."""
        a = np.asarray(t, float) * self.arc
        c, s = np.cos(a)[..., None], np.sin(a)[..., None]
        middle = self.top - self.radius * self.up
        up = c * self.up + s * self.along
        return middle + self.radius * up, c * self.along - s * self.up, up

    def size(self, t):
        """Height and width at a share of the length. The end is a small round point."""
        t = np.asarray(t, float)
        taper = np.clip(1 - np.clip(t, 0, 1), 0, 1)
        high = self.height * (self.blunt + (1 - self.blunt) * taper**0.86)
        wide = self.width * (1.25 * self.blunt + (1 - 1.25 * self.blunt) * taper**0.72)
        return high, wide

    def middle(self, t):
        top, _, up = self.ridge(t)
        return top - self.size(t)[0][..., None] * 0.5 * up

    def mesh(self, rows=22, around=22):
        """The horn as a closed mesh, with u around it and v from base to tip."""
        t = np.concatenate([[-0.06], np.linspace(0, 1, rows) ** 0.92])
        top, _, up = self.ridge(t)
        high, wide = self.size(t)
        turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
        level, out = np.cos(turn), np.sin(turn)
        # Thick above, drawn to a narrow keel below, with a groove along each side.
        shape = out * (1 - self.keel * (1 - level) / 2) * (1 - self.groove * np.exp(-(((level - 0.12) / 0.22) ** 2)))
        p = (top[:, None] - up[:, None] * (high[:, None] * (1 - level) / 2)[..., None]
             + self.side * (wide[:, None] / 2 * shape)[..., None])  # fmt: skip
        end = self.ridge(1.0)
        tip = end[0] - 0.5 * high[-1] * end[2] + 0.45 * high[-1] * end[1]
        start = self.middle(t[:1])[0]
        v = np.vstack([p.reshape(-1, 3), tip, start])
        n, k = len(t), around
        a = np.arange(n * k).reshape(n, k)
        b = np.roll(a, -1, 1)
        f = np.vstack([np.stack([a[:-1], a[1:], b[1:]], -1).reshape(-1, 3),
                       np.stack([a[:-1], b[1:], b[:-1]], -1).reshape(-1, 3),
                       np.stack([a[-1], np.full(k, n * k), b[-1]], -1),
                       np.stack([b[0], np.full(k, n * k + 1), a[0]], -1)])  # fmt: skip
        uv = np.stack(np.broadcast_arrays(turn / (2 * np.pi), np.clip(t, 0, 1)[:, None]), -1).reshape(-1, 2)
        return v, f, np.vstack([uv, [0.5, 1], [0.5, 0]])

    def cone(self, inside=0.6, count=49):
        """The same claw with plain oval sections, as the Cone that all else in horns.py works with: horns.collar() lays
        the skin at its foot, and find() tells the painter in fibers.py where a place lies on it.

        Its at is the length along the back from the root. Below 0 it goes on straight into the toe, by the share inside
        of the length. An angle round it is 0 toward its side and a quarter turn toward its back.
        """
        t = np.linspace(-inside, 1, count)
        length = self.radius * self.arc
        middle = self.middle(np.maximum(t, 0)) + np.minimum(t, 0)[:, None] * length * self.along
        high, wide = self.size(t)
        return horns.Cone(t * length, middle, wide / 2, high / 2, self.side, self.ridge(np.maximum(t, 0))[2])
