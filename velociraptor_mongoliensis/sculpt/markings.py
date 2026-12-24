"""Where the animal is dark and where it is pale: its pattern as a function of the place on the body in the rest pose.

The painters of the coat, of the wings and of the bare skin all ask here. So the pattern runs on from one to the other,
and it follows the body when the shape changes. Every color is a choice: see "colors" and "pattern" in adult.json.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

import plumage
from adult import HEAD, SPEC, SPINE, number
from sculptkit.pattern import color, mix, noise, shade
from sculptkit.surface import step

TONE = {name: color(entry["value"]) for name, entry in SPEC["colors"].items() if name != "note"}


class Body:
    """Tells how far along the spine a place lies, and how high between the belly's outline and the back's."""

    def __init__(self, surface):
        """surface holds points on the plumage, or on the skin under it."""
        self.tree = cKDTree(SPINE.path)
        u, up = self.spine(surface)
        middle = np.abs(surface[:, 1]) < 14
        self.u = np.arange(SPINE.tail_tip, SPINE.head + 6, 6.0)
        near = [middle & (np.abs(u - a) < 9) for a in self.u]
        ends = np.array([(up[k].min(), up[k].max()) if k.any() else (np.nan, np.nan) for k in near])
        for column in ends.T:
            good = np.isfinite(column)
            column[~good] = np.interp(self.u[~good], self.u[good], column[good])
        self.low, self.high = gaussian_filter1d(ends, 3, axis=0, mode="nearest").T

    def spine(self, p):
        """How far along the spine places lie, and how far above it."""
        q = np.asarray(p, float)[:, [0, 2]]
        _, i = self.tree.query(q, workers=2)
        a = np.deg2rad(SPINE.slope[i])
        gap = q - SPINE.path[i]
        return SPINE.u[i] + gap[:, 0] * np.cos(a) + gap[:, 1] * np.sin(a), gap[:, 1] * np.cos(a) - gap[:, 0] * np.sin(a)

    def __call__(self, p):
        """How far along the spine, and the height from -1 at the belly to 1 at the back."""
        u, up = self.spine(p)
        low, high = np.interp(u, self.u, self.low), np.interp(u, self.u, self.high)
        return u, np.clip((up - (low + high) / 2) / ((high - low) / 2), -1.3, 1.3).astype(np.float32)


def stripe(name, q):
    """How far from the middle of a stripe on the side of the head places in the skull's frame lie, in its half widths,
    and from 0 to 1 whether that is below it or above."""
    spec = number("pattern", name)
    path, half = np.array(spec["path"], float), np.array(spec["half"], float)
    order = np.argsort(path[:, 0])
    x = np.clip(q[:, 0], path[order[0], 0], path[order[-1], 0])
    z, half = np.interp(x, path[order, 0], path[order, 1]), np.interp(x, path[order, 0], half[order])
    return np.hypot((q[:, 0] - x) / 1.4, q[:, 2] - z) / half, step((q[:, 2] - z) / half, -0.8, 0.8)


def tail_bands(p):
    """How dark the bands across the tail are."""
    spec = number("pattern", "tail")
    run = p[:, 0] - spec["sweep"] * np.abs(p[:, 1]) + 5 * noise(p, 70, 2, 41)
    far = np.abs((spec["first"] - run + 0.5 * spec["apart"]) % spec["apart"] - 0.5 * spec["apart"])
    half = 0.5 * spec["share"] * spec["apart"]
    start = step(-run, -spec["first"] - half - 5, -spec["first"] - half + 5)
    return start * (1 - step(far, half - 2.5, half + 2.5))


def coat(body, p, n, roots=None):
    """The color of the plumage at places p with outward directions n. roots are the places where their feathers grow:
    the shades from back to belly change from feather to feather and do not cut across them.

    Also returns how strong the marks of single feathers are there: dark streaks on the shaft, pale rims, dark middles,
    round spots before the tip, and the bars of flank and thigh.
    """
    side = np.abs(p[:, 1])
    x, z = p[:, 0], p[:, 2]
    u, rise = body(p)
    rough = 0.17 * noise(p, 62, 2, 11) + 0.08 * noise(p, 17, 2, 12)
    here = rise + rough
    if roots is not None:
        u, rise = body(0.45 * p + 0.55 * roots)
    level = rise + rough
    neck = step(u, SPINE.neck_base - 25, SPINE.neck_base + 45)
    tail = step(-u, 90, 190)
    # Toward the head the dark nape widens until it meets the band through the eye.
    level = level + 0.26 * neck * step(u, SPINE.head - 100, SPINE.head - 15)
    # The feathers that hang over the elbow keep the color of the shoulder that they grow on.
    elbow = step(side, 74, 92) * step(x, 150, 185) * (1 - step(x, 255, 290))
    elbow = elbow * step(z, 345, 380) * (1 - step(z, 430, 465))
    level = level + 0.34 * elbow
    trunk = shade(
        level,
        [(-0.56, TONE["cream"]), (-0.28, TONE["wash"]), (0.00, TONE["sand"]), (0.34, TONE["sand"]),
         (0.74, TONE["back"])],
    )  # fmt: skip
    collar = shade(level, [(-0.36, TONE["wash"]), (-0.04, TONE["sand"]), (0.22, TONE["sand"]), (0.58, TONE["nape"])])
    front = mix(TONE["wash"], TONE["throat"], step(u, SPINE.head - 90, SPINE.head - 10))
    collar = mix(front, collar, step(level, -0.62, -0.28))
    rump = shade(level, [(-0.64, TONE["cream"]), (-0.18, TONE["wash"]), (0.18, TONE["sand"]), (0.70, TONE["back"])])
    out = mix(mix(trunk, collar, neck), rump, tail)

    # The legs are colored outside and cream inside. Toward the bare foot they fade.
    facing = n[:, 1] * np.sign(p[:, 1])
    leg = step(side, 24, 44) * (1 - step(z, 300, 440)) * (1 - step(x, 135, 195))
    leg = leg * step(x + 26 * noise(p, 40, 2, 15), -170, -20)
    leg = np.maximum(leg, 1 - step(z, 225, 262))
    outside = step(facing + 0.25 * noise(p, 30, 2, 13), -0.85, 0.75)
    limb = mix(TONE["cream"], mix(TONE["sand"], TONE["back"], 0.6 * step(z, 230, 340)), outside)
    # Below the knee the short, hair-like feathers are duller, and darker toward the foot.
    limb = mix(limb, 0.75 * TONE["wash"] + 0.25 * TONE["down"], 0.75 * (1 - step(z, 150, 270)))
    limb = mix(limb, TONE["center"], 0.18 * (1 - step(z + 14 * noise(p, 16, 2, 14), 88, 178)))
    out = mix(out, limb, leg)

    # Bars fan out over the flank and the thigh, so that they cross the feathers of both.
    bars = number("pattern", "bars")
    turn = np.rad2deg(np.arctan2(z - bars["fan"][1], x - bars["fan"][0]))
    wave = np.cos(2 * np.pi * (turn / bars["apart"] + 0.24 * noise(p, 75, 2, 31) + 0.10 * noise(p, 22, 2, 32)))
    edge = np.cos(np.pi * bars["share"])
    flank = step(here, -0.78, -0.42) * (1 - step(here, 0.20, 0.56)) * (1 - leg)
    where = np.maximum(flank, leg * outside * step(z, 205, 275)) * step(x, -150, -85) * (1 - step(x, 205, 275))
    where *= (1 - neck) * np.clip(0.95 + 0.7 * noise(p, 90, 2, 33), 0.4, 1)
    bar = bars["strength"] * where * step(wave, edge, edge + 0.32) * (1 - 0.75 * elbow)

    # The first one ends at the root of the tail: the loose feathers of the vent below it are plain.
    dark = tail_bands(p) * step(level, -1.1, -0.4) * (1 - step(-level, -0.35, 0.15) * (1 - step(-x, 205, 235)))
    out = mix(out, TONE["band"], 0.80 * dark * tail)

    out, head, crown = _head(p, out)
    front = neck * step(-level, -0.42, -0.10) * (1 - head) * (1 - 0.8 * step(u, SPINE.head - 70, SPINE.head - 25))
    breast = (1 - neck) * step(u, 205, 265) * step(-level, -0.15, 0.10) * step(z, 318, 350)
    # On the nape and down the back of the neck dark streaks run along the shafts, and no feather has a pale rim.
    streak = np.maximum(front, 0.5 * breast) + 0.80 * head * crown + 0.90 * neck * (1 - head) * step(level, 0.10, 0.45)
    # Feathers of the flank have a darker shaft, but only those of the back a dark middle.
    streak = np.maximum(streak, 0.42 * (1 - head) * (1 - neck) * step(level, -0.70, -0.25))
    above = step(level, 0.0, 0.50) * (1 - head)
    rim = above * (0.90 - 0.82 * neck) * (1 - 0.5 * tail)
    center = above * (0.85 - 0.75 * neck)
    spots = np.maximum(breast, 0.5 * front) * (1 - step(u, SPINE.head - 120, SPINE.head - 60))
    return np.clip(out, 0, 1), np.clip(streak, 0, 1), rim, center, spots, bar


def _head(p, out):
    """The marks of the head over the coat's color: a rufous crown, a pale brow, a dark band through the eye, a warm
    cheek and a pale throat. None of them ends in a line: along their edges the barbs of both colors mix.

    Also returns how much places belong to the head and to its crown.
    """
    q, z = HEAD.local(np.column_stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]])), p[:, 2]
    mixed = 0.32 * noise(p, 1.5, 2, 17, (6, 1, 1)) + 0.24 * noise(p, 8, 2, 18)
    # The cheek reaches farther back at the throat than beside the eye.
    behind = q[:, 0] - 0.55 * (q[:, 2] - 10) + 9 * noise(p, 26, 2, 15)
    head, near = step(behind, -52, 0), step(q[:, 0] + 6 * noise(p, 20, 2, 16), -66, -20)
    head, near = head * step(z, 556, 604), near * step(z, 556, 604)
    brow = np.array(number("pattern", "brow_stripe")["path"], float)[::-1]
    brow = np.vstack([brow, brow[-1] + (18, -12), brow[-1] + (45, -26)])  # In front of the brow the snout falls away.
    crown = step(q[:, 2] - np.interp(q[:, 0], brow[:, 0], brow[:, 1]) + 7 * mixed, -4.0, 8.0)
    face = mix(TONE["throat"], TONE["cheek"], step(q[:, 2] + 12 * mixed, -26, 6))
    ear = np.exp(-(((q[:, 0] - 2) / 19) ** 2) - ((q[:, 2] - 14) / 12) ** 2)
    malar = 1 - step(stripe("malar_stripe", q)[0] + mixed, 0.2, 1.9)
    face = mix(face, TONE["ear"], np.clip((0.55 * ear + 0.42 * malar) * (1 + 1.2 * mixed), 0, 1))
    # The forehead is brown like the snout before it, and only the top of the head is rufous, with darker streaks.
    ahead = plumage.behind(q) + 9 * noise(p, 12, 2, 20)
    cap = mix(TONE["crown"], TONE["mark"], 0.30 * step(noise(p, 2.6, 2, 26, (5, 1, 1)), 0.0, 0.5))
    cap = mix(0.65 * TONE["snout"] + 0.35 * TONE["center"], cap, step(ahead, 2.0, 40.0))
    out = mix(out, mix(face, cap, crown), head)
    away, _ = stripe("brow_stripe", q)
    out = mix(out, TONE["brow"], 0.85 * near * (1 - step(away + mixed, 0.40, 1.60)))
    away, above = stripe("eye_stripe", q)
    # Below, the band fades through brown into the cheek. Above, the pale brow cuts it off sooner.
    out = mix(out, TONE["ear"], 0.70 * near * (1 - step(away + mixed, 0.8, 2.2 - 0.8 * above)))
    out = mix(out, TONE["stripe"], 0.94 * near * (1 - step(away + 0.8 * mixed, 0.62, 1.42 - 0.12 * above)))
    # The first feathers behind the bare snout take after its skin, some more than others, so that no line shows there.
    first = 1 - step(plumage.behind(q) + 2.0 * noise(p, 9, 2, 19) + 3.5 * noise(p, 2.4, 1, 27), -1.0, 26.0)
    bare = mix(TONE["skin"], TONE["snout"], 0.10 + 0.90 * step(q[:, 2], 26, 46))
    out = mix(out, bare, 0.84 * first * near)
    return out, head, crown
