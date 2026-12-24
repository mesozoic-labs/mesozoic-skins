"""Paint feathers: the shaft, the barbs and the splits between them, the marks of single feathers and their worn edges.

Every feather has a place of its own in the image. What it looks like there depends on where the pixel lies on that
feather, on where it lies on the body, and on a few random numbers that belong to the feather. So no two are alike, and
the left side does not repeat the right one.
"""

import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt

import markings
import plumage
from adult import HEAD, SPINE, number
from markings import TONE
from sculptkit import feathers
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

#: Of most feathers this much, from the root, lies hidden under others. In the image it is squeezed into a narrow strip.
HIDDEN, STRIP = 0.42, 0.08
#: Millimeters from one painted barb to the next. Real ones stand closer, but the image cannot show them.
BARB = {"body": 0.95, "flight": 0.80, "close": 0.42}
#: How far a barb runs along the shaft for each millimeter away from it: in a closed vane, in down, and in the short
#: feathers above the ankle, which look like hair.
LEAN = {"vane": 1.05, "down": 2.0, "hair": 4.5}
#: How far apart the finest barbs of the last two lie, in millimeters.
CLOSE = {"down": 0.46, "hair": 0.38}
#: White in the image of the edges means at least this many millimeters in from the edge.
EDGE = 5.0


def height(along):
    """How high in its place in the image a point of a feather is drawn. along runs from the root, 0, to the tip, 1."""
    return np.interp(along, [0, HIDDEN, 1], [0, STRIP, 1])


def lay_out(width, length, detail, neighbors, size, margin=2):
    """A place in the image for every feather: its corner and its span in UV.

    detail says how many times finer than the rest a feather is drawn. Feathers of about the same height stand in rows.
    neighbors sorts them there, so that feathers of like colors lie side by side: seen small, the image blurs across.
    """
    order = np.argsort(neighbors, kind="stable")
    tall = length * detail * (1 - HIDDEN) / (1 - STRIP)
    tall = np.exp(np.ceil(np.log(tall) / 0.05) * 0.05)
    corner, span = np.empty((len(width), 2)), np.empty((len(width), 2))
    corner[order], span[order], scale = feathers.lay_out((width * detail)[order], tall[order], margin, size)
    return corner, span, scale


def barbs(u, t, number, width, length, loose, chance, spacing, lean=LEAN["vane"], calm=False):
    """The vane at places on feathers: u from -1 to 1 across and t from 0 at the root to 1 at the tip.

    chance has one row of eight random numbers for each place, the same all over one feather. In a calm vane fewer
    barbs hang together, or the broad ones of the coat would look like the ribs of a leaf. Returns how light each barb
    is (around 0), how much a place belongs to a split between barbs, and how much to the shaft.
    """
    off = np.abs(u)
    a, s = off * width / 2, t * length
    # Barbs leave the shaft and bend toward the tip. Each keeps the place on the shaft that it comes from.
    start = (
        s - a * (lean + 0.40 * off) + loose * 0.9 * noise(np.column_stack([s / 7, u * 1.5, number * 7.13]), 1, 2, 21)
    )
    spacing = spacing * np.hypot(1, lean) / np.hypot(1, LEAN["vane"])
    side = np.where(u > 0, 40.0, 0.0)
    fine = noise(np.column_stack([start / spacing, side + 0.5 * off, number * 3.71]), 1, 1, 22)
    together = 1.8 if calm else 3.6
    clump = noise(np.column_stack([start / (together * spacing), side + 0.7 * off, number * 1.93]), 1, 2, 23)
    # A few splits run in from the edge along the barbs.
    split = np.zeros(len(u), np.float32)
    for k in range(4):
        place = (0.42 + 0.54 * chance[:, 2 * k]) * length
        deep, there = 0.25 + 0.6 * chance[:, 2 * k + 1], chance[:, 2 * k + 1] < 0.35 + 0.5 * loose
        wide = (0.18 + 0.40 * step(off, deep, 1.05)) * np.minimum(1, width / 14) + 0.12
        # Where the image cannot show one so narrow, it gets wider and fainter, or it would come out as a row of dots.
        drawn = np.maximum(wide, 0.9 * spacing)
        close = (1 - step(np.abs(start - place), 0.35 * drawn, drawn)) * np.clip(wide / drawn, 0.35, 1)
        split = np.maximum(split, ((u > 0) == (k % 2)) * there * close * step(off, deep - 0.05, deep + 0.15))
    quill = 0.5 * np.minimum(0.9, 0.055 * width) * (1.25 - 0.8 * t)
    shaft = np.exp(-((a / np.maximum(quill, 0.05)) ** 2)) * (1 - step(t, 0.90, 0.99))
    # In downy feathers the barbs do not lie together in strands.
    tone = 0.70 * fine + (0.30 - 0.14 * loose) * clump if calm else 0.6 * fine + (0.62 - 0.40 * loose) * clump
    return tone, split, shaft


