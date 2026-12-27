"""The color cells of the skin. An octopus carries a few million of them and paints itself by opening and closing them.

They stand evenly, each with a small field of skin of its own. So here every point of the skin belongs to the nearest
of many scattered points, and the cell fills the middle of that field, more of it the wider it is open. Neighbors open
together, which gives the soft clouds on the back their grain. Round spots strewn at random lie in clumps instead and
look like rust.
"""

import numpy as np
from numba import njit, prange

import adult
from sculptkit import creases, tones
from sculptkit.surface import step

#: The kinds of cells that one can see, from the lowest layer up, and how many mm apart they stand. The yellow and
#: orange ones are too small for the image, so only their color is in the skin.
KINDS = {"red_brown": 0.171, "dark_brown": 0.22}
#: How far a cell that is as open as on the back reaches in its field, how soft its edge is and how much single ones
#: differ from that.
REACH, SOFT, LOOSE = 0.62, 0.10, 0.20


@njit(cache=True, fastmath=True)
def _drawn(i, j, k, seed):
    """A random whole number for a cube of the grid."""
    h = (i * 73856093 + j * 19349663 + k * 83492791 + seed * 49979687) & 0x7FFFFFFF
    h = ((h ^ (h >> 15)) * 1103515245 + 12345) & 0x7FFFFFFF
    h = ((h ^ (h >> 13)) * 48271 + 11) & 0x7FFFFFFF
    return h ^ (h >> 16)


@njit(cache=True, parallel=True, fastmath=True)
def fields(p, seed):
    """How far out in its field each point lies, 0 in the middle and 1 on its border, and a number from 0 to 1 that
    belongs to the field. On every square with sides of 1 there are about 1.5 fields."""
    out = np.empty((len(p), 2), np.float32)
    for n in prange(len(p)):
        x, y, z = p[n, 0], p[n, 1], p[n, 2]
        i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        one, two, own = 1e9, 1e9, 0
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    h = _drawn(i + di, j + dj, k + dk, seed)
                    a, b, c = (h & 255) / 255.0, ((h >> 8) & 255) / 255.0, ((h >> 16) & 255) / 255.0
                    gap = (i + di + a - x) ** 2 + (j + dj + b - y) ** 2 + (k + dk + c - z) ** 2
                    if gap < one:
                        one, two, own = gap, one, h
                    elif gap < two:
                        two = gap
        out[n, 0] = np.sqrt(one / two)
        out[n, 1] = (_drawn(own & 4095, own >> 12, 7, seed + 1) & 4095) / 4095.0
    return out


def _covered():
    """The share of the skin under cells, for how far they reach in their fields."""
    p = np.random.default_rng(0).uniform(0, 60, (200000, 3)) * (1, 1, 0) + (0, 0, 3.3)
    out, reach = fields(p.astype(np.float32), 3)[:, 0], np.linspace(0, 1.4, 57)
    return reach, np.array([(1 - step(out, r - SOFT, r + SOFT)).mean() for r in reach])


class Cells:
    """Lays the cells into the skin so that its average color stays what it is."""

    def __init__(self):
        self.tone = {name: tones.linear(np.array(adult.SPEC["cells"][name]["value"][0]) / 255) for name in KINDS}
        self.opaque, (self.reach, self.under) = adult.value("cells", "opaque"), _covered()

    def __call__(self, p, light, many, opened):
        """The skin with its cells. light is the average color as red, green and blue light, many how many fields have a
        cell and opened how wide these are open, 1 as on the back in calm swimming and 0 shut."""
        layers = []
        for i, (name, apart) in enumerate(KINDS.items()):
            place, own = fields(np.asarray(p, np.float32) / apart, 11 + i).T
            reach = REACH * opened * (1 + LOOSE * (2 * (own * 37.7 % 1) - 1))
            cell = (own < many) * (1 - step(place, reach - SOFT, reach + SOFT)) * (0.75 + 0.5 * (own * 91.3 % 1))
            mean = many * np.interp(REACH * opened, self.reach, self.under)
            layers.append((self.tone[name], self.opaque * mean[:, None], self.opaque * cell[:, None]))
        # Take away what the cells will add, the upper layer first.
        for tone, mean, _ in reversed(layers):
            light = np.maximum(light - mean * tone, 0.15 * light) / (1 - mean)
        for tone, _, cell in layers:
            light = light * (1 - cell) + cell * tone
        return light.astype(np.float32)


def freckled(p, size, seed):
    """Slow random values with a spread of 1 that are nearly alike on the left and the right: an octopus steers both
    halves of its pattern together."""
    x, y, z = p.T
    same = np.column_stack([x, np.sqrt(y * y + 4.0), z])
    return 0.85 * creases.grain(same, size, seed) + 0.5 * creases.grain(p, 0.8 * size, seed + 1)
