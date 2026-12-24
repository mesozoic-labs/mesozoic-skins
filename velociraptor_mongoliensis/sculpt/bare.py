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
    """How far above the line of the mouth places in the skull's frame lie, and how much they are part of a lip."""
    x = np.clip(q[:, 0], 46, 209)
    return q[:, 2] - head.side(x, 7), step(q[:, 0], 50, 78)


def around_eye(p):
    """How far outside the opening of the lids places on the left side lie. Negative over the eyeball."""
    look, *_ = head.lids()
    out = np.full(len(p), 99.0)
    near = np.flatnonzero(((p - HEAD(head.EYE)) @ look > 0) & (np.linalg.norm(p - HEAD(head.EYE), axis=1) < 45))
    out[near] = head.outside(p[near])
    return out


def nostril(q):
    """Where places in the skull's frame lie in the nostril: 1 on its rim, less inside, and how deep below the skin."""
    x, z = number("head", "nostril")
    turn = np.deg2rad(24)
    a, b = q[:, 0] - x, q[:, 2] - z
    along, across = a * np.cos(turn) + b * np.sin(turn), b * np.cos(turn) - a * np.sin(turn)
    long, high = head.NOSTRIL / 2
    return np.hypot(along / long, across / high), head.side(np.clip(q[:, 0], 0, 211), 4) - q[:, 1]


def width(p, part):
    """The size of the scales at places on one part of the skin."""
    q = left(p)
    size = {name: np.array(values) for name, values in number("scales", "sizes").items()}
    if part == "head":
        inside = HEAD.local(q)
        out = np.interp(inside[:, 0], [60, 120, 200], [size["face"].mean(), size["face"][1], size["face"].mean()])
        out = np.minimum(out, size["face"][0] + 0.05 * np.clip(around_eye(q), 0, None))
        out = np.minimum(out, size["face"][0] + 0.12 * np.clip(nostril(inside)[0] - 1.2, 0, None))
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


class Hairs:
    """Single fine bristles painted on the skin, dark and pointed, where the coat thins out."""

    STEPS = 16

    def __init__(self, v, normal, root, way, length, thick):
        """v and normal are the skin that they lie on. The rest has a row for each bristle."""
        share = np.linspace(0, 1, self.STEPS)
        # Each bends a little to one side.
        bend = np.cross(way, normal[cKDTree(v).query(root)[1]]) * np.sin(7919.0 * np.arange(len(root)))[:, None]
        points = root[:, None] + (length[:, None] * share)[..., None] * way[:, None]
        points = (points + (0.16 * length[:, None] * share**2)[..., None] * bend[:, None]).reshape(-1, 3)
        for _ in range(2):
            near = cKDTree(v).query(points)[1]
            points = points - ((points - v[near]) * normal[near]).sum(1, keepdims=True) * normal[near]
        self.points, self.root = points, cKDTree(root)
        along = np.gradient(points.reshape(-1, self.STEPS, 3), axis=1).reshape(-1, 3)
        self.gap = np.linalg.norm(along, axis=1)
        self.way = along / np.maximum(self.gap, 1e-9)[:, None]
        self.half = (thick[:, None] / 2 * (1 - 0.92 * share**1.4)).ravel()
        self.tree = cKDTree(points)

    def __call__(self, p, soft=0.05):
        """How much of a bristle covers each place, and how far each place is from the nearest root."""
        far, near = self.tree.query(p, k=5, distance_upper_bound=0.7, workers=2)
        near = np.minimum(near, len(self.points) - 1)
        gap = p[:, None] - self.points[near]
        run = (gap * self.way[near]).sum(2)
        off = np.sqrt(np.maximum((gap**2).sum(2) - run**2, 0))
        cover = (1 - step(off, self.half[near] - soft, self.half[near] + soft)) * np.minimum(1, self.half[near] / soft)
        cover *= np.isfinite(far) & (np.abs(run) < 0.75 * self.gap[near] + 0.02)
        return cover.max(1).astype(np.float32), self.root.query(p, distance_upper_bound=1.5, workers=2)[0]