def strands(u, t, number, width, length, inset, lean, ends, apart, pixel, fray=0.40):
    """The barbs of down and of hair-like feathers, each by itself: how light it is, around 0, and how far a place lies
    between them, where the next feather shows.

    inset is how far in from the outline a place lies, and ends how far in from there the barbs begin to part. apart is
    the distance from barb to barb, square to them. All of these and pixel are millimeters. fray is how much of its
    thickness a barb loses up to the outline.
    """
    off = np.abs(u)
    a, s = off * width / 2, t * length
    # They leave the shaft at a wider angle and bend toward the tip, each a little in its own way.
    x = (s - a * lean * (0.72 + 0.42 * off)) / (apart * np.hypot(1, lean))
    x = x + 0.80 * noise(np.column_stack([s / 6, 2 * u, number * 5.37]), 1, 2, 24)
    which = np.floor(x)

    def chance(seed):
        turn = which * 12.9898 + (u > 0) * 78.233 + number.astype(float) * 37.719 + seed
        return np.modf(np.abs(np.sin(turn)) * 43758.5453)[0].astype(np.float32)

    soft = np.clip(0.6 * pixel / apart, 0.10, 0.30)
    # Toward the outline each gets thinner, and one in three ends before it.
    left = inset - ends * np.clip(3 * chance(1.0) - 2, 0, 1)
    half = (0.5 + soft) * (1 - fray * (1 - step(left, 0, ends))) * step(left, -0.4, 0.4)
    middle = np.abs(x - which - 0.5)
    tone = 1.4 * (chance(2.0) - 0.5) + 0.25 * noise(np.column_stack([x, s / 9, number]), 1, 1, 25)
    return tone + 0.15 - 2.2 * middle**2, step(middle, half - soft, half + soft)


def edge(u, t, start=0.62):
    """How close to its edge a place on a feather lies: 0 along the shaft, 1 at the outline."""
    return np.where(t < start, np.abs(u), np.hypot(u, (t - start) / (1 - start))).astype(np.float32)


def shaded(color, openness, up, least=0.50):
    """Darker where other feathers lie close above, and warmer below, where the light comes back from the sand.

    up is the third part of the outward direction. least is what stays of the color in the narrowest gaps.
    """
    lit = color * (least + (1 - least) * step(openness, 0.02, 0.62))[:, None]
    return lit * (1 + step(-up, -0.4, 0.8)[:, None] * (0.05, -0.04, -0.08))


def limited(color, first=0.80, most=0.95):
    """Keep colors out of the last lights: from first on they grow slower and slower up to most.

    A color is dimmed as a whole by its lightest channel. Cut off one by one, the channels would turn cream to green.
    """
    top = np.maximum(color.max(1), 1e-3)
    room = most - first
    held = np.where(top > first, first + room * np.tanh((top - first) / room), top)
    return np.maximum(color * (held / top)[:, None], 0.02)


@njit(cache=True)
def _cover(uv, mask):
    """Mark the pixels whose middles the triangles cover."""
    size = len(mask)
    for corner in uv:
        x, y = corner[:, 0] * size - 0.5, (1 - corner[:, 1]) * size - 0.5
        area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(area) < 1e-9:
            continue
        for row in range(max(int(np.ceil(y.min())), 0), min(int(y.max()), size - 1) + 1):
            for column in range(max(int(np.ceil(x.min())), 0), min(int(x.max()), size - 1) + 1):
                b = ((x[2] - column) * (y[0] - row) - (x[0] - column) * (y[2] - row)) / area
                c = ((x[0] - column) * (y[1] - row) - (x[1] - column) * (y[0] - row)) / area
                if b >= 0 and c >= 0 and b + c <= 1:
                    mask[row, column] = True


class Outline:
    """How far in from the frayed outline of its feather a place lies. Pale rims follow it into every notch."""

    def __init__(self, uv, size, fine):
        """uv are the corners of the feathers' triangles, and fine is how many pixels each has for a millimeter."""
        mask = np.zeros((size, size), bool)
        _cover(np.asarray(uv, float), mask)
        self.away, self.fine = distance_transform_edt(mask).astype(np.float32), fine

    def __call__(self, place, feather):
        """In millimeters, for places in the image and the feathers that they belong to."""
        size = len(self.away)
        column, row = np.clip((place * size).astype(int), 0, size - 1).T
        return (self.away[size - 1 - row, column] - 0.5) / self.fine[feather]


