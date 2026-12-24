"""Where the animal is dark and where it is pale: its pattern as a function of the place on the body in the rest pose.

The painters of the coat, of the wings and of the bare skin all ask here. So the pattern runs on from one to the other,
and it follows the body when the shape changes. Every color is a choice: see "colors" and "pattern" in adult.json.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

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


def stripe(name, q, grow=0.0):
    """How much places, given in the skull's frame, belong to one of the stripes on the side of the head."""
    spec = number("pattern", name)
    path, half = np.array(spec["path"], float), np.array(spec["half"], float)
    order = np.argsort(path[:, 0])
    x = np.clip(q[:, 0], path[order[0], 0], path[order[-1], 0])
    z, half = np.interp(x, path[order, 0], path[order, 1]), np.interp(x, path[order, 0], half[order])
    away = np.hypot((q[:, 0] - x) / 1.4, q[:, 2] - z)
    return 1 - step(away / (half + grow), 0.72, 1.18)


def tail_bands(p):
    """The dark bands across the tail and its pale end: how dark, and how much it belongs to the pale end."""
    spec = number("pattern", "tail")
    run = p[:, 0] - spec["sweep"] * np.abs(p[:, 1]) + 5 * noise(p, 70, 2, 41)
    wave = np.cos(2 * np.pi * (spec["first"] - run) / spec["apart"])
    edge = np.cos(np.pi * spec["share"])
    regular = step(wave, edge - 0.20, edge + 0.20) * step(-run, -spec["first"] - 0.3 * spec["apart"], -spec["first"])
    start, end = spec["last"]
    # A clear space parts the broad band from the regular ones.
    regular *= 1 - step(-run, -start - 0.62 * spec["apart"], -start - 0.52 * spec["apart"])
    broad = step(-run, -start - 4, -start + 4) * (1 - step(-run, -end - 5, -end + 5))
    return np.maximum(regular, broad), step(-run, -end - 5, -end + 5)


def coat(body, p, n):
    """The color of the plumage at places p with outward directions n.

    Also returns how strong the marks of single feathers are there: dark streaks on the shaft, pale rims, dark centers.
    """
    side = np.abs(p[:, 1])
    q = HEAD.local(np.column_stack([p[:, 0], side, p[:, 2]]))
    x, z = p[:, 0], p[:, 2]
    u, rise = body(p)
    level = rise + 0.17 * noise(p, 62, 2, 11) + 0.08 * noise(p, 17, 2, 12)
    neck = step(u, SPINE.neck_base - 25, SPINE.neck_base + 45)
    tail = step(-u, 90, 190)
    # Toward the head the dark nape widens until it meets the stripe through the eye.
    level = level + 0.26 * neck * step(u, SPINE.head - 100, SPINE.head - 15)
    trunk = shade(
        level,
        [(-0.62, TONE["cream"]), (-0.30, TONE["wash"]), (-0.02, TONE["sand"]), (0.38, TONE["sand"]),
         (0.86, TONE["back"])],
    )  # fmt: skip
    collar = shade(
        level,
        [(-0.45, TONE["cream"]), (-0.12, TONE["wash"]), (0.12, TONE["sand"]), (0.34, TONE["sand"]),
         (0.66, TONE["nape"])],
    )  # fmt: skip
    rump = shade(level, [(-0.75, TONE["cream"]), (-0.25, TONE["wash"]), (0.15, TONE["sand"]), (0.70, TONE["back"])])
    out = mix(mix(trunk, collar, neck), rump, tail)

    # The legs are sandy outside and cream inside. Toward the bare foot they fade.
    facing = n[:, 1] * np.sign(p[:, 1])
    leg = step(side, 24, 44) * (1 - step(z, 335, 420)) * (1 - step(x, 135, 195)) * step(x, -115, -55)
    outside = step(facing + 0.15 * noise(p, 30, 2, 13), -0.30, 0.40)
    limb = mix(TONE["cream"], mix(TONE["sand"], TONE["back"], 0.10 * np.ones(len(p))), outside)
    limb = mix(limb, TONE["wash"], 0.55 * (1 - step(z, 130, 250)))
    out = mix(out, limb, leg)

    # Bars fan out over the flank and the thigh, so that they run across the feathers of both.
    bars = number("pattern", "bars")
    turn = np.rad2deg(np.arctan2(z - bars["fan"][1], x - bars["fan"][0]))
    wave = np.cos(2 * np.pi * (turn / bars["apart"] + 0.24 * noise(p, 75, 2, 31) + 0.10 * noise(p, 22, 2, 32)))
    edge = np.cos(np.pi * bars["share"])
    flank = step(level, -0.78, -0.42) * (1 - step(level, 0.16, 0.52)) * (1 - leg)
    where = np.maximum(flank, leg * outside * step(z, 205, 275)) * step(x, -150, -85) * (1 - step(x, 205, 275))
    where *= (1 - neck) * np.clip(0.95 + 0.7 * noise(p, 90, 2, 33), 0.4, 1)
    out = mix(out, TONE["mark"], bars["strength"] * where * step(wave, edge - 0.32, edge + 0.32))

    dark, end = tail_bands(p)
    out = mix(out, TONE["tip"], 0.8 * end * tail)
    out = mix(out, TONE["band"], 0.80 * dark * tail * step(level, -1.1, -0.4))

    # The head: a dark crown, a pale brow, a dark stripe through the eye, a pale cheek.
    # Its pale cheek reaches farther back at the throat than beside the eye.
    behind = q[:, 0] - 0.55 * (q[:, 2] - 10) + 9 * noise(p, 26, 2, 15)
    head = step(behind, -40, -4) * step(z, 560, 600)
    brow = np.array(number("pattern", "brow_stripe")["path"], float)[::-1]
    brow = np.vstack([brow, brow[-1] + (18, -12), brow[-1] + (45, -26)])  # In front of the brow the snout falls away.
    crown = step(q[:, 2] - np.interp(q[:, 0], brow[:, 0], brow[:, 1]), -1.0, 5.0)
    ear = np.exp(-(((q[:, 0] - 2) / 15) ** 2) - ((q[:, 2] - 15) / 10) ** 2)
    face = mix(TONE["cream"], TONE["ear"], 0.55 * ear + 0.10 * noise(p, 12, 2, 14))
    face = mix(face, TONE["crown"], crown)
    out = mix(out, face, head)
    near = step(q[:, 0] + 6 * noise(p, 20, 2, 16), -62, -24) * step(z, 560, 600)
    out = mix(out, TONE["brow"], 0.92 * near * stripe("brow_stripe", q))
    out = mix(out, TONE["stripe"], 0.94 * near * stripe("eye_stripe", q))

    front = neck * step(-level, -0.42, -0.10) * (1 - head) * (1 - 0.8 * step(u, SPINE.head - 70, SPINE.head - 25))
    breast = (1 - neck) * step(u, 205, 265) * step(-level, -0.15, 0.10) * step(z, 318, 350)
    streak = np.maximum(front, 0.85 * breast) + 0.45 * head * crown + 0.35 * neck * step(level, 0.35, 0.60)
    above = step(level, 0.12, 0.45) * (1 - head)
    rim = above * (0.62 - 0.40 * neck) * (1 - 0.5 * tail)
    center = above * (0.55 - 0.20 * neck)
    return np.clip(out, 0, 1), np.clip(streak, 0, 1), rim, center
