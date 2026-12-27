"""Paint the hide: the relief of its scales, the grooves and folds between them, their colors, dust and mud."""

import numpy as np

import accents
import regions
from adult import SPEC
from bosses import DOME
from colors import TONE, C
from ossicles import GRAIN
from sculptkit import scales
from sculptkit.layout import ORDINARY
from sculptkit.pattern import mix, noise, wrinkles
from sculptkit.surface import step

#: Fine folds that run on between the scales: see adult.json.
CREASED = {name: c for name, c in SPEC["skin"]["creases"].items() if isinstance(c, dict)}
#: Which of them each region has, and how strongly.
_REGIONS = {
    "under side of the neck": ("rings", 1.0), "side of the neck": ("rings", 0.45), "top of the neck": ("rings", 0.8),
    "chest and foot of the neck in front": ("rings", 0.5), "shoulder": ("loose", 0.35), "upper flank": ("loose", 0.22),
    "lower flank": ("loose", 0.4), "belly": ("rings", 0.45), "behind the arm and armpit": ("loose", 1.0),
    "hip and rump": ("loose", 0.3), "groin and web before the thigh": ("loose", 1.0), "thigh": ("loose", 0.3),
    "knee": ("level", 1.0), "shin and calf": ("level", 0.35), "ankle and top of the hind foot": ("level", 0.8),
    "upper arm": ("loose", 0.4), "elbow": ("level", 1.0), "forearm": ("level", 0.45), "wrist and back of the hand": ("level", 0.8),
    "tail root, side": ("tail", 0.9), "middle of the tail": ("tail", 0.45), "end of the tail": ("tail", 0.5),
    "under side of the tail and vent": ("tail", 1.0), "throat under the lower jaw": ("throat", 1.0),
    "cheek and side of the lower jaw": ("cheek", 0.9), "snout behind the beak": ("cheek", 0.45),
    "back beside the plates": ("loose", 0.2),
}  # fmt: skip


def creased(share):
    """How strong each kind of fine folds is at each vertex."""
    out = {name: np.zeros(len(share), np.float32) for name in CREASED}
    for region, (name, strength) in _REGIONS.items():
        out[name] += strength * share[:, regions.NAMES.index(region)]
    return out


def muddy(p, n, color, relief, rough, shut=0.0, clings=1.0):
    """Mud on the feet: wet at the ground, dried above it, thickest behind. shut tells from 0 to 1 how deep in a groove
    each place lies, and clings how well mud holds on. Returns the three images with the mud on them.
    """
    low, top = C["mud_reaches"]
    top = max(top, 1)  # With 0 and 0 only the wet mud is left.
    rear = 0.5 + 0.5 * np.clip(-n[:, 0], -1, 1)
    reach = p[:, 2] / top + 0.34 * noise(p, 120, 3, 83) + 0.16 * noise(p, 30, 2, 84) - 0.22 * (rear - 0.5)
    middle = max(0.6, 0.3 + 0.7 * low / top)  # However close the two heights are, it lies between them.
    cover = np.interp(reach, (low / top, middle, 1.0), (0.66, 0.36, 0.0)) + 0.16 * shut + 0.36 * noise(p, 15, 3, 85)
    crust = clings * step(cover, 0.46, 0.80) * (1 - step(reach, 0.75, 1.05))
    film = 0.30 * (1 - step(reach, 0.15, 1.15))
    tone = 1.0 + 0.24 * noise(p, 50, 3, 86) + 0.12 * noise(p, 7, 2, 87) - 0.25 * shut
    color = mix(color, TONE["mud_dry"] * tone[:, None], np.maximum(0.74 * crust, film))
    relief = relief + crust * (0.35 + 0.35 * noise(p, 9, 2, 88))
    rough = rough + 0.24 * np.maximum(crust, film)
    wet = 1 - step(p[:, 2] + 26 * noise(p, 55, 3, 89) + 8 * noise(p, 12, 2, 90), 14, 46)
    color = mix(color, TONE["mud_wet"] * (1 + 0.2 * noise(p, 18, 2, 92))[:, None], 0.82 * wet)
    return color, relief, mix(rough, 0.34, 0.85 * wet)


