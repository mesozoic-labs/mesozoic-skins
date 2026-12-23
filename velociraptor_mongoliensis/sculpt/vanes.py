"""Paint feathers: the shaft, the barbs and the splits between them, the marks of single feathers and their worn edges.

Every feather has a place of its own in the image. What it looks like there depends on where the pixel lies on that
feather, on where it lies on the body, and on a few random numbers that belong to the feather. So no two are alike, and
the left side does not repeat the right one.
"""

import numpy as np

import markings
from adult import number
from markings import TONE
from sculptkit import feathers
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

#: This much of each feather, from its root, lies hidden under others. In the image it is squeezed into a narrow strip.
HIDDEN, STRIP = 0.42, 0.08
#: Millimetres from one painted barb to the next. Real ones stand closer, but the image cannot show them.
BARB = {"body": 0.95, "flight": 0.80, "close": 0.42}


def height(along):
    """How high in its place in the image a point of a feather is drawn. along runs from 0 at the root to 1 at the tip."""
    return np.interp(along, [0, HIDDEN, 1], [0, STRIP, 1])


def lay_out(width, length, detail, neighbors, size, margin=2):
    """A place in the image for every feather: its corner and its span in UV.

    detail says how many times finer than the rest a feather is drawn. Feathers of about the same height stand in rows.
    neighbors sorts them there, so that feathers of like colors lie side by side: seen small, the image blurs across them.
    """
    order = np.argsort(neighbors, kind="stable")
    tall = length * detail * (1 - HIDDEN) / (1 - STRIP)
    tall = np.exp(np.ceil(np.log(tall) / 0.05) * 0.05)
    corner, span = np.empty((len(width), 2)), np.empty((len(width), 2))
    corner[order], span[order], scale = feathers.lay_out((width * detail)[order], tall[order], margin, size)
    return corner, span, scale


def barbs(u, t, number, width, length, loose, chance, spacing):
    """The vane at places on feathers: u from -1 to 1 across and t from 0 at the root to 1 at the tip.

    chance has one row of eight random numbers for each place, the same all over one feather. Returns how light each barb
    is (around 0), how much a place belongs to a split between barbs, and how much to the shaft.
    """
    off = np.abs(u)
    a, s = off * width / 2, t * length
    # Barbs leave the shaft and bend toward the tip. Each keeps the place on the shaft that it comes from.
    start = (
        s - a * (1.05 + 0.40 * off) + loose * 0.9 * noise(np.column_stack([s / 7, u * 1.5, number * 7.13]), 1, 2, 21)
    )
    side = np.where(u > 0, 40.0, 0.0)
    fine = noise(np.column_stack([start / spacing, side + 0.5 * off, number * 3.71]), 1, 1, 22)
    clump = noise(np.column_stack([start / (3.6 * spacing), side + 0.7 * off, number * 1.93]), 1, 2, 23)
    # A few splits run in from the edge along the barbs.
    split = np.zeros(len(u), np.float32)
    for k in range(4):
        place = (0.42 + 0.54 * chance[:, 2 * k]) * length
        deep, there = 0.25 + 0.6 * chance[:, 2 * k + 1], chance[:, 2 * k + 1] < 0.35 + 0.5 * loose
        wide = (0.18 + 0.40 * step(off, deep, 1.05)) * np.minimum(1, width / 14)
        close = 1 - step(np.abs(start - place), 0.5 * wide, wide + 0.12)
        split = np.maximum(split, ((u > 0) == (k % 2)) * there * close * step(off, deep - 0.05, deep + 0.15))
    quill = 0.5 * np.minimum(0.9, 0.055 * width) * (1.25 - 0.8 * t)
    shaft = np.exp(-((a / np.maximum(quill, 0.05)) ** 2)) * (1 - step(t, 0.90, 0.99))
    return 0.6 * fine + 0.7 * clump, split, shaft


def edge(u, t, start=0.62):
    """How close to its edge a place on a feather lies: 0 along the shaft, 1 at the outline."""
    return np.where(t < start, np.abs(u), np.hypot(u, (t - start) / (1 - start))).astype(np.float32)


def shaded(color, openness):
    """Darker where other feathers lie close above."""
    return color * (0.50 + 0.50 * step(openness, 0.02, 0.62))[:, None]