class Coat:
    """The painter of the body's feathers and of the coverts, for atlas.bake()."""

    def __init__(self, body, form, chance, shown, threads, outline, middle):
        """chance holds 16 random numbers for each feather. shown is how much of it its neighbors usually leave free, as
        a share of its length, and how far along it the lowest place lies that one sees. threads says which ones are
        tufts of single threads. outline is an Outline. middle holds, for the half of each feather that shows, the place
        of its middle, the direction it faces, and how far along the feather it lies."""
        self.body, self.length, self.width = body, form["feather_length"], form["feather_width"]
        self.loose, self.tract, self.root = form["feather_loose"], form["feather_tract"], form["feather_root"]
        (self.shown, self.lowest), self.threads, self.outline = shown, threads, outline
        self.middle, self.facing, along = middle
        self.shaft = (self.middle - self.root) / along[:, None]
        self.chance = chance
        self.more = np.random.default_rng(12).random((len(self.length), 8)).astype(np.float32)
        # Behind the neck every feather has a color of its own. The small ones before it melt into each other.
        trunk, u = np.isin(self.tract, ("body", "tail")), body.spine(self.root)[0]
        self.apart = trunk * (1 - step(u, SPINE.neck_base - 45, SPINE.neck_base + 10))
        # Those of the shank are short and look like hair. Those of the belly, the thigh and the rump are downy.
        self.hair = self.apart * (1 - step(self.root[:, 2], 215, 262))
        self.downy = self.apart * step(self.loose, 0.58, 0.95) * (1 - self.hair)

    def kind(self):
        """How the barbs of each feather lie: the names in LEAN."""
        return np.select([self.hair > 0.5, self.downy > 0.5], ["hair", "down"], "vane")

    def __call__(self, spot):
        k = np.rint(spot.owner).astype(int)
        u, t, r = spot.across, spot.along, self.chance[k]
        inset = self.outline(spot.place, k).astype(np.float32)
        width, length, loose = (a[k].astype(np.float32) for a in (self.width, self.length, self.loose))
        more, apart, hair, downy = (a[k].astype(np.float32) for a in (self.more, self.apart, self.hair, self.downy))
        # Barbs finer than the pixels would only be noise.
        pixel = (1 / self.outline.fine[k]).astype(np.float32)
        spacing = np.maximum(BARB["body"], 2.5 * pixel)
        tone, split, shaft = barbs(u, t, k.astype(np.float32), width, length, loose, r[:, :8], spacing, calm=True)
        a, rho = np.abs(u) * width / 2, 1 - np.clip(inset / (0.5 * width), 0, 1)
        # Loose feathers part into single barbs toward the edge. Between them the next feather shows, in the shade.
        open_ = loose * step(rho, 0.45, 1.0) * step(tone, 0.02, 0.34)
        gap = 0.70 * np.maximum(split, 0.85 * open_)
        soft, strand = np.maximum(hair, downy), tone
        if soft.any():
            strand, gap = self._soft(k, u, t, inset, tone, gap, pixel)
        # Small and downy feathers melt into each other. Large closed ones show one by one.
        single = np.interp(length, [8, 40], [0.35, 1.0]).astype(np.float32) * (1 - 0.45 * step(loose, 0.6, 1.0))

        # Each feather carries its own piece of the body's pattern, not quite in line with the next one's.
        shift = (r[:, 8:11] - 0.5) * np.minimum(1.6 + 0.16 * single * length, 7)[:, None]
        where, roots, facing = spot.p + shift, self.root[k] + shift, spot.n
        if apart.any():
            # A bar crosses its own feather and does not run on to the next one. It bends, on each in its own way, and
            # its edges are ragged, because no two barbs change their color at quite the same place.
            bend = (0.10 + 0.55 * more[:, 6]) * a * (0.35 + 0.75 * np.abs(u)) - 2.6 * strand
            along = np.clip(t - bend / length, 0, 1) + (more[:, 0] - 0.5) * np.minimum(0.45, 20 / length)
            line = self.root[k] + along[:, None] * self.shaft[k] + shift
            where, roots = mix(where, line, apart), mix(roots, self.middle[k] + shift, apart)
            facing = mix(facing, self.facing[k], apart)
        base, streak, rim, center, spots, bar = markings.coat(self.body, where, facing, roots)
        wing, worn = np.isin(self.tract[k], ("arm", "covert")), np.tile(TONE["rim"], (len(k), 1))
        # The long coverts have crisp, even edges like the flight feathers. The smaller ones before them are worn.
        small = (wing * (1 - step(length, 80, 100))).astype(np.float32)
        if wing.any():
            base[wing], rim[wing], center[wing] = self._wing(spot, k, u, t, wing)
            streak[wing], spots[wing], bar[wing], worn[wing] = 0, 0, 0, TONE["edge"]

        # The middle of a feather is dark, darkest along the shaft, and its outermost millimeters are pale.
        border = np.interp(width, [3, 12, 24], [0.30, 1.1, 2.1]).astype(np.float32)
        # Fringes wear away, more on some feathers than on others, and not evenly along the edge.
        border = border * np.clip(0.55 + 0.75 * r[:, 10] + 0.8 * noise(spot.p, 6, 2, 64), 0.35, 1.5)
        # It is narrow and frayed: a wide one with an even rim around it would look like a scale.
        frayed = noise(spot.p, 3.2, 2, 66)
        lance = 1 - step(np.abs(u) + 0.12 * frayed - 0.24 * tone, 0.08, 0.50)
        lance *= step(t + 0.10 * tone + 0.10 * frayed, 0.46, 0.72)
        lance *= step(inset + 0.3 * border * tone, 1.1 * border, 2.6 * border)
        color = mix(base, TONE["center"], 0.74 * center * lance * (0.70 + 0.45 * r[:, 15]))
        # The bars leave a margin free, and they are not equally dark on any two feathers.
        bar = bar * (1.30 - 0.50 * more[:, 5]) * (1 - 0.70 * step(rho + 0.10 * tone, 0.76, 0.98))
        color = mix(color, TONE["mark"], np.minimum(bar, 0.88))
        spec = number("pattern", "streaks")
        line = np.exp(-((a / np.maximum(spec["width"] * width / 2 * (1.5 - 0.6 * t), 0.22)) ** 2.5))
        line *= step(t, 0.35, 0.60) * (1 - step(t, 0.90, 1.0))
        some = np.maximum((0.55 + 0.45 * step(r[:, 11], 0.05, 0.5)) * (r[:, 11] > 0.08) * streak, 0.75 * center)
        # On the dark nape they are darker still.
        dark = np.minimum(TONE["mark"], 0.52 * base)
        color = mix(color, dark, spec["strength"] * some * np.clip(line + 0.12 * tone * line, 0, 1))
        dot = np.exp(-((a / 1.6) ** 2) - (((1 - t) * length - 5.0) / 2.0) ** 2) * (r[:, 11] > 0.58)
        color = mix(color, TONE["mark"], 0.80 * spots * dot)
        # On the back some feathers have a dark line along the shaft.
        color = mix(color, TONE["band"], 0.62 * apart * center * (more[:, 1] > 0.55) * line * np.exp(-((a / 0.9) ** 2)))
        pale = 1 - step(inset + 0.35 * border * tone, 0.45 * border, 1.25 * border)
        fringe = rim * pale * (1 - 0.6 * step(loose, 0.55, 0.95))
        fringe = mix(fringe, self._fringe(k, u, t, inset, border, tone, rim), np.maximum(apart, small))
        # Here and there it has worn off.
        left = 0.25 + 0.75 * step(noise(spot.p, 4.5, 2, 65) + 0.8 * (more[:, 4] - 0.5), -0.20, 0.30)
        color = mix(color, worn, fringe * (1 - apart * (1 - left)))
        color = mix(color, TONE["shaft"], 0.42 * shaft * (1 - np.maximum(streak, center)) * (1 - 0.7 * loose))

        # Down and hair-like barbs lie dense and soft: strong strokes would look like knitting.
        color = color * (1 + (0.20 - 0.05 * loose - 0.07 * downy - 0.06 * hair) * strand)[:, None]
        color = mix(color, base * (0.72 + 0.04 * soft)[:, None], gap)
        # Down, in the shade of the feathers above, but only below the lowest place that shows. Pale feathers have pale
        # down.
        low = self.lowest[k]
        root = 1 - step(t + 0.04 * strand, low - 0.30, low - 0.02)
        fluff = (0.76 * base + 0.16 * TONE["down"]) * (1 + 0.12 * strand)[:, None]
        color = mix(color, fluff, 0.90 * root * (1 - 0.8 * soft))
        # A few show down to the root, which lies a little deeper.
        bared = (1 - step(low, 0.02, 0.16)) * (1 - step(t * length + 2.0 * tone, 4.0, 20.0)) * (1 - soft)
        color = mix(color, 0.86 * base, bared)

        # Feathers differ a little in value, warmth and wear.
        place = mix(spot.p, self.root[k], np.maximum(apart, small))
        color = color * (1 + 0.17 * single * (r[:, 12] - 0.5) + 0.10 * noise(place, 34, 2, 61))[:, None]
        warm = 0.060 * single * (r[:, 13] - 0.5) + 0.03 * noise(place, 120, 2, 62)
        color = color * np.column_stack([1 + warm, np.ones(len(k)), 1 - 1.3 * warm])
        old = step(r[:, 14], 0.72, 1.0) * step(rho, 0.35, 1.0) * single * (1 - soft)
        color = mix(color, color * 0.6 + 0.4 * worn, 0.55 * old)
        # Each feather is darker where it comes out from under the others, and lightest at its tip.
        free = 1.4 * self.shown[k]
        rise = step(t, 1 - free, 1.0) - 0.45
        color = color * (1 + (0.12 * downy + 0.08 * hair + 0.13 * small) * (0.6 + 0.8 * more[:, 2]) * rise)[:, None]
        color = color * (1 + (0.09 * downy + 0.08 * hair + 0.16 * small) * (more[:, 3] - 0.5))[:, None]
        # The outermost barbs lie apart, and what is below them shows through. So the edges melt into the next feather.
        ends = np.flatnonzero((inset < 2.4) & ~wing & ~self.threads[k])
        if len(ends):
            reach = np.minimum(1.0 + loose[ends], 0.12 * width[ends])
            thin = 1 - step(inset[ends] + 0.5 * reach * tone[ends], 0.0, reach)
            below = 0.94 * markings.coat(self.body, spot.p[ends], spot.n[ends])[0]
            color[ends] = mix(color[ends], below, (0.75 - 0.35 * step(t[ends], 0.75, 0.95)) * thin)
        self._threads(color, base, spot.p, k, t, r)
        relief = np.minimum(1, width / 9) * (0.055 * strand + 0.17 * shaft - 0.28 * gap)
        # In the coat the gaps are soft shade, softest in the down below, which lets the light through. Between the
        # coverts of the wing, which lie close, they are darker.
        least = np.where(wing, 0.50, 0.72 + 0.12 * downy * step(-spot.n[:, 2], -0.3, 0.5)).astype(np.float32)
        color = limited(shaded(color, spot.open, spot.n[:, 2], least))
        return {"color": color, "relief": relief, "edge": np.clip(inset / EDGE, 0, 1)}

    def free(self):
        """How many millimeters of the outermost barbs of each feather lie free, so that its edge is soft: more in loose
        feathers than in firm ones. The coverts of the wing have closed edges, and threads are single barbs already."""
        length = np.interp(self.loose, [0.3, 0.6, 1.0], [1.0, 1.8, 3.0]) * np.minimum(1, self.width / 12)
        length[np.isin(self.tract, ("arm", "covert"))] *= 0.4
        return np.where(self.threads | (self.tract == "lash"), 0, length)

    def _fringe(self, k, u, t, inset, border, tone, rim):
        """How much of the pale fringe is left behind the neck and on the wing. It lies around the tip, fades out along
        the sides, and is wider on one side. Some feathers of the wing have lost theirs."""
        more, wing = self.more[k], np.isin(self.tract[k], ("arm", "covert"))
        left = np.where(wing, np.clip(1.5 * more[:, 4] - 0.40, 0, 1), 0.25 + 0.85 * more[:, 4]).astype(np.float32)
        tip = step(t + 0.10 * u * (more[:, 5] - 0.5) + 0.03 * tone, np.where(wing, 0.70, 0.66), 0.99)
        wide = border * np.where(wing, 1.5 * tip, 0.40 + 0.75 * tip) * (0.6 + 0.8 * more[:, 6])
        wide = wide * (1 + 0.7 * np.sign(u) * step(np.abs(u), 0.0, 0.5) * (more[:, 5] - 0.5)) + 1e-3
        pale = 1 - step(inset + 0.35 * wide * tone, 0.0, 1.5 * wide)
        return rim * left * pale * np.where(wing, 1 - 0.9 * step(np.abs(u), 0.35, 0.90), tip)

    def _soft(self, k, u, t, inset, tone, gap, pixel):
        """What barbs() tells, for feathers whose barbs lie apart: how light each is, and how dark the gaps are. The
        barbs hang together in locks, and the vane opens between these from its edge."""
        soft = np.maximum(self.hair[k], self.downy[k]).astype(np.float32)
        own = np.flatnonzero(soft > 0)
        k, u, t, inset, pixel, soft = k[own], u[own], t[own], inset[own], pixel[own], soft[own]
        hair, width, length = (a[k].astype(np.float32) for a in (self.hair, self.width, self.length))
        lean = (np.where(hair > 0.5, LEAN["hair"], LEAN["down"]) * (0.75 + 0.5 * self.more[k, 6])).astype(np.float32)
        fine = np.maximum(np.where(hair > 0.5, 0.75, 1.05), 2.2 * pixel)
        lock = np.maximum(np.where(hair > 0.5, 2.0, 3.6), 4 * pixel)
        strand, between = strands(u, t, k, width, length, inset, lean, 0.22 * width, fine, pixel)
        wave, parted = strands(u, t, k + 0.5, width, length, inset, lean, 0.34 * width, lock, pixel, 0.32)
        tone, gap = tone.copy(), gap.copy()
        tone[own] = mix(tone[own], 0.85 * strand + 0.15 * wave, soft)
        gap[own] = mix(gap[own], np.maximum(0.32 * between, mix(0.42, 0.50, hair) * parted), soft)
        return tone, gap

    def _threads(self, color, base, p, k, t, r):
        """Threads have no vane: they are dark at the root and take the color around them toward the tip. On the head
        they also do so toward the feathers that begin behind them."""
        own = self.threads[k]
        q = HEAD.local(np.column_stack([p[own, 0], np.abs(p[own, 1]), p[own, 2]]))
        near = np.where(p[own, 2] > 556, step(plumage.behind(q), 2.0, 13.0), 0.0)
        share = np.clip(0.25 + 0.55 * t[own] + 0.65 * near, 0, 1)
        color[own] = mix(TONE["center"] * 0.75, base[own], share) * (0.85 + 0.3 * r[own, 12:13])
        color[self.tract[k] == "lash"] = TONE["lid"] * 0.6

    def _wing(self, spot, k, u, t, wing):
        """The coverts of the wing: warm brown, with a dark band before the tip. Inside the wing they are pale. Returns
        their color, and how strong their pale rims and dark middles are."""
        k, u, t = k[wing], u[wing], t[wing]
        p, r, more, length = spot.p[wing], self.chance[k], self.more[k], self.length[k]
        large = self.tract[k] == "covert"
        inside = step(-spot.n[wing, 1] * np.sign(p[:, 1]) + 0.2 * noise(p, 14, 2, 52), -0.6, 1.0)
        base = mix(TONE["covert"], TONE["back"], np.where(large, 0.10, 0.42) + 0.25 * noise(p, 40, 2, 51))
        # The small ones keep more of their brown, or a pale patch would end in a line on the front of the arm.
        base = mix(base, TONE["vane"], np.where(large, 0.80, 0.35) * inside)
        size = np.interp(length, [12, 45], [0.0, 1.0])
        # Counted from the tip, along the barbs.
        run = (1 - t) * length + 0.10 * np.abs(u) * self.width[k] + 2.0 * (r[:, 9] - 0.5)
        deep = np.interp(length, [12, 45, 80], [3.0, 10.0, 14.0])
        band = 1 - step(run, 0.80 * deep, 1.25 * deep)
        # On the smaller ones it is weaker, not alike on any two, and fades into a brown tip.
        small = 1 - step(length, 80, 100)
        own = (
            (0.35 + 0.65 * more[:, 7])
            * (1 - 0.75 * (1 - step(run, 0.0, 0.42 * deep)))
            * (1 - 0.45 * step(np.abs(u), 0.45, 1.0))
        )
        band = band * mix(np.ones(len(k)), own, small)
        base = mix(base, TONE["band"], (0.86 * large + 0.40 * ~large) * size * band * (1 - 0.6 * inside))
        return base, np.where(large, 0.85, 0.70) * (1 - 0.7 * inside), np.where(large, 0.15, 0.45) * (1 - inside)


