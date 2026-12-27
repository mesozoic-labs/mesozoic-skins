"""Lay long strips of skin, such as the sides of eight arms, side by side in an image.

Blender leaves much of the image empty between strips that run to a point. In trials eight arms filled 41 to 49 percent
of it when Blender packed them, and 50 to 55 when they were laid out like this.
"""

import numpy as np


def _sides(corners, rows):
    """The left and the right edge of a piece at these heights. corners are the corners of its triangles, three by
    three."""
    a, b = corners.reshape(-1, 3, 2), np.roll(corners.reshape(-1, 3, 2), -1, 1)
    p = np.concatenate([a + t * (b - a) for t in np.linspace(0, 1, 6)]).reshape(-1, 2)
    at = np.clip(np.searchsorted(rows, p[:, 1]), 1, len(rows) - 1)
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    for i in (at, at - 1):
        np.minimum.at(left, i, p[:, 0])
        np.maximum.at(right, i, p[:, 0])
    return left, right


def _turned(p, angle):
    out = p @ np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
    return out - out.min(0)


def side_by_side(uv, label, gap=0.003, tries=3000, seed=2):
    """Lay long tapering pieces side by side, head to tail, and one of them across their ends.

    uv, (triangles, 3, 2), are the pieces lying anywhere, as atlas.unwrap() leaves them after enough iterations, and
    label names the piece of each triangle. The size of the pieces against each other stays the same. gap is the space
    between them as a share of the image. For each piece that may lie across, tries arrangements are looked at.
    """
    rng, ways, tall = np.random.default_rng(seed), [], 0
    for name in np.unique(label):
        p = uv[label == name].reshape(-1, 2).astype(float)
        upright = min(np.linspace(0, np.pi, 180, endpoint=False), key=lambda a: np.ptp(_turned(p, a)[:, 0]))
        ways.append([_turned(p, upright + a + b) for b in (0, np.pi) for a in np.deg2rad((-6, -4, -2, 0, 2, 4, 6))])
        tall = max(tall, *(w[:, 1].max() for w in ways[-1]))
    rows, gap = np.linspace(0, tall, 500), gap * 1.3 * tall
    # Each of them may stand on the lower or on the upper edge.
    ways = [[w + (0, up) for w in piece for up in (0, tall - w[:, 1].max())] for piece in ways]
    sides = [[_sides(w, rows) for w in piece] for piece in ways]

    def row(order, way):
        """Where each piece stands when they are pushed together, and how wide they are in all."""
        end, at = np.zeros(len(rows)), []
        for i in order:
            left, right = sides[i][way[i]]
            at.append(max(np.max(end - left), -left.min()) + gap)
            end = np.maximum(end, right + at[-1])
        return end.max(), at

    best = np.inf, None
    for across in range(len(ways)):
        lying = min((_turned(w, np.pi / 2) for w in ways[across]), key=lambda w: w[:, 1].max())
        order = rng.permutation([i for i in range(len(ways)) if i != across])
        way, now = rng.integers(len(ways[0]), size=len(ways)), np.inf
        for t in range(tries):
            one, two = order.copy(), way.copy()
            i, j = rng.integers(len(one), size=2)
            if t % 2:
                one[i], one[j] = one[j], one[i]
            else:
                two[one[i]] = rng.integers(len(ways[0]))
            wide = row(one, two)[0]
            if wide < now * (1 + 0.01 * (1 - t / tries) * rng.random() ** 2):
                order, way, now = one, two, wide
            side = max(wide, tall + lying[:, 1].max() + 2 * gap) + gap
            if side < best[0]:
                best = side, (across, lying, one, two)
    side, (across, lying, order, way) = best
    out, names = np.empty_like(uv), np.unique(label)
    for i, x in zip(order, row(order, way)[1]):
        out[label == names[i]] = ((ways[i][way[i]] + (x, gap)) / side).reshape(-1, 3, 2)
    out[label == names[across]] = ((lying + (gap, tall + 2 * gap)) / side).reshape(-1, 3, 2)
    return out