class Coat:
    """The painter of the body's feathers and of the coverts, for atlas.bake()."""

    def __init__(self, body, form, shown, rng):
        """shown is how much of each feather its neighbors leave free, as a share of its length."""
        self.body, self.length, self.width = body, form["feather_length"], form["feather_width"]
        self.loose, self.tract = form["feather_loose"], form["feather_tract"]
        self.shown = shown
        self.chance = rng.random((len(self.length), 16)).astype(np.float32)

    def __call__(self, spot):
        k = np.rint(spot.owner).astype(int)
        u, t, r = spot.across, spot.along, self.chance[k]
        width, length, loose = (a[k].astype(np.float32) for a in (self.width, self.length, self.loose))
        tone, split, shaft = barbs(u, t, k.astype(np.float32), width, length, loose, r[:, :8], BARB["body"])
        rho = edge(u, t)
        # Small and downy feathers melt into each other. Large closed ones show one by one.
        single = np.interp(length, [8, 40], [0.35, 1.0]).astype(np.float32) * (1 - 0.45 * step(loose, 0.6, 1.0))

        # Each feather carries its own piece of the body's pattern, not quite in line with the next one's.
        shift = (r[:, 8:11] - 0.5) * (single * np.minimum(0.16 * length, 7))[:, None]
        base, streak, rim, center = markings.coat(self.body, spot.p + shift, spot.n)
        wing = np.isin(self.tract[k], ("arm", "covert"))
        if wing.any():
            base[wing], rim[wing], center[wing], streak[wing] = self._wing(spot, k, u, t, wing)

        a = np.abs(u) * width / 2
        spec = number("pattern", "streaks")
        line = np.exp(-((a / np.maximum(spec["width"] * width / 2 * (1.5 - 0.6 * t), 0.22)) ** 2.5))
        line *= (
            step(t, 0.35, 0.60)
            * (1 - step(t, 0.90, 1.0))
            * (0.55 + 0.45 * step(r[:, 11], 0.05, 0.5))
            * (r[:, 11] > 0.08)
        )
        color = mix(base, base * [0.80, 0.79, 0.79], center * (1 - step(rho, 0.30, 0.85)) * step(t, 0.3, 0.6))
        color = mix(color, TONE["mark"], spec["strength"] * streak * np.clip(line + 0.12 * tone * line, 0, 1))
        color = mix(color, TONE["edge"], rim * step(rho + 0.10 * tone, 0.70, 0.99))
        color = mix(color, TONE["shaft"], 0.42 * shaft * (1 - streak) * (1 - 0.7 * loose))

        # Loose feathers part into single barbs toward the edge. Between them the next feather shows, in the shade.
        open_ = loose * step(rho, 0.45, 1.0) * step(tone, 0.02, 0.34)
        gap = np.maximum(split, 0.85 * open_)
        color = color * (1 + 0.16 * tone)[:, None]
        color = mix(color, base * 0.74, 0.70 * gap)
        # Down, in the shade of the feathers above. On pale feathers it is pale too.
        root = 1 - step(t, 1 - 2.2 * self.shown[k], 1 - 1.05 * self.shown[k])
        color = mix(color, 0.62 * base + 0.20 * TONE["down"], 0.90 * root)

        # Feathers differ a little in value, warmth and wear.
        color = color * (1 + 0.14 * single * (r[:, 12] - 0.5) + 0.10 * noise(spot.p, 34, 2, 61))[:, None]
        warm = 0.055 * single * (r[:, 13] - 0.5) + 0.03 * noise(spot.p, 120, 2, 62)
        color = color * np.column_stack([1 + warm, np.ones(len(k)), 1 - 1.3 * warm])
        worn = step(r[:, 14], 0.72, 1.0) * step(rho, 0.35, 1.0) * single
        color = mix(color, color * 0.6 + 0.4 * TONE["edge"], 0.55 * worn)
        relief = np.minimum(1, width / 9) * (0.055 * tone + 0.17 * shaft - 0.20 * gap)
        return {"color": np.clip(shaded(color, spot.open), 0.02, 0.96), "relief": relief}

    def _wing(self, spot, k, u, t, wing):
        """The coverts of the wing: warm brown, with a dark band before a pale tip. On the inside of the wing they are pale."""
        k, u, t = k[wing], u[wing], t[wing]
        p, r = spot.p[wing], self.chance[k]
        large = self.tract[k] == "covert"
        inside = step(-spot.n[wing, 1] * np.sign(p[:, 1]), -0.1, 0.5)
        base = mix(TONE["covert"], TONE["back"], np.where(large, 0.10, 0.42) + 0.25 * noise(p, 40, 2, 51))
        base = mix(base, TONE["vane"], 0.80 * inside)
        size = np.interp(self.length[k], [12, 45], [0.0, 1.0])
        at = t + 0.10 * u * u + 0.03 * (r[:, 9] - 0.5)
        band = step(at, 0.76, 0.82) * (1 - step(at, 0.925, 0.96))
        base = mix(base, TONE["band"], (0.82 * large + 0.35 * ~large) * size * band * (1 - 0.6 * inside))
        base = mix(base, TONE["tip"], (0.85 * large + 0.35 * ~large) * size * step(at, 0.94, 0.985))
        return base, np.where(large, 0.45, 0.60) * (1 - inside), np.where(large, 0.2, 0.5) * (1 - inside), 0.0


