"""The paint of the plates: smooth horn that grew over living bone.

A print on a plate of a relative, which its authors take for horn, is smooth with fine parallel grooves (Christiansen
and Tschopp 2010). Both faces of the bones are covered with grooves of blood vessels (Gilmore 1914). On his photographs
they stand close together in the upper half to two thirds, run up and back and spread near the top. The grooves here are
chosen after both: they are fine, they fan out from the foot to the edge without ever crossing, and they are only
pressed in, not drawn. All colors are chosen. Each plate has its own clouds and its own tone.
"""

from functools import cache

import numpy as np
from numba import njit, prange
from scipy.ndimage import distance_transform_edt, map_coordinates

import plates
from colors import TONE, C
from sculptkit import atlas, surface
from sculptkit.pattern import color as from_text
from sculptkit.pattern import mix, noise, shade
from sculptkit.surface import step

#: Pixels of the map that holds how far each place of a plate lies from its edge, in mm.
CELL = 1.5
#: The fine grooves lie so many mm apart at the foot of a plate. Where they have spread to twice as much, new ones have
#: grown in between them. They are at most so many mm deep and about so many mm wide.
APART, DEEP, WIDE = 2.1, 0.42, 1.1
#: Plates lower than this, in mm, are painted with a finer and quieter pattern.
SMALL = 200.0
#: The colors of the horn, by their place on a plate.
HORN = {place: from_text(value) for place, value in C["plates"].items()}


@njit(cache=True)
def _chance(k, level, seed):
    h = (k * 374761393 + level * 668265263 + seed * 951274213) & 0x7FFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245 + 12345) & 0x7FFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


@njit(cache=True, parallel=True, fastmath=True)
def _grooves(turn, far, foot, seed, out):
    """How deep the fine grooves are at each place, from 0 to 1.

    turn is the angle round the point from which they all fan out, far the distance from it in mm, and foot this
    distance at the foot of the plate.
    """
    first = APART / foot
    for i in prange(len(turn)):
        octave = max(np.log2(far[i] / foot), 0.0)
        low, most = int(octave), 0.0
        for level in (low, low + 1):
            wide = first / 2**level
            middle = int(np.floor(turn[i] / wide))
            for k in range(middle - 1, middle + 3):
                if level > low and k % 2 == 0:
                    continue  # This one was there before.
                born, key = level, k
                while born and key % 2 == 0:
                    born, key = born - 1, key // 2
                grown = min(max(octave - born + 1, 0.0), 1.0)
                at = k * wide + 0.24 * (_chance(key, born, seed) - 0.5) * first / 2**born
                gap = abs(turn[i] - at) * far[i] / (0.5 * WIDE * (0.8 + 0.4 * _chance(key, born, seed + 1)))
                if gap < 3:
                    most = max(most, np.exp(-gap * gap) * grown * grown * (0.7 + 0.3 * _chance(key, born, seed + 2)))
        out[i] = most


class Blade:
    """What the painter knows of one plate: how far each place lies from its edge, and where its lines come from."""

    def __init__(self, one):
        self.one, (v, f) = one, one.mesh()
        self.back, self.edge, self.top = one.place.back, one.c["edge"], one.cone.at[-1]
        q = self.back(v)
        flat, low = q[:, [0, 2]], np.array((q[:, 0].min() - 12, self.edge - 60))
        self.size = int(np.ceil((max(np.ptp(q[:, 0]) + 24, self.top - low[1] + 12)) / CELL))
        self.low, face = low, np.full((self.size, self.size), -1, np.int32)
        atlas.rasterize((flat - low)[f] / (CELL * self.size), self.size, face, np.zeros((*face.shape, 2), np.float32))
        inside = face[::-1] >= 0
        inside[: int((self.edge - low[1]) / CELL)] = True  # Where it goes on in the skin there is no edge.
        self.away = distance_transform_edt(inside) * CELL
        # All lines come from a point under the middle of the foot and lean with the plate.
        front, rear = (one.cone.there("center", self.edge)[0] + s * one.cone.there("long", self.edge) for s in (1, -1))
        own = (q[:, 2] > self.edge) & (q[:, 2] < self.top)
        middle, high = np.array(((front + rear) / 2, self.edge)), self.top - self.edge
        lean = (q[own][:, [0, 2]].mean(0) - middle) * (0.8, 1)
        self.lean = np.arctan2(*lean)
        deep = 0.55 * (front - rear) + 0.30 * high
        self.root, self.deep = middle - deep * np.array((np.sin(self.lean), np.cos(self.lean))), deep
        self.high = high
        rng = np.random.default_rng(700 + one.number)
        self.tone = C["plate_tones"] * (0.618034 * one.number % 1 * 2 - 1)  # The golden ratio keeps neighbors apart.
        self.shift, self.warm, self.seed = *rng.uniform(-0.05, 0.05, 2), int(rng.integers(1, 9999))
        #: Where its clear grooves lie: the angle and the share of the height. How wide its dark border is, in mm.
        self.fan, self.border = (rng.uniform(-0.28, 0.22), rng.uniform(0.55, 0.85)), rng.uniform(38, 62)
        self.small = high < SMALL

    def places(self, p):
        """Distance to the edge in mm, share of the height, and the angle, distance and share along the lines."""
        x, y, z = q = self.back(p).T
        at = np.stack([(z - self.low[1]) / CELL - 0.5, (x - self.low[0]) / CELL - 0.5])
        left = map_coordinates(self.away, at, order=1, mode="nearest")
        a, b = x - self.root[0], z - self.root[1]
        turn, far = np.arctan2(a, b) - self.lean, np.hypot(a, b)
        begin = self.deep * np.cos(self.lean) / np.maximum(np.cos(turn + self.lean), 0.3)
        return q, left, (z - self.edge) / self.high, turn, far, (far - begin) / (1.05 * self.high)