class Bare:
    """The painter of the hide, for atlas.bake()."""

    def __init__(self, body, form, rng):
        self.body = body
        v, f = form["hide_v"], form["hide_f"]
        part = np.array([PARTS.index(name) for name in form["hide_part"]])
        self.mosaic, self.rows, self.hairs = {}, {}, {}
        for i, name in enumerate(PARTS[1:6], start=1):
            # The bare ring around the eyes goes on with the scales of the head.
            own = f[np.isin(part[f[:, 0]], [i, *(range(8, 10) if name == "head" else ())])]
            used = np.unique(own)
            index = np.full(len(v), -1)
            index[used] = np.arange(len(used))
            p, size, _ = pattern.scatter(v[used], index[own], lambda q, name=name: width(q, name), rng)
            self.mosaic[i] = pattern.Mosaic(p, size, seed=int(rng.integers(1 << 30)))
            if name.endswith("foot"):
                self.rows[i] = rows(left(v[used]))
            if not name.endswith("hand"):
                self.hairs[i] = self.bristles(v[used], index[own], name, rng)
        # Small pits along both lips, over the holes that the nerves of the jaws leave the bone by.
        x = np.arange(62.0, 200.0, 6.2)
        pits = np.concatenate([np.column_stack([x, head.side(x, 7) + rise]) for rise in (6.2, -5.4)])
        self.pits = {side: cKDTree(pits + rng.normal(0, 1.1, pits.shape)) for side in (-1, 1)}

    def bristles(self, v, f, name, rng):
        """The bristles that stand at the edge of the coat on the head, or around the ankle."""

        def edge(q):
            if name == "head":
                return plumage.behind(HEAD.local(left(q))) + 5 * noise(q, 9, 2, 5)
            return np.interp(SHANK.share(left(q)) + 0.05 * noise(q, 9, 2, 5), [0.84, 1.03, 1.20], [6, -9, -22])

        middle = v[f].mean(1)
        there = f[(edge(middle) > -20) & (edge(middle) < (3 if name == "head" else 9))]
        root, _, _ = pattern.scatter(
            v, there, lambda q: np.interp(edge(q), [-20, -9, -2, 5], [5.5, 3.4, 1.9, 1.5]), rng
        )
        normal, far = surface.normals(v, f), edge(root)
        out = normal[cKDTree(v).query(root)[1]]
        way = plumage.growth(root)[1] + rng.normal(0, 0.16, (len(root), 3))
        way -= (way * out).sum(1, keepdims=True) * out
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        # Around the ankle they are the last, longer ones of the shank and hang over the scales in a ragged fringe.
        most = 4.2 if name == "head" else 8.5
        length = np.interp(far, [-20, 0], [1.5, most]) * rng.uniform(0.65, 1.3, len(root))
        return Hairs(v, normal, root, way, length, np.interp(length, [1, 5, 9], [0.13, 0.24, 0.32]))

    def __call__(self, spot):
        part = np.rint(spot.part).astype(int)
        # What lies under the feathers has the tone of their down, so that it reads as soft shade between them.
        color, relief = 0.40 * TONE["down"] * np.ones((len(part), 1), np.float32), np.zeros(len(part), np.float32)
        low = part == PARTS.index("under")
        if low.any():
            coat = markings.coat(self.body, spot.p[low], spot.n[low])[0]
            color[low] = 0.50 * mix(coat, TONE["down"], np.full(low.sum(), 0.35))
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
                    "lid": self.head,
                }
                color[own], relief[own] = paint[name.split("_")[-1]](here, i)
        return {"color": np.clip(color, 0.015, 0.95), "relief": relief}

    def scales(self, spot, i, flat, deep=0.055):
        """The domes of the small scales: relief, how deep in a seam each place lies, and a number for each scale."""
        number_, border, _ = self.mosaic[i](spot.p)
        size = self.mosaic[i].width[number_].astype(np.float32)
        own = self.mosaic[i].random[number_]
        relief = deep * size * (pattern.dome(border, size, 0.45, flat) - 1) + 0.03 * size * (own - 0.5)
        return relief, 1 - step(border / size, 0.02, 0.17), own

    def finish(self, spot, color, relief, seam, own, fold, pink=0.5):
        """What all bare skin shares: spots in every scale, dark seams, folds that are pinker and hold shade."""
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
        """The bare snout, the lips and the rings around the eyes with their lids."""
        i = PARTS.index("head")
        p, side = left(spot.p), np.sign(spot.p[:, 1]) * 50
        q = HEAD.local(p)
        x, z = q[:, 0], q[:, 2]
        own_side = spot.p + np.column_stack([side, 0 * side, 0 * side])  # So that noise differs from left to right.
        above, along = lips(q)
        eye = around_eye(p)
        # Lips: a smooth edge, 4 mm above and 3 below the mouth, that melts into the scales.
        lip = along * (1 - step(np.abs(above - 0.7) + 0.9 * noise(own_side, 5, 2, 121), 3.4, 5.6))
        # Toward the feathers the skin darkens and roughens, so that their edge does not read as a line.
        toward = step(plumage.behind(q) + 7 * noise(own_side, 11, 2, 120), -34, -2)
        # The scales are rounder than on the hands and feet, and their tones differ more. Flat ones look like leather.
        relief, seam, own = self.scales(
            spot, i, 0.35 + 0.25 * step(x, 165, 205) - 0.30 * toward, 0.095 * (1 + 0.35 * toward)
        )
        relief, own = relief * (1 - 0.92 * lip), 0.5 + 1.9 * (own - 0.5) * (1 - 0.9 * lip)
        seam = np.clip(1.35 * seam, 0, 1) * (1 - 0.95 * lip)

        color = mix(
            TONE["skin"],
            TONE["snout"],
            np.clip(0.95 * step(x, 95, 190) + 0.45 * step(z, 30, 44) + 0.35 * noise(own_side, 26, 2, 122), 0, 1),
        )
        # Paler patches and dark freckles: from a few steps away the scales are too small to be seen.
        patch, fleck = noise(own_side, 15, 3, 128), noise(own_side, 3.4, 3, 129)
        color = mix(color, TONE["skin"] * 1.16, 0.45 * step(patch, 0.05, 0.42))
        color = mix(color, TONE["snout"] * 0.66, 0.40 * step(fleck, 0.12, 0.42) * step(-patch, -0.20, 0.10))
        # The dark stripe of the head runs on through the bare skin, from the eye toward the nostril.
        stripe = 1 - step(markings.stripe("eye_stripe", q)[0] + 0.5 * noise(own_side, 12, 2, 123), 0.3, 2.0)
        color = mix(color, TONE["stripe"], 0.50 * stripe * (1 - step(x, 98, 136)))
        color = mix(color, TONE["skin"] * 1.10, 0.45 * step(-z, -2, 12) * (1 - step(x, 150, 200)))
        color = mix(color, TONE["snout"] * 0.86, 0.48 * toward)
        color = mix(color, TONE["lid"], 0.85 * (1 - step(eye, 1.0, 7.0 + 2 * noise(own_side, 6, 2, 124))))
        # The edge of the lids is smooth and darker still, and moist where it touches the eye.
        edge = 1 - step(eye, 0.5, 1.7)
        relief, seam = relief * (1 - 0.9 * edge), seam * (1 - edge)
        color = mix(color, TONE["lid"] * 0.62, 0.75 * edge)
        color = mix(color, TONE["pink"] * 0.55, 0.35 * (1 - step(eye, -0.7, 0.1)))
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
        # The nostril is dark inside, and the skin of its rim smooth and a little pinker.
        inside, deep = nostril(q)
        rim = np.exp(-(((inside - 1.25) / 0.30) ** 2))
        color, relief = mix(color, TONE["pink"] * 0.62, 0.30 * rim), relief * (1 - 0.6 * rim)
        color = mix(color, TONE["pink"] * 0.13, (1 - step(inside, 0.80, 1.18)) * step(deep, 0.2, 1.7))

        pit = np.empty(len(p))
        for turn, tree in self.pits.items():
            here = np.sign(side) == turn
            pit[here] = tree.query(np.column_stack([x[here], z[here]]), distance_upper_bound=2.0, workers=2)[0]
        hole = np.exp(-((np.minimum(pit, 9) / 0.45) ** 2)) * step(np.abs(spot.n[:, 1]), 0.4, 0.7)
        color, relief = color * (1 - 0.45 * hole)[:, None], relief - 0.10 * hole
        # Under the small feathers of the face the skin takes their color. So the gaps between them are no dark specks,
        # and no dark patch shows where the website's smaller model leaves some feathers out.
        hidden = step(plumage.behind(q), 1.0, 6.0) * step(plumage.beside(p), 0.0, 2.5)
        color = mix(color, 0.74 * markings.coat(self.body, spot.p, spot.n)[0], hidden)
        return self.bristled(spot, i, color, relief)

    def bristled(self, spot, i, color, relief):
        """Skin at the edge of the coat with its bristles. Each stands on a low bump."""
        cover, far = self.hairs[i](spot.p)
        coat = markings.coat(self.body, spot.p, spot.n)[0]
        bump = np.exp(-((np.minimum(far, 9) / 0.42) ** 2)).astype(np.float32)
        color = color * (1 + 0.22 * bump * (1 - 1.7 * step(-far, -0.16, 0)))[:, None]
        dark = mix(TONE["center"] * 0.62, coat * 0.55, np.full(len(coat), 0.30))
        return mix(color, dark, 0.86 * cover), (relief + 0.075 * bump + 0.03 * cover).astype(np.float32)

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
        color, relief = self.bristled(spot, i, color, relief)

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
        color = mix(color, TONE["dust"] * (1 + 0.12 * noise(spot.p, 2.0, 2, 139))[:, None], 0.42 * dust)
        # The seams between the plates stay in shade under the dust.
        color = color * (1 - 0.34 * seam * plate)[:, None]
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


def cavities(v, f):
    """How hollow each vertex lies in the skin, in millimeters, at the scale of folds."""
    return surface.cavities(v, f, rounds=(6,))[1]