class Flight:
    """The painter of the wing and tail feathers, for atlas.bake()."""

    def __init__(self, length, width, lean, kind, rng):
        """lean is the share of the width in front of the shaft, and kind is "wing" or "tail" for each feather."""
        self.length, self.width, self.lean, self.kind = length, width, lean, kind
        self.chance = rng.random((len(length), 16)).astype(np.float32)

    def __call__(self, spot):
        """spot.run is how far in from the farthest tip of the folded wing a place lies."""
        k = np.rint(spot.owner).astype(int)
        x, t, r = spot.across, spot.along, self.chance[k]
        below = spot.below > 0.5
        length, width = self.length[k].astype(np.float32), self.width[k].astype(np.float32)
        share = np.where(x > 0, self.lean[k], 1 - self.lean[k]).astype(np.float32)
        loose = np.full(len(k), 0.12, np.float32)
        tone, split, shaft = barbs(x, t, k + 400.0, 2 * share * width, length, loose, r[:, :8], BARB["flight"])
        a, rho = np.abs(x) * share * width, edge(x, t, 0.80)
        rear = step(-x, 0.0, 0.8)

        base = mix(
            TONE["quill"], TONE["vane"], np.clip(0.50 * rear + 0.7 * below + 0.25 * noise(spot.p, 50, 2, 71), 0, 1)
        )
        spec = number("pattern", "wing")
        # In the folded wing the bands run on from feather to feather, each a little out of line. They follow the barbs.
        run = spot.run + 0.30 * a + 5.0 * (r[:, 8] - 0.5) + 2.5 * (x > 0) * (r[:, 9] - 0.5) + 1.5 * tone
        wave = np.cos(2 * np.pi * (run - spec["first"]) / spec["apart"])
        turn = np.cos(np.pi * spec["share"])
        band = step(wave, turn - 0.22, turn + 0.22) * step(t, 0.10, 0.30)
        tip = (1 - t) * length + 0.10 * a + 1.2 * tone
        # Before the pale tip each feather has a dark band of its own.
        band = np.maximum(band, (1 - step(tip, spec["tip"] + 7, spec["tip"] + 11)) * 0.9)
        end = 1 - step(tip, 0.72 * spec["tip"], 1.12 * spec["tip"])
        tail = self.kind[k] == "tail"
        if tail.any():
            shift = np.zeros((tail.sum(), 3), np.float32)
            shift[:, 0] = 7 * (r[tail, 8] - 0.5) + 1.2 * tone[tail] + 0.25 * a[tail]
            band[tail], end[tail] = markings.tail_bands(spot.p[tail] + shift)
        color = mix(base, TONE["band"], 0.90 * band * (1 - 0.40 * below) * (1 - 0.20 * rear))
        color = mix(color, TONE["tip"], 0.88 * end)
        color = mix(color, mix(TONE["quill_shaft"], TONE["vane"], 0.75 * below), 0.80 * shaft)
        color = color * (1 + 0.15 * tone)[:, None]
        # Edges are bleached and worn, most at the tip.
        color = mix(color, TONE["edge"], step(rho + 0.06 * tone, 0.90, 1.0) * (0.45 + 0.35 * step(t, 0.7, 1.0)))
        color = mix(color, color * 0.5, 0.8 * split)
        color = color * (1 + 0.10 * (r[:, 12] - 0.5) + 0.05 * noise(spot.p, 60, 2, 72))[:, None]
        warm = 0.05 * (r[:, 13] - 0.5)
        color = color * np.column_stack([1 + warm, np.ones(len(k)), 1 - 1.3 * warm])
        relief = 0.045 * tone + 0.30 * shaft - 0.28 * split
        return {"color": np.clip(shaded(color, spot.open), 0.02, 0.96), "relief": relief}


