"""Two plants for the stage of the Stegosaurus, in meters: stands of horsetails and low cycads. For sculpt/stage.py."""

import numpy as np

from sculptkit import plants

#: A thin twig that bends upward, a narrow stiff leaflet, and the thick foot of an old leaf: along, across and up.
TWIG, TWIG_FACES = np.array([(0, 0, 0), (0.5, -0.5, -0.05), (0.5, 0.5, -0.05), (1, 0, 0.06)]), ((0, 2, 1), (1, 2, 3))
LEAFLET = np.array([(0, 0, 0), (0.28, -0.5, 0.05), (0.32, 0, 0), (0.28, 0.5, 0.05), (1, 0, -0.03)])
LEAFLET_FACES = ((0, 2, 1), (0, 3, 2), (1, 2, 4), (2, 3, 4))
FOOT = np.array([(-0.3, -0.5, 0), (-0.3, 0, 0.42), (-0.3, 0.5, 0), (-0.3, 0, -0.42), (0.8, -0.34, 0.12), (0.7, 0, 0.42),
                 (0.8, 0.34, 0.12), (0.9, 0, -0.10)])  # fmt: skip
FOOT_FACES = ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))


def horsetails(rng):
    """A stand of horsetails, about 0.8 across and up to 1.1 high: green stems with twigs, and their dark collars.

    The stems begin 0.12 under the ground, so they can stand in shallow water.
    """
    green, dark = [], []
    for _ in range(rng.integers(26, 40)):
        foot, high = rng.normal(0, 0.17, 2), 0.12 + rng.uniform(0.3, 1.0) ** 0.8
        t = np.linspace(0, 1, int(high / 0.052) + 3) ** 0.88
        lean, thick = (0.45 * foot + rng.normal(0, 0.07, 2)) * high, rng.uniform(0.0036, 0.0062) * high**0.4
        path = np.column_stack([foot + t[:, None] ** 1.6 * lean, high * t - 0.12])
        green.append(plants.tube(path, thick * (1.02 - 0.72 * t), 5))
        for k in range(2, len(t) - 1):
            way = (path[k + 1] - path[k]) / np.linalg.norm(path[k + 1] - path[k])
            wide = thick * (1.02 - 0.72 * t[k])
            dark.append(plants.tube([path[k] - 0.004 * way, path[k] + 0.009 * way], (1.18 * wide, 1.42 * wide), 5))
        if rng.random() < 0.55:
            nodes = np.flatnonzero((t > rng.uniform(0.3, 0.6)) & (t < 0.97))
            count = rng.integers(7, 11)
            turn = np.linspace(0, 2 * np.pi, count, endpoint=False) + rng.uniform(0, 1, (len(nodes), 1))
            rise = rng.uniform(0.45, 0.75, turn.shape)
            ways = np.stack([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)], -1).reshape(-1, 3)
            long = np.repeat(0.115 * high * np.sin(np.pi * (0.25 + 0.72 * t[nodes])) + 0.012, count)
            twigs = long * rng.uniform(0.7, 1.15, len(long)), 0.0028, rng.uniform(-1.5, 1.5, len(long))
            green.append(plants.leaves(np.repeat(path[nodes], count, axis=0), ways, *twigs, TWIG, TWIG_FACES))
        elif rng.random() < 0.5:
            cone = path[-1] + np.linspace(-0.006, 0.030, 6)[:, None] * (0, 0, 1)
            dark.append(plants.tube(cone, 0.0062 * np.array([0.3, 0.85, 1, 0.95, 0.7, 0.1]), 6))
    return plants.joined(green), plants.joined(dark)


def _fronds(rng, count, start, rise, bend, long):
    """Stiff feathered leaves round one middle: their middle ribs and their leaflets."""
    ribs, places, ways, sizes = [], [], [], []
    for k in range(count):
        turn, size, first = 2.4 * k + rng.normal(0, 0.15), rng.uniform(*long), rng.uniform(*rise)
        out = np.array([np.cos(turn), np.sin(turn), 0])
        t = np.linspace(0, 1, 46)
        angle = first - rng.uniform(*bend) * t**1.4
        along = out * np.cos(angle)[:, None] + (0, 0, 1) * np.sin(angle)[:, None]
        spine = start * out * (1, 1, 0) + (0, 0, rng.uniform(-0.03, 0.02)) + np.cumsum(along, axis=0) * size / 46
        ribs.append(plants.tube(spine[::5], np.linspace(0.0075, 0.0018, 10), 4))
        across = np.array([-out[1], out[0], 0]) + rng.normal(0, 0.06, 3)
        up = np.cross(along, across)
        for sign in (1, -1):
            places.append(spine[6:])
            ways.append((sign * across + 0.45 * along + 0.28 * up + rng.normal(0, 0.04, (46, 3)))[6:])
            sizes.append((size * (0.135 * np.sin(np.pi * (0.10 + 0.86 * t)) ** 0.6 + 0.01))[6:])
    places, ways, sizes = np.vstack(places), np.vstack(ways), np.concatenate(sizes)
    return plants.joined(ribs), plants.leaves(places, ways, sizes, 0.0115, None, LEAFLET, LEAFLET_FACES)


def cycad(rng):
    """A low cycad, about 1.6 across: its barrel of a trunk with old leaf feet and dead leaves, and its crown."""
    high, thick = rng.uniform(0.24, 0.44), rng.uniform(0.15, 0.21)
    z = np.linspace(-0.08, 1, 9)
    trunk = plants.tube(
        np.column_stack([0 * z, 0 * z, high * z]), thick * np.sqrt((1.02 - z.clip(0) ** 3.2).clip(0.02)), 14
    )
    count = int(560 * (high + 0.1))
    t, turn = (np.arange(count) + 0.5) / count, 2.39996 * np.arange(count)
    around = thick * np.sqrt((1.02 - t**3.2).clip(0.02))
    out = np.column_stack([np.cos(turn), np.sin(turn), 0 * t])
    places = out * around[:, None] + (0, 0, 1) * (high * t)[:, None]
    ways = out + (0, 0, 1) * (0.35 + 1.1 * t**3)[:, None] + rng.normal(0, 0.10, (count, 3))
    feet = plants.leaves(places, ways, rng.uniform(0.030, 0.052, count), 0.052, None, FOOT, FOOT_FACES)
    up = (0, 0, high)
    dead = _fronds(rng, rng.integers(5, 9), 0.7 * thick, (-0.5, 0.25), (0.7, 1.1), (0.45, 0.65))
    green = _fronds(rng, rng.integers(20, 28), 0.25 * thick, (0.45, 1.42), (0.45, 0.95), (0.65, 0.95))
    wood = [trunk, feet, *((v + up, f) for v, f in dead)]
    return plants.joined(wood), plants.joined([(v + up, f) for v, f in green])
