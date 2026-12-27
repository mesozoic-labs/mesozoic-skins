"""The field for thin sheets, such as a web or a fin, and for points that lie far apart.

It takes the same shapes as `field.Field` and gives the same distances. That one measures points in groups, and each
group is held against every triangle of a sheet that could be near one of its points. Here a point and the four samples
around it are measured together, which makes for small groups and little work. For massive bodies `field.Field` is
enough.
"""

import numpy as np

from . import field

CORNERS = np.array([(0, 0, 0), (1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], float)


class Field(field.Field):
    """Add shapes as usual. After the last one, dent may name a function that says how many mm the skin sinks in at
    points, for relief that no simple shape has."""

    dent = None
    _last = None, None, None

    def _made(self):
        """What the distances depend on. It changes with every shape that is added."""
        return len(self.rows), self.dent

    def _measured(self, points):
        d = super().__call__(points)
        return d if self.dent is None else d + self.dent(points)

    def around(self, points):
        """The distance at each point and its gradient."""
        step = 0.5 * self.grain
        d = self._measured((points[:, None] + step * CORNERS).reshape(-1, 3)).reshape(-1, 5)
        self._last = self._made(), points.copy(), d[:, 0].copy()
        return d[:, 0], (d[:, 1:, None] * CORNERS[1:]).sum(1) / (4 * step)

    def __call__(self, points):
        # The kit often asks for the gradient and then for the distance at the same points.
        made, at, d = self._last
        if made == self._made() and np.array_equal(at, points):
            return d.copy()
        return self._measured(np.asarray(points, float))

    def gradient(self, points):
        return self.around(np.asarray(points, float))[1]

    def project(self, points, height=0.0, rounds=4, limit=None):
        points = np.array(points, float)
        limit = limit or 4 * self.grain
        for _ in range(rounds):
            d, g = self.around(points)
            move = ((d - height) / np.maximum((g * g).sum(1), 0.05))[:, None] * g
            length = np.linalg.norm(move, axis=1, keepdims=True)
            points -= move * np.minimum(1, limit / np.maximum(length, 1e-9))
        return points