class Flight:
    """The painter of the wing and tail feathers, for atlas.bake()."""

    def __init__(self, length, width, lean, kind, tip, rng):
        """lean is the share of the width in front of the shaft. kind is "primary", "secondary" or "tail" for each
        feather. tip says where the end of each lies: for those of the wing as spot.run does, for those of the tail how
        far behind the hips."""
        self.length, self.width, self.lean, self.kind, self.tip = length, width, lean, kind, tip
        self.chance = rng.random((len(length), 16)).astype(np.float32)

    def __call__(self, spot):
        """spot.run is how far in from the farthest tip of the folded wing a place lies, and spot.bare how far one on
        the tail lies from the next feather of the coat."""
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
        ragged = 0.30 * a + 5.0 * (r[:, 8] - 0.5) + 2.5 * (x > 0) * (r[:, 9] - 0.5) + 1.5 * tone
        run, apart, half = spot.run + ragged, spec["apart"], 0.5 * spec["share"] * spec["apart"]
        middle = spec["first"] + apart * np.round((run - spec["first"]) / apart)
        band = 1 - step(np.abs(run - middle), half - 1.5, half + 1.5)
        # Each feather has a dark tip of its own. A band that would begin close to it is left out.
        long, tip = self.kind[k] == "primary", (1 - t) * length + 0.10 * a + 1.2 * tone
        dark = np.where(long, *spec["tips"]).astype(np.float32)
        band *= middle - half - self.tip[k] - dark > 10
        # Of the secondaries so little shows that there is room for one, and it follows their tips.
        single = np.abs((1 - t) * length + 0.6 * ragged - spec["single"])
        band = np.where(long, band, 1 - step(single, half - 1.5, half + 1.5))
        band = np.maximum(band, 1 - step(tip, dark - 2, dark + 2))
        tail = np.flatnonzero(self.kind[k] == "tail")
        if len(tail):
            near = [q[tail] for q in (k, a, tone, r, tip)]
            band[tail], base[tail] = self._tail(spot.p[tail], spot.bare[tail], base[tail], *near)
        color = mix(base, TONE["band"], 0.92 * band * (1 - 0.40 * below) * (1 - 0.20 * rear * (tip > dark)))
        color = mix(color, mix(TONE["quill_shaft"], TONE["vane"], 0.35 * below), 0.80 * shaft)
        color = color * (1 + 0.15 * tone)[:, None]
        color = mix(color, color * 0.5, 0.8 * split)
        # The outermost millimeter is bleached and worn.
        worn = 1 - step(np.minimum((1 - rho) * 0.5 * width, tip) + 0.3 * tone, 0.2 * spec["worn"], 1.2 * spec["worn"])
        color = mix(color, TONE["edge"], worn * (0.45 + 0.30 * step(t, 0.7, 1.0)))
        color = color * (1 + 0.10 * (r[:, 12] - 0.5) + 0.05 * noise(spot.p, 60, 2, 72))[:, None]
        warm = 0.05 * (r[:, 13] - 0.5)
        color = color * np.column_stack([1 + warm, np.ones(len(k)), 1 - 1.3 * warm])
        relief = 0.045 * tone + 0.30 * shaft - 0.28 * split
        return {"color": limited(shaded(color, spot.open, spot.n[:, 2])), "relief": relief}

    def _tail(self, p, bare, base, k, a, tone, r, tip):
        """How dark the bands are at places on the tail feathers, and the color between them.

        The first ones stand out below the brown coat. They are browner than the rest, and each has its band at the same
        distance from its end. Farther back the bands run on from feather to feather, and the last feathers end dark.
        """
        spec, far = number("pattern", "tail"), -self.tip[k]
        first = (far < 420).astype(np.float32)
        shift = np.zeros((len(k), 3), np.float32)
        shift[:, 0] = 7 * (r[:, 8] - 0.5) + 1.2 * tone + 0.25 * a
        across = markings.tail_bands(p + shift)
        broad = spec["share"] * spec["apart"]
        start = tip + 0.15 * a - 0.45 * broad
        own = step(start, -1.5, 1.5) * (1 - step(start, broad - 1.5, broad + 1.5))
        end = step(far, 890, 940) * (1 - step(tip, spec["tip"] - 2, spec["tip"] + 2))
        band = np.maximum(mix(across, own, first), end)
        # Where they come out from under the coat they lie in soft shade.
        color = mix(base, TONE["covert"], 0.5 * (1 - step(far, 240, 450)))
        return band, color * (0.72 + 0.28 * step(bare, 1, 15))[:, None]


