"""Paint the hide: the relief of its scales, the grooves and wrinkles between them, their colors, dust and mud.

The scales are as small as on the fossil skin, 2 to 5 mm. From a few steps away one sees wrinkles, soft cushions between
them and colors, and only from close by the scales. Nothing here makes them larger to be seen.
"""

import numpy as np

import accents
import ways
from colors import TONE, C, held
from rows import BAND, BROW, FINGER, LIP, RIM, SHIELD, TAIL, TOE
from sculptkit import creases, scales
from sculptkit.layout import LARGE, ORDINARY
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

#: The names under which the depth of the wrinkles of each distance comes along with the pixels.
FOLDS = [f"fold_{k}" for k in range(len(ways.SPACINGS))]
#: How rough each kind of scale is on top, after adult.json, and the grooves between them.
TOPS = {
    ORDINARY: 0.58, LARGE: 0.56, LIP: 0.46, RIM: 0.48, BROW: 0.60, BAND: 0.48, TAIL: 0.48, TOE: 0.50, SHIELD: 0.50,
    FINGER: 0.52,
}  # fmt: skip
GROOVES = 0.80


def carried(q, skin, share, seen):
    """What the painter wants to know at each vertex besides the size of a pixel. seen is how much light reaches it."""
    folds = ways.strengths(share, skin.agreed)
    return {"size": skin.size, "open": seen} | dict(zip(FOLDS, folds.T)) | accents.places(q)


def muddy(p, n, color, relief, rough, shut):
    """Mud on feet and shins: wet at the ground, dried above it, and a few splashes up to the knee. shut tells from 0 to
    1 how deep in a groove each place lies."""
    low, top = C["mud_reaches"]
    rear = np.clip(-n[:, 0], -1, 1)
    reach = p[:, 2] + 34 * noise(p, 90, 3, 83) + 14 * noise(p, 26, 2, 84) + 18 * rear
    crust = (1 - step(reach, 0.25 * low, low)) * step(0.5 * noise(p, 14, 3, 85) + 0.3 * shut + 0.25, 0.1, 0.5)
    # Drops that the other foot threw up, and that ran down a little before they dried.
    many = (1 - step(reach, 0.5 * low, top)) ** 1.5 * step(rear, -0.7, 0.5)
    uneven = p * (1, 1, 0.65) + np.stack([3.5 * noise(p, 9, 3, 95 + k) for k in range(3)], 1).astype(np.float32)
    drops = [creases.dots(uneven, size, share * many, 93) for size, share in ((14, 0.16), (8, 0.3), (4.5, 0.5))]
    cover = np.maximum(0.8 * crust, step(np.max(drops, 0), 0.1, 0.9) * (0.35 + 0.3 * shut))
    tone = TONE["mud_dry"] * (1 + 0.2 * noise(p, 45, 3, 86) + 0.1 * noise(p, 6, 2, 87) - 0.25 * shut)[:, None]
    color, relief = mix(color, tone, cover), relief + 0.5 * cover * (1 + 0.5 * noise(p, 8, 2, 88))
    rough = mix(rough, 0.9, cover)
    wet = 1 - step(p[:, 2] + 18 * noise(p, 50, 3, 89) + 6 * noise(p, 11, 2, 90), 4, 22)
    color = mix(color, TONE["mud_wet"] * (1 + 0.2 * noise(p, 16, 2, 92))[:, None], 0.85 * wet)
    return color, relief, mix(rough, 0.3, 0.8 * wet)