class Close:
    """Barbs as fine as they are seen from close by, drawn once for a few sorts of feathers.

    The color image is too coarse for them. So the renders lay a second image over it, which many feathers share: each
    takes the one that was drawn for its size and looseness. Red is how light a barb is, green its height, and blue
    where the vane is open.
    """

    #: Length and width in millimetres of the feathers that are drawn, how loose they are, and how many of each.
    SORTS = [(5, 1.5, 0.5, 6), (9, 2.4, 0.5, 6), (14, 4.0, 0.5, 6), (22, 6.2, 0.3, 4), (22, 6.2, 0.75, 4), (33, 9.0, 0.5, 4),
             (33, 9.0, 0.95, 5), (46, 12.5, 0.5, 5), (46, 12.5, 0.95, 5), (56, 13.5, 0.6, 5), (75, 18.0, 0.12, 4), (120, 19.5, 0.12, 4),
             (158, 21.0, 0.12, 4)]  # fmt: skip

    def __init__(self, size=2048, seed=4):
        rng = np.random.default_rng(seed)
        self.sort = np.repeat(np.arange(len(self.SORTS)), [s[3] for s in self.SORTS])
        length, width, loose = np.array(self.SORTS, float)[self.sort, :3].T
        self.corner, self.span, self.scale = lay_out(width, length, np.ones(len(length)), np.arange(len(length)), size)
        self.image = np.zeros((size, size, 3), np.float32)
        self.image[:] = (0.5, 0.35, 0.0)
        for i in range(len(length)):
            (x0, y0), (x1, y1) = np.rint(self.corner[i] * size), np.rint((self.corner[i] + self.span[i]) * size)
            x, y = np.meshgrid(np.arange(x0 - 1, x1 + 1), np.arange(y0 - 1, y1 + 1))
            u = np.clip((x + 0.5 - x0) / (x1 - x0) * 2 - 1, -1, 1).ravel()
            t = np.interp((y + 0.5 - y0).ravel() / (y1 - y0), [0, STRIP, 1], [0, HIDDEN, 1])
            full = np.ones(len(u))
            tone, split, shaft = barbs(u, t, i * full, width[i] * full, length[i] * full, loose[i] * full,
                                       np.tile(rng.random(8), (len(u), 1)), BARB["close"])  # fmt: skip
            open_ = loose[i] * step(edge(u, t), 0.40, 1.0) * step(tone, 0.0, 0.25)
            gap = np.maximum(split, 0.9 * open_)
            rows, columns = (size - 1 - y.ravel()).astype(int), x.ravel().astype(int)
            good = (rows >= 0) & (rows < size) & (columns >= 0) & (columns < size)
            high = np.clip(0.35 + 0.30 * tone + 0.55 * shaft * min(1, width[i] / 9) - 0.35 * gap, 0, 1)
            self.image[rows[good], columns[good]] = np.column_stack([np.clip(0.5 + 0.6 * tone, 0, 1), high, gap])[good]

    def place(self, length, width, loose, owner, across, along, rng):
        """UVs in the shared image for points on feathers. Half of the feathers are turned over, so that fewer look alike."""
        sorts = np.array(self.SORTS, float)
        away = (np.log(length[:, None] / sorts[:, 0]) ** 2 + 0.5 * np.log(width[:, None] / sorts[:, 1]) ** 2
                + 0.5 * (loose[:, None] - sorts[:, 2]) ** 2)  # fmt: skip
        first = np.concatenate([[0], np.cumsum(sorts[:, 3])])[:-1]
        best = away.argmin(1)
        pick = (first[best] + rng.random(len(length)) * sorts[best, 3]).astype(int)
        turn = np.where(rng.random(len(length)) < 0.5, -1.0, 1.0)[owner]
        place = np.stack([0.5 + 0.5 * turn * across, height(along)], -1)
        return self.corner[pick][owner] + place * self.span[pick][owner]
