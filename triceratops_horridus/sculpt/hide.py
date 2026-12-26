"""Paint the hide: the relief of its scales, the grooves and folds between them, their colors, dust and mud."""

import numpy as np
from scipy.special import ndtri

import accents
from colors import TONE
from rows import ROW, SNOUT, TOE
from sculptkit import scales
from sculptkit.layout import LARGE, ORDINARY
from sculptkit.pattern import mix, noise, wrinkles
from sculptkit.surface import step
from spec import SPEC

#: Fine folds that run on between the scales: name, the direction the skin is squeezed in, and how far apart they lie.
CREASED = {
    "rings": ((1.0, 0.0, 0.12), 100.0),
    "level": ((0.15, 0.0, 1.0), 62.0),
    "long": ((0.1, 0.0, 1.0), 118.0),
    "tail": ((0.80, 0.0, 0.60), 84.0),
    "jaw": ((0.42, 0.25, 0.90), 44.0),
    "frill": ((0.80, 0.30, 0.52), 92.0),
    "sole": ((0.60, 0.80, 0.0), 105.0),
}
#: Which of them each region has, and how deep they are there compared with its grooves.
_REGIONS = {
    "neck side": ("rings", 1.0), "neck top and shoulder": ("rings", 0.55), "web before thigh and groin": ("rings", 1.0),
    "back and upper flank": ("rings", 0.16), "lower flank": ("long", 0.7), "belly": ("rings", 0.25), "outer thigh": ("rings", 0.3),
    "knee": ("level", 0.9), "ankle": ("level", 0.9), "shin": ("level", 0.25), "forearm": ("level", 0.35), "upper arm": ("level", 0.5),
    "armpit and inside of the elbow": ("level", 1.0), "top of the foot and toes": ("level", 0.4), "back of the hand": ("level", 0.4),
    "rump and tail root": ("tail", 0.7), "middle of the tail": ("tail", 0.35), "under side of the tail": ("tail", 0.4),
    "throat and lower jaw": ("jaw", 0.9), "web behind the arm": ("rings", 1.0), "hollow of the nose": ("jaw", 0.5),
    "frill, upper surface": ("frill", 0.8), "upper rim of the eye socket": ("frill", 0.8), "snout behind the beak": ("frill", 0.6),
    "sole": ("sole", 1.0),
}  # fmt: skip


def creased(share, names):
    """How strong each kind of fine folds is at each vertex."""
    out = {name: np.zeros(len(share), np.float32) for name in CREASED}
    for region, (name, strength) in _REGIONS.items():
        out[name] += strength * share[:, names.index(region)]
    return out


