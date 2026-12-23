"""Paint the bare skin of the face, the hands and the feet: scales, plates and pads, folds, and the dust of the dunes.

Face: fine flat scales, and lips as smooth as the edge of a beak. Feet: one row of broad plates over the front of the
foot and the top of each toe, small scales at the sides, round grains on the pads. Hands: small round scales.
Sizes come from "scales" in adult.json and colors from "colors".
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

import claws
import head
import markings
import plumage
from adult import FOOT, HAND, HEAD, SHANK, TOES, number
from markings import TONE
from sculptkit import pattern, surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

PARTS = ["under", "head", "l_foot", "r_foot", "l_hand", "r_hand", "l_cuticle", "r_cuticle", "l_lid", "r_lid"]


def left(p):
    """Places mirrored onto the left side."""
    return np.column_stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]])


def lips(q):
    """How far above the line of the mouth places in the skull's frame lie, and how far along it they are part of a lip."""
    x = np.clip(q[:, 0], 46, 209)
    return q[:, 2] - head.side(x, 7), step(q[:, 0], 50, 78)


def around_eye(p):
    """How far outside the opening of the lids places on the left side lie. Negative on the eyeball."""
    look, across, up = head.lids()
    wide, tall = number("head", "lids") / 2
    q = p - HEAD(head.EYE)
    ring = np.hypot((q @ across) / wide, (q @ up) / tall)
    return np.where((q @ look) > 0, (ring - 1) * (wide + tall) / 2, 99.0)


def width(p, part):
    """The size of the scales at places on one part of the skin."""
    q = left(p)
    size = {name: np.array(values) for name, values in number("scales", "sizes").items()}
    if part == "head":
        inside = HEAD.local(q)
        out = np.interp(inside[:, 0], [60, 120, 200], [size["face"].mean(), size["face"][1], size["face"].mean()])
        out = np.minimum(out, size["face"][0] + 0.05 * np.clip(around_eye(q), 0, None))
        nose = np.linalg.norm(inside - (188, 11, 25), axis=1)
        out = np.minimum(out, size["face"][0] + 0.05 * np.clip(nose - 6, 0, None))
        return out * (1 + 0.22 * noise(p, 14, 2, 3))
    if part.endswith("hand"):
        return size["hand"].mean() * (1 + 0.20 * noise(p, 9, 2, 4))
    # On the foot they get smaller toward the sole.
    grown = np.interp(q[:, 2], [2, 26, 90], [size["pad"][1], size["side"].mean(), size["side"][1]])
    return grown * (1 + 0.24 * noise(p, 10, 2, 5))


def dorsal(v, points, away):
    """A path over the skin above points inside a limb, and a smoother copy of it to count the plates along."""
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    even = np.linspace(0, run[-1], int(run[-1] / 1.5) + 2)
    path, away = (np.column_stack([np.interp(even, run, a[:, i]) for i in range(3)]) for a in (points, away))
    away /= np.linalg.norm(away, axis=1, keepdims=True)
    top = v[cKDTree(v).query(path + 16 * away, k=5)[1]].mean(1)
    top = np.column_stack([gaussian_filter1d(top[:, i], 2.5, mode="nearest") for i in range(3)])
    return top, np.column_stack([gaussian_filter1d(top[:, i], 9, mode="nearest") for i in range(3)])


def rows(v):
    """The rows of broad plates on the left foot: path, smooth path, distance from plate to plate and half width.

    v holds the skin of that foot. One row runs down the front of the foot onto the third toe.
    """
    apart = number("scales", "plates")
    up = np.array([0.0, 0.0, 1.0])
    out = []
    for toe, half in ((3, 8.4), (4, 7.2), (2, 6.4)):
        joints = TOES[toe]
        end = claws.rim({2: "sickle", 3: "toe_3", 4: "toe_4"}[toe])[0].mean(0)
        points = np.vstack([joints[:-2], end])
        away = np.tile(up, (len(points), 1))
        if toe == 3:
            t = np.linspace(0.10, 0.90, 9)
            points = np.vstack([FOOT(t), points])
            away = np.vstack([np.tile(FOOT.front, (len(t), 1)), away])
        elif toe == 2:
            # The raised toe: its first bone climbs, and the second folds back over it.
            away[:] = (-0.25, -0.15, 1.0)
        out.append((*dorsal(v, points, away), apart, half))
    return out