class Hide:
    """The painter for atlas.bake(). Its spots bring along pixel, the width of a pixel in mm, and what carried() gives.

    mosaic holds the scales, form is what rows.relief() makes of them, color has a row for each of them, and lines are
    the creases.Lines along which the wrinkles run.
    """

    def __init__(self, mosaic, form, color, lines):
        self.mosaic, self.form, self.color, self.lines = mosaic, form, color, lines
        self.tops = np.array([TOPS[kind] for kind in sorted(TOPS)])

    def _wrinkles(self, p, spot):
        """How deep the wrinkles are in mm, how high the skin swells between them, and from 0 to 1 how much of a wrinkle
        each place is."""
        deep, swell, most = (np.zeros(len(p), np.float32) for _ in range(3))
        for k, (name, apart) in enumerate(zip(FOLDS, ways.SPACINGS)):
            own = getattr(spot, name)
            use = np.flatnonzero(own > 0.03)
            if not len(use):
                continue
            some, high = p[use], own[use]
            # They gather in some places, and in others the skin lies smooth.
            strong = np.clip(0.55 + 1.3 * noise(some, 6 * apart, 2, 101 + k), 0.05, 1.3)
            raw = self.lines.smear(some, creases.CLOSE * apart, 110 + k, 19)
            main = creases.groove(raw, 0.8, -0.35)
            fine = creases.groove(self.lines.smear(some, 0.45 * creases.CLOSE * apart, 120 + k, 16), 1.0, -0.4)
            fold = np.maximum(main, 0.35 * fine) * strong
            deep[use] += high * fold
            swell[use] += 0.35 * high * strong * np.clip(raw, -0.5, 1.6)
            most[use] = np.maximum(most[use], np.clip(high / 0.5, 0, 1) * np.clip(fold, 0, 1))
        return deep, swell, most

    def __call__(self, spot):
        p, n = np.asarray(spot.p, np.float32), spot.n
        q = scales.bent(p, self.mosaic.felt(p, spot.size))
        number, edge, _, inward = self.mosaic(q, n, self.mosaic.near(q, others=12))
        kind, own = self.mosaic.kind[number], self.form.across[number]
        # A groove cannot be narrower than a pixel. Where it is painted wider than it is, it is so much paler.
        groove = self.form.groove[number]
        gap = np.maximum(groove, 0.42 * spot.pixel)
        z, away = self.form(number, edge, inward, gap)
        x = np.clip(away / (0.4 * own), 0, 1)
        shut = np.exp(-((np.maximum(edge, 0) / np.maximum(gap, 0.5 * spot.pixel)) ** 1.8)) * np.sqrt(groove / gap)
        # Flat plates lie stiff on the skin. It folds between them and not across them.
        stiff = np.where(kind > LARGE, 1 - 0.85 * step(edge, 0, 0.14 * own), 1.0)
        deep, swell, fold = self._wrinkles(p, spot)
        # A soft net of shallow furrows holds the scales in groups as wide as a finger.
        net = np.clip(1 - 3.1 * np.abs(noise(p, 13, 2, 35)), 0, 1) ** 1.5 * np.clip(0.7 + noise(p, 70, 2, 36), 0, 1)
        lump = 0.5 * noise(p, 40, 3, 31) + 0.16 * noise(p, 11, 2, 32)
        grain = noise(p, 1.3, 2, 21)
        relief = z + stiff * (swell - deep - 0.20 * net) + lump + 0.03 * grain * x

        color = self.color[number]
        # Tops are rubbed paler, and what lies deep keeps its dirt: in the grooves, and in the folds and hollows.
        color = color * (0.97 + 0.06 * x + 0.045 * grain)[:, None]
        color *= 1 - step(0.92 - spot.open, 0, 0.6)[:, None] * (0.16, 0.20, 0.25)
        color *= (1 + stiff * (0.10 * np.clip(swell, 0, 0.6) - 0.13 * fold - 0.06 * net))[:, None]
        dark = shut * np.clip(0.85 + 0.9 * noise(p, 38, 2, 33), 0.4, 1)
        color *= (1 - (1 - C["groove"]) * dark)[:, None]
        rough = mix(self.tops[kind], GROOVES, np.clip(0.8 * shut + 0.6 * fold, 0, 1)) + 0.05 * noise(p, 55, 2, 34)
        accents.paint(p, spot, color, relief, rough)
        return self._weather(p, n, color, relief, rough, np.maximum(shut, stiff * fold))

    def _weather(self, p, n, color, relief, rough, shut):
        """Dust on what faces the sky, and mud on the feet."""
        cloud = 1.1 * noise(p, 170, 3, 81) + 0.7 * noise(p, 34, 2, 82)
        dust = C["dust_cover"] * step(n[:, 2], 0.25, 0.95) * np.clip(0.55 + cloud, 0, 1.1)
        dust = dust * (1 + 0.5 * shut) + 0.05 * shut * step(n[:, 2], 0.0, 0.8)
        color, rough = mix(color, TONE["dust"], np.clip(dust, 0, 0.3)), mix(rough, 0.95, np.clip(0.9 * dust, 0, 0.35))
        low = p[:, 2] < 1.3 * C["mud_reaches"][1]
        if low.any():
            color[low], relief[low], rough[low] = muddy(p[low], n[low], color[low], relief[low], rough[low], shut[low])
        return {"color": held(color, 0.92), "relief": relief, "rough": np.clip(rough, 0.05, 1)}