class Hide:
    """The painter for atlas.bake().

    Its spots bring along size, pixel, what accents.places() gives, and the strengths of the fine folds.
    """

    def __init__(self, mosaic, skin, color):
        self.mosaic, self.color, self.form = mosaic, color, scales.Relief(mosaic, skin)
        c, kind, chance = SPEC["skin"], mosaic.kind, mosaic.chance
        form, dome, grain = self.form, kind == DOME, kind == GRAIN
        form.high[dome] = np.interp(chance[dome, 3], (0, 1), c["domes"]["stands"])
        if grain.any():
            form.high[grain] = mosaic.grains.high
        form.groove[dome | grain] = 0.5

    def _relief(self, p, number, edge, gap, inward):
        """The height of the scales in mm over the bottom of the grooves, and how far inside its scale each place lies,
        from 0 at the groove to 1 on top."""
        wide, kind = self.form.across[number], self.mosaic.kind[number]
        z, away = self.form(number, edge, inward, gap)
        big = np.flatnonzero(kind != ORDINARY)
        if len(big):
            own, deep = kind[big], self.form.deep[number[big]]
            rim = np.clip(away[big] / np.maximum(deep, 1), 0, 1)
            boss = np.where(own == DOME, 1 - (1 - rim) ** 2.2, 1 - (1 - np.clip(rim / 0.45, 0, 1)) ** 2.4)
            z[big] = boss * self.form.high[number[big]]
            # The grains are flat and a little pitted, the domes smooth.
            pits = step(noise(p[big], 3.4, 2, 28), 0.10, 0.45) * step(rim, 0.25, 0.6)
            z[big] -= np.where(own == GRAIN, 0.30, 0.07) * pits
        return z, np.clip(away / (0.4 * wide), 0, 1)

    def _creases(self, p, spot):
        """The fine folds that run on between scales: how deep they are in mm, and from 0 to 1 how much of a fold."""
        deep, most = np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
        for k, (name, c) in enumerate(CREASED.items()):
            strength = getattr(spot, name)
            use = np.flatnonzero(strength > 0.04)
            if not len(use):
                continue
            here, some = np.minimum(strength[use], 1), p[use]
            broken = np.clip(0.55 + 1.3 * noise(some, 3.5 * c["apart"], 2, 91 + k), 0, 1)
            lines = wrinkles(some, c["apart"], c["across"], seed=70 + 9 * k, length=3.6, bend=0.9, sharp=1.6)
            fine = wrinkles(some, 0.42 * c["apart"], c["across"], seed=71 + 9 * k, length=3.0, bend=1.1, sharp=1.4)
            fold = broken * step(lines, 0.10, 0.95)
            fold = np.maximum(fold, 0.42 * step(fine, 0.2, 0.95) * np.clip(0.2 + broken, 0, 1))
            deep[use] = np.maximum(deep[use], here * c["deep"] * fold)
            most[use] = np.maximum(most[use], here * fold)
        # Round the foot of a plate or spike the skin bunches up.
        use = np.flatnonzero(spot.ruff > 0.03)
        if len(use):
            some, back = p[use], spot.back[use]
            bent = back + 2.6 * noise(some, 34, 2, 97) + 1.0 * noise(some, 11, 2, 98)
            lines = 1 - np.abs(noise(np.column_stack([bent, 0 * bent, 0.012 * some[:, 0]]), 6.4, 2, 99)) * 3.0
            fold = np.clip(lines, 0, 1) ** 1.5 * np.clip(0.75 + noise(some, 45, 2, 100), 0, 1) * spot.ruff[use]
            deep[use] = np.maximum(deep[use], 1.5 * fold)
            most[use] = np.maximum(most[use], fold)
        return deep, most

    def __call__(self, spot):
        p, n = np.asarray(spot.p, np.float32), spot.n
        number, edge, _, inward = self.mosaic(scales.bent(p, self.mosaic.felt(p, spot.size)), n)
        deep, fold = self._creases(p, spot)
        kind, own = self.mosaic.kind[number], self.form.across[number]
        # Skin does not fold over bone.
        stiff = np.where(kind == GRAIN, 0.2, 1)
        deep, fold = stiff * deep, stiff * fold
        # The scales are hardly larger than the pixels. Their grooves cannot be narrower than one.
        groove = self.form.groove[number]
        gap = np.maximum(groove, 0.42 * spot.pixel)
        z, x = self._relief(p, number, edge, gap, inward)
        # The skin under the scales is not even: soft lumps, and wrinkles finer than a scale that run on across them.
        lump = 0.9 * noise(p, 46, 3, 31) + 0.35 * noise(p, 15, 2, 32)
        lines = wrinkles(p, 8.5, (0.4, 0.1, 1.0), seed=95, length=2.6, bend=1.6, sharp=1.4)
        lines *= np.clip(0.35 + 1.5 * noise(p, 60, 2, 96), 0, 1)
        grain = noise(p, 1.6, 2, 21) + 0.8 * scales.tuned(p, own, 22, 0.3)
        relief = z - deep + lump - 0.22 * lines + 0.05 * grain * x

        color = self.color[number]
        # Tops are rubbed paler, and the fine relief catches dirt in its hollows.
        color = color * (0.965 + 0.075 * x + 0.05 * grain + 0.07 * lump)[:, None]
        big = kind != ORDINARY
        color[big] *= (1 + 0.05 * step(x[big], 0.5, 1) + 0.05 * noise(p[big], 7, 2, 29))[:, None]
        color *= (1 - 0.07 * lines - 0.20 * fold)[:, None]
        # Where a groove is painted wider than it is, it is so much paler. From afar the skin keeps its tone, and the
        # seams never join into a dark net.
        shut = np.exp(-((np.maximum(edge, 0) / np.maximum(1.0 * gap, 0.5 * spot.pixel)) ** 1.8))
        dark = shut * np.sqrt(groove / gap) * (1 - 0.45 * self.form.flat[number])
        dark *= np.clip(0.80 + 0.9 * noise(p, 38, 2, 33), 0.35, 1)
        color *= (1 - 0.38 * dark)[:, None]
        rough = 0.62 + 0.17 * shut + 0.10 * fold - 0.04 * step(x, 0.6, 1)
        rough[big] -= 0.08
        rough += 0.13 * spot.ruff
        accents.paint(p, spot, color, relief, rough)
        return self._weather(p, n, spot, color, relief, rough, np.maximum(shut, fold))

    def _weather(self, p, n, spot, color, relief, rough, shut):
        """Dust on what faces the sky, and mud on the feet."""
        cloud = noise(p, 210, 3, 81) + 0.5 * noise(p, 38, 2, 82)
        dust = (
            C["dust_cover"] * step(n[:, 2], 0.15, 0.9) * step(p[:, 2], 900, 1250) * np.clip(0.75 + 1.1 * cloud, 0, 1.3)
        )
        dust = dust + 0.14 * spot.ruff * np.clip(0.6 + cloud, 0, 1) + 0.10 * shut * step(n[:, 2], 0.3, 0.9)
        color = mix(color, TONE["dust"], np.clip(dust, 0, 0.35))
        color, relief, rough = muddy(p, n, color, relief, rough + 0.5 * dust, shut)
        return {"color": np.clip(color, 0.01, 0.95), "relief": relief, "rough": np.clip(rough, 0.05, 1)}
