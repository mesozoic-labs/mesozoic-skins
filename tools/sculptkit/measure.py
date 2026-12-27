"""Measure a finished mesh and its paint, and hold them against the numbers that they were made from. Places are in mm,
volumes in cubic meters."""

from collections import Counter

import numpy as np

from . import tones
from .crossing import edges, itself, meets
from .soft import feet
from .surface import normals, pieces


class Table:
    """What was measured beside what was wanted. whole names the units that are shown without decimals."""

    def __init__(self, whole=("", "mm", "deg")):
        self.rows, self.whole = [], whole

    def row(self, name, got, want, unit="m", low=None, high=None):
        """Keep one line. low and high are the range that is let pass, 3 percent either way if none is given."""
        low, high = want - 0.03 * abs(want) if low is None else low, want + 0.03 * abs(want) if high is None else high
        self.rows.append((name, got, want, unit, "" if low <= got <= high else "outside"))

    def show(self):
        """Print the lines kept so far, and forget them."""
        wide = max(len(r[0]) for r in self.rows)
        print(f"{'':{wide}}  {'measured':>9} {'wanted':>9} {'difference':>11}")
        for name, got, want, unit, note in self.rows:
            style = ",.0f" if unit in self.whole else ".3f"
            print(f"{name:{wide}}  {got:>9{style}} {want:>9{style}} {got - want:>+11{style}} {unit:6} {note}")
        self.rows.clear()


class Probe:
    """Measures a closed mesh with straight lines."""

    def __init__(self, v, f):
        self.v, self.f, self.corners = v, f, v[f]

    def near(self, place, reach):
        """The same with only the skin around a place: much faster for short lines."""
        close = (np.linalg.norm(self.v - place, axis=1) < reach)[self.f].any(1)
        return Probe(self.v, self.f[close])

    def cuts(self, start, way):
        """Every distance at which a straight line passes the skin, in order."""
        start, way = np.asarray(start, float), np.asarray(way, float) / np.linalg.norm(way)
        u, r, t = meets(start, way, *(self.corners[:, i] for i in range(3)))
        return np.sort(t[(u >= 0) & (r >= 0) & (u + r < 1) & (t > 0)])

    def reach(self, start, way):
        """From a point inside to where the line first leaves the skin."""
        found = self.cuts(start, way)
        return found[0] if len(found) else np.nan

    def across(self, start, way):
        """The whole width through a point inside."""
        return self.reach(start, way) + self.reach(start, -np.asarray(way, float))


class Flesh:
    """Tells which points lie in the flesh: a line from there in any direction leaves the skin an odd number of times.
    How far they lie from the skin is what `mesh.Solid` tells."""

    WAY = np.array([0.31, 0.44, 0.84])

    def __init__(self, probe):
        # Seen along the line only the triangles whose box holds the point can be met.
        self.probe, self.view = probe, np.linalg.svd(self.WAY[None])[2][1:]
        flat = probe.corners @ self.view.T
        self.low, self.high = flat.min(1), flat.max(1)

    def __contains__(self, p):
        at = self.view @ p
        near = ((self.low <= at) & (self.high >= at)).all(1)
        return len(Probe(self.probe.v, self.probe.f[near]).cuts(p, self.WAY)) % 2 == 1


def volume(v, f, at=(0, 0, 0)):
    """The volume of a closed mesh. An open one counts as closed by straight lines from its border to the place at."""
    a, b, c = (v[f[:, i]] - np.asarray(at, float) for i in range(3))
    return (a * np.cross(b, c)).sum() / 6e9


def beyond(v, f, axis, at):
    """The volume beyond a plane across one of the axes. The cut lies in that plane, so measured from there it adds
    nothing."""
    flat, start = v.copy(), np.zeros(3)
    flat[:, axis] = np.maximum(flat[:, axis], at)
    start[axis] = at
    return volume(flat, f[v[f][:, :, axis].max(1) > at], start)


def pieces_volume(v, f):
    """The volume of many small pieces that are open where they stand on the skin."""
    piece, foot = feet(v, f)
    return volume(v - foot[piece], f)


def tunnels(v, f):
    """How many holes go right through a closed mesh. For one piece without any, corners less edges plus faces are
    two."""
    used = np.unique(f)
    count = len(np.unique(pieces(f, len(v))[1][used]))
    return count - (len(used) - len(edges(f)) + len(f)) / 2


def closed(v, f, row):
    """Lines for a table, kept by its row(), that say whether the skin is one closed piece without faults."""
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    count = Counter(np.unique(np.sort(edge, 1), axis=0, return_counts=True)[1].tolist())
    alone = sum(n for k, n in count.items() if k != 2)
    row("edges of the skin that are not shared by two triangles", alone, 0, "", 0, 0)
    row("triangles of the skin that lie the wrong way round", len(edge) - len(np.unique(edge, axis=0)), 0, "", 0, 0)
    row("places where the skin passes through itself", len(itself(v, f)), 0, "", 0, 0)
    row("pieces of the skin", pieces(f, len(v))[0], 1, "", 1, 1)
    row("tunnels through the skin", tunnels(v, f), 0, "", 0, 0)