class Hide:
    """The painter for atlas.bake().

    Its spots bring along size, open, raised, pixel, tone, what accents.places() gives, and the strengths of the fine
    folds.
    """

    def __init__(self, mosaic, skin, color, cones):
        self.mosaic, self.cones, self.color = mosaic, cones, color
        at, chance, kind = mosaic.vertex, mosaic.chance, mosaic.kind
        domes, pick = skin.domes[at], chance[:, 1]
        # 0 is a dome, 1 a plate. Between the two kinds lies a gap, but every scale is a little different.
        dome, plate = pick / np.maximum(domes, 1e-6), (pick - domes) / np.maximum(1 - domes, 1e-6)
        self.flat = np.where(pick < domes, 0.28 * dome, 0.6 + 0.4 * plate)
        self.high = skin.dome[at] * (1 - self.flat) + skin.plate[at] * self.flat
        self.high *= np.interp(chance[:, 2], (0, 1), (0.7, 1.3))
        self.groove = 0.42 * skin.groove[at]
        self.across = np.maximum(mosaic.across, 0.4 * mosaic.size)
        # The points that felt out the depth of a scale miss its very middle by a little.
        self.deep = np.maximum(1.05 * mosaic.deep, 0.22 * self.across)
        # A large scale among small ones has a groove, a border and a surface of its own.
        lone = kind >= ROW
        self.groove[lone] = np.maximum(self.groove[lone], 0.005 * mosaic.width[lone])
        self.own = np.where(kind > ORDINARY, np.maximum(mosaic.size, 0.45 * mosaic.width), mosaic.size)
        self.high[lone] = np.interp(chance[lone, 2], (0, 1), (0.020, 0.030)) * mosaic.width[lone]
        # No scale lies quite level. The later digits of the random numbers are as random as the first.
        slope = ndtri(np.clip(61.8 * chance[:, [0, 3, 5]] % 1, 0.02, 0.98))
        self.tilt = 0.055 * slope * (kind == ORDINARY)[:, None]
        self.high[kind == TOE] += 1.0
        self.which = np.full(len(kind), -1)
        self.which[cones.rows] = np.arange(len(cones.rows))
        #: How deep in the horn on the edge of the frill each scale lies, in mm. skin.carried() fills this in.
        self.cap = np.full(len(kind), -accents.FAR)

    def _relief(self, p, spot, number, edge, gap, inward, fold):
        """The height of the skin in mm over the bottom of the grooves, without what is already in the mesh."""
        own, wide, flat, kind = self.own[number], self.across[number], self.flat[number], self.mosaic.kind[number]
        x = np.clip((edge - gap) / (0.40 * wide), 0, 1)
        # Most scales are cobbles, round right up to a narrow groove, so the curve begins almost at the border. Others are
        # plates with round shoulders. Casts of the skin of the specimen Lane show both.
        floor = 0.15 * gap
        away = np.maximum(edge - floor, 0)
        cobble = (1 - (1 - np.clip(away / np.maximum(self.deep[number] - floor, 0.1), 0, 1)) ** 2) ** 0.9
        plate = 1 - (1 - np.clip(away / (0.24 * wide), 0, 1)) ** 2.2
        z = (cobble + flat * (0.75 * plate - 0.75 * cobble)) * self.high[number]
        z -= (self.tilt[number] * inward).sum(1) * step(away, 0, 0.12 * wide)
        rim = np.clip(away / np.where(kind == LARGE, 0.30 * wide, 0.36 * wide), 0, 1)
        z = np.where(
            kind > ORDINARY, (1 - (1 - rim) ** 3) * np.where(kind == LARGE, 0.039 * wide, self.high[number]), z
        )
        cone = np.flatnonzero(kind == LARGE)
        if len(cone):
            which = self.which[number[cone]]
            uneven = (0.6 + 0.8 * noise(p[cone], 24, 2, 25)) * np.clip(0.4 + 1.6 * noise(p[cone], 13, 2, 61), 0, 1)
            z[cone] += self.cones(p[cone], which) + 0.30 * uneven * self.cones.ridges(p[cone], which)
        # Those of the rows are low uneven bosses.
        lone = np.flatnonzero(kind >= ROW)
        if len(lone):
            boss = 1 - (1 - x[lone]) ** 2 + 0.55 * scales.tuned(p[lone], own[lone], 27, 0.55)
            z[lone] += 0.021 * self.mosaic.width[number[lone]] * boss
            z[lone] -= 1.3 * fold[lone]  # Between small scales the folds are only wider grooves. Here they run on.
        z -= spot.raised
        # Tubercles and creases too small to be scales of their own: larger ones on larger scales.
        worms = 1 - 3.0 * np.abs(scales.tuned(p, own, 24, 0.13))
        grain = 0.7 * noise(p, 3.2, 2, 21) + 1.0 * scales.tuned(p, own, 22, 0.15) + 0.8 * scales.tuned(p, own, 23, 0.34)
        grain += 0.55 * np.clip(worms, -0.5, 1)
        # Small pits, clearest on the large scales, as on the one in the middle of HMNS PV.1506.
        pits = np.where(kind > ORDINARY, 0.4, np.interp(own, (11, 28), (0, 0.3)))
        grain -= pits * step(noise(p, 4.6, 2, 28), 0.22, 0.5)
        # The tops are leathery: soft lumps, and faint wrinkles that run on over the borders of the scales.
        lump = scales.tuned(p, own, 31, 0.44) * step(away, 0, 0.2 * wide)
        lines = wrinkles(p, 15.0, (0.35, 0.0, 1.0), seed=95, length=2.4, bend=1.6, sharp=1.3)
        lines *= np.clip(0.35 + 1.5 * noise(p, 60, 2, 96), 0, 1)
        z += 0.12 * own**0.6 * lump - np.clip(0.022 * own, 0.1, 1.3) * lines
        fine = np.where(kind == ORDINARY, 0.035, 0.040) * own**0.6 * grain
        return z + fine * step(away, 0, 2.2 * gap), x, grain, lines

    def _fine_folds(self, p, spot):
        """Folds that run on between scales, from 0 to 1."""
        out = np.zeros(len(p), np.float32)
        for k, (name, (across, spacing)) in enumerate(CREASED.items()):
            strength = getattr(spot, name)
            use = np.flatnonzero(strength > 0.03)
            if len(use):
                lines = wrinkles(p[use], spacing, across, seed=70 + 9 * k, length=3.2, bend=0.8, sharp=1.0)
                out[use] = np.maximum(out[use], np.minimum(strength[use], 1) * step(lines, 0.25, 0.75))
        return out

    def __call__(self, spot):
        p, n = np.asarray(spot.p, np.float32), spot.n
        number, edge, _, inward = self.mosaic(scales.bent(p, self.mosaic.felt(p, spot.size)), n)
        fold = self._fine_folds(p, spot)
        # The smallest scales are hardly larger than the pixels. Their grooves cannot be narrower than one.
        gap = np.maximum(self.groove[number], 0.42 * spot.pixel) * (1 + fold)
        relief, x, grain, lines = self._relief(p, spot, number, edge, gap, inward, fold)

        kind, own = self.mosaic.kind[number], self.own[number]
        color = self.color[number]
        # Each scale gets one color, but over the large ones of the rows the pattern runs on.
        lone = kind >= ROW
        color[lone] = mix(color[lone], spot.tone[lone], 0.85)
        # Tops are worn paler, the fine relief catches dirt in its hollows.
        color = color * (0.95 + 0.11 * step(x, 0.25, 1.0) + 0.12 * grain + 0.06 * noise(p, 14, 2, 29))[:, None]
        color *= (0.965 - 0.20 * lines)[:, None]
        # Grooves darken the skin round a large scale. Without them it would look bleached beside small ones.
        color[lone] *= (0.95 + 0.16 * noise(p[lone], 30, 3, 26) - 0.14 * fold[lone])[:, None]
        color[kind == TOE] *= 1.07
        # The one on the snout is on its way to horn.
        snout = kind == SNOUT
        color[snout] = mix(color[snout], TONE["beak"] * 1.15, 0.45)
        deep = np.exp(-((np.maximum(edge, 0) / np.maximum(1.0 * gap, 0.55 * spot.pixel)) ** 1.8))
        # Domes have dark grooves between them. The seams between flat plates are narrow and hardly darker than the skin.
        dark = np.clip(1.15 * deep, 0, 1) * (0.86 + 0.14 * fold) * (1 - 0.60 * self.flat[number])
        color = mix(color, 0.72 * color + 0.12 * TONE["groove"], dark)
        # Little of the sky reaches the bottom of a groove, and no renderer finds that out from a relief image.
        bottom = 1 - np.clip(edge / np.minimum(0.07 * own, 4), 0, 1)
        color *= (1 - 0.14 * bottom)[:, None]
        rough = 0.60 + 0.20 * deep - 0.05 * step(x, 0.6, 1)
        cone = np.flatnonzero(kind == LARGE)
        if len(cone):
            which = self.which[number[cone]]
            tip = step(self.cones(p[cone], which) / self.cones.high[which], 0.30, 0.85)
            color[cone] *= (1 + self.cones.paler[which] * tip)[:, None]
            rough[cone] -= 0.12 * tip
        rough[snout] -= 0.10
        # The soles are worn pale, and thick skin cracks there.
        relief -= 2.8 * spot.sole * fold
        color *= (1 + 0.16 * spot.sole * (1 - 2.2 * fold))[:, None]
        accents.paint(p, spot, self.cap[number], color, relief, rough)
        return self._weather(p, n, spot, color, relief, rough, deep)

    def _weather(self, p, n, spot, color, relief, rough, deep):
        """Dust on what faces the sky, and dried mud on the legs, thick at the ground and splashed higher up."""
        cloud = noise(p, 210, 3, 81) + 0.5 * noise(p, 38, 2, 82)
        high = step(p[:, 2], 1250, 1900)
        dust = 0.24 * step(n[:, 2], 0.25, 0.95) * high * np.clip(0.75 + 1.1 * cloud, 0, 1.3) * (1 - 0.5 * deep)
        color = mix(color, TONE["dust"], np.clip(dust, 0, 0.5))
        rough = rough + 0.15 * dust
        low, top = SPEC["colors"]["mud_reaches"]
        # It flakes off the tops first. In the grooves it lies in the shade, or the pattern of the scales would vanish.
        reach = p[:, 2] / top + 0.32 * noise(p, 170, 3, 83) + 0.16 * noise(p, 36, 2, 84)
        cover = np.interp(reach, (low / top, 0.5, 1.0), (0.62, 0.34, 0.0)) + 0.16 * deep + 0.34 * noise(p, 17, 3, 85)
        crust = step(cover, 0.52, 0.92) * (1 - step(reach, 0.75, 1.0))
        film = 0.22 * (1 - step(reach, 0.1, 0.9))
        tone = 1.18 + 0.26 * noise(p, 60, 3, 86) + 0.14 * noise(p, 9, 2, 87)
        tone = TONE["mud"] * (tone * (1 - 0.40 * deep))[:, None]
        color = mix(color, tone, np.maximum(0.70 * crust, film))
        relief = relief + crust * np.clip(0.055 * spot.size, 0.25, 0.8)
        rough = rough + 0.22 * np.maximum(crust, film)
        return {"color": np.clip(color, 0.01, 0.95), "relief": relief, "rough": np.clip(rough, 0.05, 1)}
