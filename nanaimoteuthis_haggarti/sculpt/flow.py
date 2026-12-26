"""Which way the wrinkles of the skin run, and the rings round the eyes.

The lines run from the mantle to the arms, part round the eyes and the roots of the fins, fan out over the fins and
follow the arms to the rim of the web. `sculptkit.creases` draws the wrinkles along them.
"""

import numpy as np
from scipy.spatial import cKDTree

import adult
import body
import fins
import skeleton
from sculptkit import surface
from sculptkit.creases import CLOSER, bumps, groove, past
from sculptkit.surface import step

#: Size of the cells that hold the direction of the lines, in mm.
CELL = 25.0


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def ways(v, f, part, far, inside, normal):
    """The direction of the wrinkles at each vertex of the skin, as unit vectors along it."""
    x, y, z = v.T
    way = np.tile([-1.0, 0.0, 0.0], (len(v), 1))
    web = part >= 0
    for k, arm in enumerate(skeleton.arms().values()):
        line = _unit(np.gradient(arm.point, axis=0))
        for unit in (k, (k - 1) % len(skeleton.ARMS)):  # The bays on both sides of this arm.
            own = part == unit
            way[own] += np.stack([np.interp(far[own], arm.along, line[:, i]) for i in range(3)], -1)
    way = _unit(way)

    skin = ~web & ~inside
    # Round the eyes, and in long lines past the roots of the fins.
    root = np.array([skeleton.TIP - adult.mm("fin", "root_back"), adult.mm("fin", "root_height")])
    for middle, half, reach in (
        (skeleton.EYE[[0, 2]], adult.mm("eye", "opening") / 2 + 12, 420.0),
        (root, np.array([0.55 * adult.mm("fin", "root_length"), 80.0]), 700.0),
    ):
        offset = v[:, [0, 2]] - middle
        near = skin * step(np.abs(y), 220, 330) * (1 - step(np.linalg.norm(offset, axis=1), 0.5 * reach, reach))
        flow = past(offset, half, np.array([-1.0, 0.0]))
        way = _unit(way + near[:, None] * (np.stack([flow[:, 0], 0 * x, flow[:, 1]], -1) - way))
    # Over the fins they fan out from the root and meet the rim squarely.
    line, _ = fins._outline()
    base, out, _ = fins._axes()
    flat = np.column_stack([x, np.abs(y)])
    reached, foot = cKDTree(line).query(flat)
    fan = _unit(flat - (base - 0.75 * out))
    fan = _unit(fan + 0.9 * (1 - step(reached, 20, 330))[:, None] * _unit(line[foot] - flat) * (reached > 4)[:, None])
    fan = np.column_stack([fan[:, 0], fan[:, 1] * np.sign(y), 0 * x])
    way = _unit(way + (step(np.abs(y), 590, 700) * ((part < -1) | skin))[:, None] * (fan - way))
    # Round the mouth they lead away from it.
    away = v - skeleton.MOUTH
    lead = _unit(np.column_stack([0 * x, y, z]) + 0.02 * way)
    near = (inside & ~web) | (inside & (np.linalg.norm(away, axis=1) < 420))
    way = _unit(way + (near * (1 - step(np.linalg.norm(away, axis=1), 160, 420)))[:, None] * (lead - way))
    # Along the funnel.
    path, wide, _ = body.funnel()
    gap, _ = surface.from_segments(v, path[:-1], path[1:])
    own = skin & (gap.min(1) < 1.35 * wide.max()) & (z < -340)
    way[own] = _unit(np.diff(path, axis=0))[gap.argmin(1)][own]

    graph = surface.neighbors(f, len(v))
    for _ in range(4):
        way = 0.4 * way + 0.6 * (graph @ way)
        way = _unit(way - (way * normal).sum(1, keepdims=True) * normal)
    return way


def rings(p, seed):
    """Round each eye the skin lies in rings that come and go. For each point: how far outside the opening it lies in
    mm, how deep it lies in a fine and in a deep groove from 0 to 1, and which share of their full depth they have
    there."""
    side = np.where(p[:, 1] > 0, 1.0, -1.0)
    half = adult.mm("eye", "opening") / 2
    offset = p[:, [0, 2]] - skeleton.EYE[[0, 2]]
    r = np.linalg.norm(offset / half, axis=1)
    away = np.linalg.norm(offset, axis=1) * (1 - 1 / np.maximum(r, 1e-6))
    away = np.where(np.abs(p[:, 1]) > 250, away, 1e4)
    turn = np.arctan2(offset[:, 1] / half[1], offset[:, 0] / half[0])
    out = [away]
    near = away < 330
    for (spacing, _), more in zip((adult.mm("relief", "eye_fine"), adult.mm("relief", "eye_deep")), (0, 50)):
        # Along the rings the values change slowly. They run on a circle, so that no seam shows where the angle starts
        # again.
        reach = 0.9 + 0.4 * np.minimum(away[near], 200) / 100
        c, s = reach * np.cos(turn[near]), reach * np.sin(turn[near])
        q = np.column_stack([away[near] / (CLOSER * spacing) + 7.3 * side[near], c, s]).astype(np.float32)
        q[:, 0] += 1.1 * bumps(np.column_stack([0.1 * q[:, 0], 0.8 * c, 0.8 * s]).astype(np.float32), seed + more + 5)
        deep = np.zeros(len(p), np.float32)
        deep[near] = groove(bumps(q, seed + more) / 0.27, 0.9)
        out.append(deep)
    fade = step(away, 1, 12) * (1 - step(away, 70, 250))
    return (*out, fade)