def off_shading(v, f):
    """By how many degrees each triangle lies off the shading of its corners at most. Where many lie more than 25
    degrees off, the skin shows saw teeth."""
    cross, normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), normals(v, f)
    flat = cross / np.maximum(np.linalg.norm(cross, axis=1, keepdims=True), 1e-12)
    return np.rad2deg(np.arccos(np.clip((normal[f] * flat[:, None]).sum(2).min(1), -1, 1)))


def stays_below(values, weight, share):
    """The value that this share of the skin stays below. weight is how much each value counts, such as the area of its
    triangle: some are hundreds of times as large as others."""
    order = values.argsort()
    total = weight[order].cumsum()
    return values[order[np.searchsorted(total, share * total[-1])]]


class Paint:
    """The colors of a finished skin with the vertices v.

    images holds for each of its images the triangles on it, the places of their corners there, (triangles, 3, 2), and
    the pixels as sRGB from 0 to 255: {name: (f, uv, pixels)}. Colors come back as L*a*b*, see `tones`.
    """

    def __init__(self, v, images):
        self.v, self.images = v, images

    def area(self, f):
        """How large triangles are."""
        a, b, c = (self.v[f[:, i]] for i in range(3))
        return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2

    def at(self, name, uv):
        """The colors at places on an image, smoothly between pixels."""
        image = self.images[name][2]
        tall, wide = image.shape[:2]
        x, y = np.clip(uv[:, 0] * wide - 0.5, 0, wide - 1.001), np.clip((1 - uv[:, 1]) * tall - 0.5, 0, tall - 1.001)
        i, j = y.astype(int), x.astype(int)
        a, b = (y - i)[:, None], (x - j)[:, None]
        pick = lambda i, j: image[i, j].astype(np.float32)  # noqa: E731
        above, below = pick(i, j) * (1 - b) + pick(i, j + 1) * b, pick(i + 1, j) * (1 - b) + pick(i + 1, j + 1) * b
        return tones.lab((above * (1 - a) + below * a) / 255)

    def seams(self):
        """Every edge of the mesh along which the skin was cut: its two vertices, the numbers of the images on its two
        sides, the lower one first, and how far the colors there lie apart. Two that are less than 2 apart look the
        same.

        The images do not show the finest grain equally sharp. That is no border, so the color is averaged along each
        edge.
        """
        names, triangles, places = [*self.images], *([image[i] for image in self.images.values()] for i in (0, 1))
        f, uv = np.vstack(triangles), np.concatenate(places)
        image = np.tile(np.repeat(np.arange(len(names)), [len(own) for own in triangles]), 3)
        edge = np.concatenate([f[:, [i, (i + 1) % 3]] for i in range(3)])
        place = np.concatenate([uv[:, [i, (i + 1) % 3]] for i in range(3)])
        turned = edge[:, 0] > edge[:, 1]
        edge[turned], place[turned] = edge[turned][:, ::-1], place[turned][:, ::-1]
        order = np.lexsort(edge.T)
        edge, place, image = edge[order], place[order], image[order]
        one = np.flatnonzero((edge[1:] == edge[:-1]).all(1))
        cut = one[(image[one] != image[one + 1]) | (np.abs(place[one] - place[one + 1]).max((1, 2)) > 1e-6)]
        t = np.linspace(0.1, 0.9, 5)
        color = []
        for side in (cut, cut + 1):
            spots = (place[side][:, None, 0] * (1 - t[:, None]) + place[side][:, None, 1] * t[:, None]).reshape(-1, 2)
            own = np.repeat(image[side], len(t))
            c = np.zeros((len(spots), 3))
            for k, name in enumerate(names):
                c[own == k] = self.at(name, spots[own == k])
            color.append(c.reshape(len(cut), len(t), 3).mean(1))
        sides = np.sort(np.column_stack([image[cut], image[cut + 1]]), 1)
        return edge[cut], sides, np.linalg.norm(color[0] - color[1], axis=1)

    def shown(self, regions, count=300_000, seed=1):
        """The mean color of each region, {name: true or false for every vertex}, at places strewn evenly over the skin,
        so many on every image."""
        rng, spots, out = np.random.default_rng(seed), {}, {}
        for name, (f, *_) in self.images.items():
            area = self.area(f)
            spots[name] = rng.choice(len(f), count, p=area / area.sum()), rng.dirichlet((1, 1, 1), count)
        for region, own in regions.items():
            found = []
            for name, (f, uv, _) in self.images.items():
                pick, share = spots[name]
                some = own[f[pick]].all(1)
                if some.any():
                    found.append(self.at(name, (uv[pick[some]] * share[some][:, :, None]).sum(1)))
            out[region] = np.vstack(found).mean(0)
        return out