class Close:
    """Barbs as fine as they are seen from close by, drawn once for a few sorts of feathers.

    The color image is too coarse for them. So the renders lay a second image over it, which many feathers share: each
    takes the one that was drawn for its size and looseness. Red is how light a barb is, green its height, and blue
    where the vane is open.
    """

    #: Length and width in millimeters of the feathers that are drawn, how loose they are, how many of each, and how
    #: their barbs lie.
    SORTS = [(5, 1.5, 0.5, 6, "vane"), (9, 2.4, 0.5, 6, "vane"), (14, 4.0, 0.5, 6, "vane"), (22, 6.2, 0.3, 4, "vane"),
             (22, 6.2, 0.75, 4, "vane"), (33, 9.0, 0.5, 4, "vane"), (33, 9.0, 0.95, 5, "down"),
             (46, 12.5, 0.5, 5, "vane"), (46, 12.5, 0.95, 5, "down"), (56, 13.5, 0.6, 5, "vane"),
             (75, 18.0, 0.12, 4, "vane"), (120, 19.5, 0.12, 4, "vane"), (158, 21.0, 0.12, 4, "vane"),
             (13, 3.3, 0.65, 6, "hair"), (22, 7.0, 0.65, 5, "hair"), (36, 10.0, 0.75, 3, "hair")]  # fmt: skip

    def __init__(self, size=2048, seed=4):
        rng = np.random.default_rng(seed)
        self.sort = np.repeat(np.arange(len(self.SORTS)), [s[3] for s in self.SORTS])
        length, width, loose = np.array([s[:3] for s in self.SORTS], float)[self.sort].T
        self.corner, self.span, self.scale = lay_out(width, length, np.ones(len(length)), np.arange(len(length)), size)
        self.image = np.zeros((size, size, 3), np.float32)
        self.image[:] = (0.5, 0.35, 0.0)
        for i in range(len(length)):
            (x0, y0), (x1, y1) = np.rint(self.corner[i] * size), np.rint((self.corner[i] + self.span[i]) * size)
            x, y = np.meshgrid(np.arange(x0 - 1, x1 + 1), np.arange(y0 - 1, y1 + 1))
            u = np.clip((x + 0.5 - x0) / (x1 - x0) * 2 - 1, -1, 1).ravel()
            t = np.interp((y + 0.5 - y0).ravel() / (y1 - y0), [0, STRIP, 1], [0, HIDDEN, 1])
            full, kind = np.ones(len(u)), self.SORTS[self.sort[i]][4]
            tone, split, shaft = barbs(u, t, i * full, width[i] * full, length[i] * full, loose[i] * full,
                                       np.tile(rng.random(8), (len(u), 1)), BARB["close"])  # fmt: skip
            open_ = loose[i] * step(edge(u, t), 0.40, 1.0) * step(tone, 0.0, 0.25)
            gap = np.maximum(split, 0.9 * open_)
            if kind != "vane":
                inset = (1 - np.minimum(edge(u, t), 1)) * width[i] / 2
                tone, gap = strands(u, t, i * full, width[i] * full, length[i] * full, inset, LEAN[kind] * full,
                                    0.25 * width[i], CLOSE[kind], 1 / self.scale)  # fmt: skip
            rows, columns = (size - 1 - y.ravel()).astype(int), x.ravel().astype(int)
            good = (rows >= 0) & (rows < size) & (columns >= 0) & (columns < size)
            high = np.clip(0.35 + 0.30 * tone + 0.55 * shaft * min(1, width[i] / 9) - 0.35 * gap, 0, 1)
            self.image[rows[good], columns[good]] = np.column_stack([np.clip(0.5 + 0.6 * tone, 0, 1), high, gap])[good]

    def place(self, length, width, loose, kind, owner, across, along, chance):
        """UVs in the shared image for points on feathers. Half of them are turned over, so that fewer look alike. kind
        says for each feather how its barbs lie, and chance holds two random numbers for each."""
        sorts = np.array([s[:4] for s in self.SORTS], float)
        away = (np.log(length[:, None] / sorts[:, 0]) ** 2 + 0.5 * np.log(width[:, None] / sorts[:, 1]) ** 2
                + 0.5 * (loose[:, None] - sorts[:, 2]) ** 2)  # fmt: skip
        away[kind[:, None] != np.array([s[4] for s in self.SORTS])] = np.inf
        first = np.concatenate([[0], np.cumsum(sorts[:, 3])])[:-1]
        best = away.argmin(1)
        pick = (first[best] + chance[:, 0] * sorts[best, 3]).astype(int)
        turn = np.where(chance[:, 1] < 0.5, -1.0, 1.0)[owner]
        place = np.stack([0.5 + 0.5 * turn * across, height(along)], -1)
        return self.corner[pick][owner] + place * self.span[pick][owner]