class Bare:
    """The painter of the hide, for atlas.bake()."""

    def __init__(self, body, form, rng):
        self.body = body
        v, f = form["hide_v"], form["hide_f"]
        part = np.array([PARTS.index(name) for name in form["hide_part"]])
        self.part = part
        self.mosaic, self.rows = {}, {}
        for i, name in enumerate(PARTS[1:6], start=1):
            own = f[part[f[:, 0]] == i]
            used = np.unique(own)
            index = np.full(len(v), -1)
            index[used] = np.arange(len(used))
            p, size, _ = pattern.scatter(v[used], index[own], lambda q, name=name: width(q, name), rng)
            self.mosaic[i] = pattern.Mosaic(p, size, seed=int(rng.integers(1 << 30)))
            if name.endswith("foot"):
                self.rows[i] = rows(left(v[used]))

    def __call__(self, spot):
        part = np.rint(spot.part).astype(int)
        color, relief = np.tile(TONE["down"] * 0.42, (len(part), 1)), np.zeros(len(part), np.float32)
        color *= (1 + 0.25 * noise(spot.p, 6, 2, 101))[:, None]
        for i in np.unique(part):
            own = np.flatnonzero(part == i)
            here = type(spot)(**{name: values[own] for name, values in vars(spot).items()})
            name = PARTS[i]
            if name != "under":
                paint = {
                    "head": self.head,
                    "foot": self.foot,
                    "hand": self.hand,
                    "cuticle": self.cuticle,
                    "lid": self.lid,
                }
                color[own], relief[own] = paint[name.split("_")[-1]](here, i)
        return {"color": np.clip(color, 0.015, 0.95), "relief": relief}

    def scales(self, spot, i, flat, deep=0.055):
        """The domes of the small scales: their relief, how deep in a seam each place lies, and a number for each scale."""
        number_, border, _ = self.mosaic[i](spot.p)
        size = self.mosaic[i].width[number_].astype(np.float32)
        own = self.mosaic[i].random[number_]
        relief = deep * size * (pattern.dome(border, size, 0.45, flat) - 1) + 0.03 * size * (own - 0.5)
        return relief, 1 - step(border / size, 0.02, 0.17), own

    def finish(self, spot, color, relief, seam, own, fold, pink=0.5):
        """What all bare skin shares: spots of its own in every scale, dark seams, folds that are pinker and hold shade."""
        color = (
            color
            * (1 + 0.13 * (own - 0.5) + 0.12 * noise(spot.p, 9, 3, 111) + 0.10 * noise(spot.p, 32, 2, 112))[:, None]
        )
        warm = noise(spot.p, 22, 2, 113)
        color = color * np.column_stack([1 + 0.05 * warm, np.ones(len(warm)), 1 - 0.06 * warm])
        deep = np.clip(spot.hollow / 0.55, 0, 1)
        color = mix(color, TONE["pink"] * 0.75, pink * np.clip(0.75 * deep + 0.7 * fold, 0, 1))
        color = mix(color, TONE["seam"] * 0.8, 0.42 * seam)
        color = color * (1 - 0.30 * deep - 0.25 * fold)[:, None]
        color = color * (1 + 0.14 * np.clip(-spot.hollow / 0.5, 0, 1))[:, None]
        color = color * (0.42 + 0.58 * step(spot.open, 0.02, 0.55))[:, None]
        return color, (relief - 0.16 * fold + 0.012 * noise(spot.p, 0.35, 2, 114)).astype(np.float32)

    def head(self, spot, i):
        p, side = left(spot.p), np.sign(spot.p[:, 1]) * 50
        q = HEAD.local(p)
        x, z = q[:, 0], q[:, 2]
        own_side = spot.p + np.column_stack([side, 0 * side, 0 * side])  # So that noise differs from left to right.
        above, along = lips(q)
        eye = around_eye(p)
        # Lips: a smooth edge, 4 mm above and 3 below the mouth, that melts into the scales.
        lip = along * (1 - step(np.abs(above - 0.7) + 0.9 * noise(own_side, 5, 2, 121), 3.4, 5.6))
        relief, seam, own = self.scales(spot, i, 0.55 + 0.3 * step(x, 150, 200))
        relief, seam, own = relief * (1 - 0.92 * lip), seam * (1 - 0.95 * lip), 0.5 + (own - 0.5) * (1 - 0.9 * lip)

        color = mix(
            TONE["skin"],
            TONE["snout"],
            np.clip(0.95 * step(x, 95, 190) + 0.45 * step(z, 30, 44) + 0.35 * noise(own_side, 26, 2, 122), 0, 1),
        )
        # The dark stripe of the head runs on through the bare skin, from the eye toward the nostril.
        mask = (
            np.exp(-(((z - np.interp(x, [40, 90, 180], [36, 30, 24])) / 9) ** 2))
            * step(x, 30, 50)
            * (1 - step(x, 120, 180))
        )
        color = mix(color, TONE["lid"], 0.55 * mask * (0.9 + 0.5 * noise(own_side, 12, 2, 123)))
        color = mix(color, TONE["skin"] * 1.10, 0.45 * step(-z, -2, 12) * (1 - step(x, 150, 200)))
        color = mix(color, TONE["lid"], 0.85 * (1 - step(eye, 1.0, 7.0 + 2 * noise(own_side, 6, 2, 124))))
        color = mix(color, TONE["lip"], 0.85 * lip)
        color = color * (1 + 0.10 * lip * noise(own_side, 2.5, 3, 125, (3, 1, 1)))[:, None]
        # Fine folds around the eye and at the corner of the mouth, where the skin moves most.
        fold = (
            (1 - step(eye, 3, 13))
            * step(eye, 0.6, 2.0)
            * pattern.wrinkles(np.column_stack([eye, 0.15 * x, 0.15 * z]), 1.5, (1, 0, 0), 126)
        )
        corner = np.exp(-(((x - 60) / 13) ** 2) - ((above + 1) / 9) ** 2)
        fold = np.maximum(
            0.8 * fold, 0.9 * corner * pattern.wrinkles(own_side, 1.9, HEAD.axes[0] + 0.4 * HEAD.axes[2], 127)
        )
        color, relief = self.finish(spot, color, relief, seam, own, fold, 0.42)
        slit = along * np.exp(-((above / 0.55) ** 2))
        color = mix(color, TONE["lid"] * 0.6, 0.85 * slit * step(spot.hollow, -0.05, 0.25))
        inside = np.linalg.norm(q - (187, 9.5, 24.5), axis=1)
        color = mix(color, TONE["pink"] * 0.30, 0.9 * (1 - step(inside, 2.6, 5.2)) * step(spot.hollow, 0.05, 0.5))

        # Where the coat begins, single fine bristles stand in the skin. They get closer until they are feathers.
        edge = plumage.behind(q) + 3.0 * noise(spot.p, 4, 2, 128)
        many = np.interp(edge, [-20, -9, -2, 4], [0.0, 0.10, 0.62, 1.0])
        coat = markings.coat(self.body, spot.p, spot.n)[0]
        stroke = np.zeros(len(p), np.float32)
        for k, turn in enumerate((-0.10, 0.30)):  # Two layers that cross at a small angle.
            c, s = np.cos(turn), np.sin(turn)
            hair = np.column_stack([c * x + s * z, c * z - s * x, q[:, 1] + side + 40 * k])
            hair = noise(hair, 0.36, 1, 129 + k, (15, 1, 1.6)) + 0.12 * noise(spot.p, 1.2, 2, 131)
            stroke = np.maximum(stroke, step(hair, 0.66 - 0.95 * many, 0.95 - 0.95 * many) * (many > 0.004))
        color = mix(color, coat * (0.80 + 0.25 * noise(spot.p, 1.0, 1, 132))[:, None], 0.72 * stroke)
        return color, relief + 0.05 * stroke

    def foot(self, spot, i):
        p = left(spot.p)
        side = np.sign(spot.p[:, 1])
        z = p[:, 2]
        relief, seam, own = self.scales(spot, i, 0.15)
        sole = step(-spot.n[:, 2], 0.35, 0.75) * (1 - step(z, 14, 30))
        # Rows of plates. Where the skin faces away from a row, its plates end.
        plate = np.zeros(len(p), np.float32)
        for k, (path, axis, apart, half) in enumerate(self.rows[i]):
            near = np.flatnonzero(((p > path.min(0) - half - 8) & (p < path.max(0) + half + 8)).all(1))
            # On the front of the foot the row is broader than on the toe.
            reach = half * np.interp(z[near], [24, 50, 90], [1.0, 1.45, 1.6]).astype(np.float32)
            member, high, cut, count = pattern.plates(
                p[near], path, axis, apart, reach, 0.34, 1.0, 23 + k + 40 * (i % 2)
            )
            free = member * (1 - plate[near])
            chance = np.modf(np.abs(np.sin(count * 78.233 + 11 * k + i) * 43758.5453))[0]
            relief[near] += free * (0.20 * (high - 1) - relief[near])
            seam[near] += free * (cut - seam[near])
            own[near] += free * (chance - own[near])
            plate[near] = np.maximum(plate[near], member)

        color = mix(TONE["scale"], TONE["skin"], np.clip(0.35 + 0.6 * noise(p, 24, 2, 131), 0, 1))
        color = mix(color, TONE["scute"], plate)
        color = mix(color, TONE["pad"], np.maximum(0.9 * sole, 0.35 * (1 - step(z, 6, 22)) * (1 - plate)))
        color = mix(color, TONE["snout"], 0.40 * step(-(p - FOOT.a) @ FOOT.front, 4, 14) * step(z, 28, 60))
        # Creases across the joints and around the ankle.
        folds = np.zeros(len(p), np.float32)
        for places in TOES.values():
            for a, b, c in zip(places[:-2], places[1:-1], places[2:]):
                close = np.exp(-(((p - b) @ (c - a) / np.linalg.norm(c - a) / 4.5) ** 2)) * (
                    np.linalg.norm(p - b, axis=1) < 17
                )
                folds = np.maximum(folds, close)
        ankle = np.exp(-(((FOOT.share(p) - 0.05) / 0.16) ** 2)) * (z > 60)
        fold = folds * (1 - 0.75 * plate) * pattern.wrinkles(p + side[:, None] * (0, 0, 40), 1.7, (1, 0.1, 0.35), 132)
        fold = np.maximum(
            0.8 * fold,
            0.9 * ankle * (1 - 0.6 * plate) * pattern.wrinkles(p + side[:, None] * (0, 40, 0), 2.6, (0.15, 0, 1), 133),
        )
        color, relief = self.finish(spot, color, relief, seam, own, fold, 0.40)

        # The feathers of the shank end in a ragged cuff of bristles.
        share = SHANK.share(p) + 0.03 * noise(spot.p, 5, 2, 134)
        many = np.interp(share, [0.84, 0.93, 1.03], [1.0, 0.55, 0.0]) * (z > 80)
        hair = np.column_stack([p @ SHANK.front, side * 30 + p @ SHANK.out, p @ SHANK.axis])
        hair = noise(hair, 0.42, 1, 135, (1.6, 1.6, 15)) + 0.12 * noise(spot.p, 1.2, 2, 131)
        stroke = step(hair, 0.66 - 0.95 * many, 0.95 - 0.95 * many) * (many > 0.004)
        coat = markings.coat(self.body, spot.p, spot.n)[0]
        color = mix(color, coat * (0.80 + 0.25 * noise(spot.p, 1.0, 1, 132))[:, None], 0.70 * stroke)

        # Dust lies on what faces up, sticks in the seams low on the foot, and clings to the soles.
        low = 1 - step(z + 14 * noise(spot.p, 20, 2, 136), 8, 62)
        dust = low * np.clip(
            0.12
            + 0.35 * step(spot.n[:, 2], 0.1, 0.9)
            + 0.30 * seam * (1 - 0.8 * plate)
            + 0.9 * noise(spot.p, 7, 3, 137),
            0,
            1,
        )
        dust = np.maximum(dust, 0.75 * sole * np.clip(0.6 + noise(spot.p, 6, 3, 138), 0, 1))
        color = mix(color, TONE["dust"] * (1 + 0.12 * noise(spot.p, 2.0, 2, 139))[:, None], 0.60 * dust)
        return color, relief

    def hand(self, spot, i):
        p = left(spot.p)
        relief, seam, own = self.scales(spot, i, 0.10)
        along = (p - HAND.origin) @ HAND.along
        palm = step((p - HAND.origin) @ HAND.palm, 2, 9)
        color = mix(
            TONE["skin"],
            TONE["snout"],
            np.clip(0.30 + 0.35 * step(along, 60, 125) + 0.5 * noise(spot.p, 18, 2, 141), 0, 1),
        )
        color = mix(color, TONE["pad"] * 1.12, 0.6 * palm)
        fold = 0.8 * pattern.wrinkles(spot.p, 1.8, HAND.along, 142) * np.clip(0.55 + noise(spot.p, 12, 2, 143), 0, 1)
        color, relief = self.finish(spot, color, relief, seam, own, fold, 0.45)
        dust = np.clip(0.10 + 0.6 * noise(spot.p, 9, 3, 144), 0, 1)
        return mix(color, TONE["dust"], 0.25 * dust), relief

    def cuticle(self, spot, i):
        """The rolled edge of skin around the root of each claw."""
        color = mix(TONE["snout"], TONE["horn_root"], np.clip(0.4 + 0.8 * noise(spot.p, 3, 2, 151), 0, 1))
        fold = 0.6 * np.clip(noise(spot.p, 0.9, 2, 152) * 1.6, 0, 1)
        color, relief = self.finish(spot, color, np.zeros(len(fold)), 0 * fold, 0.5 + 0 * fold, fold, 0.35)
        dust = (1 - step(spot.p[:, 2], 10, 55)) * np.clip(0.35 + noise(spot.p, 4, 2, 153), 0, 1)
        return mix(color, TONE["dust"], 0.55 * dust), relief

    def lid(self, spot, i):
        """The edges of the lids: dark, smooth and moist."""
        fold = 0.5 * np.clip(noise(spot.p, 1.1, 2, 161) * 1.6, 0, 1)
        color = np.tile(TONE["lid"], (len(fold), 1)) * (1 + 0.3 * noise(spot.p, 2, 2, 162))[:, None]
        return color, -0.05 * fold


def cavities(v, f):
    """How hollow each vertex lies in the skin, in millimetres, at the scale of folds."""
    return surface.cavities(v, f, rounds=(6,))[1]