@cache
def blades():
    return {number: Blade(one) for number, one in plates.plates().items()}


class Plates:
    """The painter for atlas.bake(). Its spots bring along number, that of the plate, and pixel, how many mm one covers."""

    def __call__(self, spot):
        p, number = np.asarray(spot.p, np.float32), np.rint(spot.number).astype(int)
        out = {"color": np.zeros((len(p), 3), np.float32)}
        out |= {name: np.zeros(len(p), np.float32) for name in ("relief", "rough", "thin")}
        for k, blade in blades().items():
            use = np.flatnonzero(number == k)
            if len(use):
                for name, values in self._paint(blade, p[use], spot.n[use], spot.pixel[use]).items():
                    out[name][use] = values
        return out

    def _paint(self, blade, p, n, pixel):
        (x, _, z), left, high, turn, far, risen = blade.places(p)
        seed, size = blade.seed, 0.45 if blade.small else 1.0
        outer = step((n @ blade.one.place.turn(np.array((0, 1.0, 0)))) * blade.one.side, -0.2, 0.2)
        side = 1000.0 * (outer > 0.5)  # The two faces do not mirror each other.
        own = p + np.array((37.0 * seed, 0, 0)) + np.column_stack([side, side, 0 * side])  # Each has its own clouds.
        # All lines bend together, so they never cross. Across is the way over them in mm, half way up the plate.
        bent = turn + noise(own, 260 * size, 2, 200) * 22 * size / np.maximum(far, 1)
        across = bent * (blade.deep + 0.5 * blade.high)
        lines = np.column_stack([across, 0 * across + side + 3 * seed, 0 * across])

        def along(wide, long, octaves, k):
            """Noise drawn out along the lines."""
            return noise(lines + np.column_stack([0 * far, 0 * far, far * wide / long]), wide, octaves, k)

        groove = np.zeros(len(p))
        for face, same in ((0, outer > 0.5), (5, outer <= 0.5)):
            some = np.zeros(same.sum())
            _grooves(bent[same] + 2.0, far[same], blade.deep, seed + face, some)
            groove[same] = some
        # They are clear in one part of the plate, and break off here and there. The rest is nearly plain.
        middle, rise = blade.fan
        away = np.hypot((bent - middle) / 0.34, (risen - rise) / 0.36) + 0.55 * noise(own, 130 * size, 3, 203)
        clear = 0.10 + 0.90 * (1 - step(away, 0.50, 1.35))
        groove *= clear * np.clip(0.75 + 1.3 * along(9, 110, 2, 206), 0, 1) * step(left, 1, 14 * size)
        groove *= np.clip(1.95 - pixel / 0.6, 0.12, 1)  # A pixel that is wider than a groove would only make noise.
        swell = along(15 * size, 330, 2, 204) + 0.6 * along(24 * size, 420, 2, 205)
        broad, cloud, patch = (
            noise(own, 230 * size, 3, 208),
            noise(own, 85 * size, 3, 209),
            noise(own, 30 * size, 3, 210),
        )
        small = noise(own, 8, 2, 221)

        # Weather and rubbing wear the tip and the upper rear edge pale, unevenly and far inward. Below it is hardly worn.
        behind = step(-turn, -0.05, 0.35)
        worn = step(high + 0.20 * broad + 0.10 * cloud, 0.66, 0.98) + 0.8 * behind * step(
            high + 0.25 * cloud, 0.34, 0.72
        )
        worn = np.clip(worn, 0.06, 1) * np.clip(0.80 + 1.1 * noise(own, 70 * size, 2, 214), 0.15, 1)
        reach = np.minimum(np.clip(38 + 45 * broad + 30 * cloud, 14, 80) * size, 0.2 * blade.high)
        worn = worn * np.exp(-left / reach) * (0.9 + 0.5 * patch + 0.2 * small)

        # The clouds of color follow the lines only loosely.
        loose = across + size * (30 * noise(own, 120 * size, 2, 226) + 12 * noise(own, 38 * size, 2, 227))
        loose = np.column_stack([loose, lines[:, 1], 0 * across])

        def drawn(wide, long, octaves, k):
            return noise(loose + np.column_stack([0 * far, 0 * far, far * wide / long]), wide, octaves, k)

        color, rim = self._horn(blade, drawn, left, high, size, broad, cloud, patch), HORN["tip"]
        if blade.small:  # Those of the neck are duller, closer to the skin round them.
            color = mix(color, HORN["foot"], 0.34 + 0.25 * cloud)
        color = mix(color, rim * (1 + 0.08 * patch + 0.05 * small)[:, None], np.clip(0.95 * worn, 0, 0.85))
        # Small chips along the worn edge show fresh horn.
        nick = step(noise(own, 11, 2, 216), 0.30, 0.42) * (1 - step(left, 2, 9)) * step(worn, 0.15, 0.5)
        color = mix(color, 1.12 * rim, 0.5 * nick)
        # Faint lines of growth follow the edge.
        line = left + 9 * size * noise(own, 100 * size, 2, 211) + 2 * noise(own, 22, 2, 212)
        ring = np.column_stack([line, 0 * line + 7.7 * seed + side, 0 * line])
        growth = noise(ring, 6.0 * size**0.5, 2, 213) + 0.6 * noise(ring, 17 * size, 1, 215)
        growth *= (1 - step(left, 20, 85)) * np.clip(0.55 + 1.2 * noise(own, 120 * size, 2, 224), 0, 1)
        color *= (1 + 0.05 * growth + 0.03 * swell + 0.025 * small - 0.05 * groove)[:, None]
        # Short dull scuffs.
        scuff = noise(np.column_stack([x + 0.5 * z, (z - 0.5 * x) / 7, 0 * x + side]), 3.2, 2, 217)
        scuff = (
            step(scuff, 0.30, 0.5) * step(noise(own, 80, 2, 218), 0.0, 0.3) * (0.25 + 0.75 * (1 - step(left, 20, 90)))
        )
        color = mix(color, color * 1.12 + 0.02, 0.35 * scuff)
        color *= 1 + blade.tone + np.array((0.02, 0.0, -0.035)) * blade.warm * 20
        color = color * (0.80 + 0.20 * outer)[:, None]  # The inner face is darker and cleaner.
        # Dust lies on the foot, thick in the angle to the skin, and thins out upward.
        lies = np.clip(0.6 + 0.9 * noise(own, 140, 3, 219) + 0.5 * patch, 0, 1.3)
        dust = (0.03 + 0.06 * outer) * lies + 0.42 * np.exp(-np.maximum(high * blade.high, 0) / (55 * size)) * lies
        color = mix(color, TONE["dust"] * (0.92 + 0.10 * patch)[:, None], np.clip(dust, 0, 0.5))

        relief = (
            0.50 * swell
            - DEEP * groove
            + 0.45 * broad
            + (0.55 if blade.small else 0.18) * growth
            - 0.5 * nick
            - 0.05 * scuff
            + 0.14 * patch
        )
        # Satin, not polish.
        rough = (
            0.63 + 0.10 * patch + 0.05 * small + 0.06 * cloud - 0.07 * np.clip(worn, 0, 1) + 0.6 * dust + 0.05 * scuff
        )
        thin = (1 - step(left, 6, 60)) * np.clip(0.35 + worn, 0, 1) * (not blade.small)
        return {"color": np.clip(color, 0.02, 0.92), "relief": relief, "rough": np.clip(rough, 0.3, 0.95), "thin": thin}

    @staticmethod
    def _horn(blade, drawn, left, high, size, broad, cloud, patch):
        """Warm horn in large round clouds, dark at the foot, and along the upper edges a dark border that fades inward."""
        light, dark = drawn(230 * size, 310, 2, 222), drawn(190 * size, 250, 2, 229)
        t = high + 1.6 * blade.shift + 0.16 * broad + 0.20 * light + 0.04 * patch
        stops = [(0.02, HORN["foot"]), (0.24, HORN["low"]), (0.48, HORN["middle"]), (0.95, HORN["upper"])]
        color = shade(t, stops)
        color = mix(color, HORN["low"], 0.70 * step(dark + 0.10 * patch, -0.05, 0.42))
        color = mix(color, HORN["amber"], 0.24 * step(light + 0.08 * patch, 0.08, 0.55))  # Only a faint glow.
        # The border is uneven in width and strength, and narrower on smaller plates.
        less = np.clip(blade.high / 600, 0.35, 1)
        wide = np.clip(blade.border * (1 + 0.9 * broad + 0.40 * cloud), 30, 70)
        border = 1 - step(left / less + 12 * patch, 0.6 * wide, wide + 75)
        border *= step(high + 0.20 * broad, 0.14, 0.50) * np.clip(0.85 + 0.9 * dark, 0.35, 1)
        color = mix(color, HORN["umber"], 0.84 * border)
        return color * (1 + 0.08 * cloud + 0.06 * patch)[:, None]


def charts(v, f, number):
    """Label and density for atlas.unwrap(): the two faces of each plate. The cut runs round in the edge."""
    label, fine = np.zeros(len(f), int), np.ones(len(f))
    n, own = surface.normals(v, f)[f].mean(1), number[f[:, 0]]
    for k, one in plates.plates().items():
        mine = own == k
        label[mine] = 2 * k + (n[mine] @ one.place.turn(np.array((0, 1.0, 0))) > 0)
    return label, fine
