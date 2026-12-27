"""Which way the folds of the skin run: across the mantle and the nape, round the eyes, along the head below them and
along the funnel, away from the mouth over the web and along the arms, and across them between the suckers.
`sculptkit.creases` draws folds and strands along these lines."""

import numpy as np

import body
import funnel
import skeleton
from sculptkit import surface
from sculptkit.surface import step

#: Size of the cells that hold the direction of the lines, in mm.
CELL = 2.0


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def ways(hide, normal):
    """The direction of the folds at each vertex of the skin, as unit vectors along it. hide has the arrays of
    animal.Skin."""
    v, f, part, far = (hide[name] for name in ("v", "f", "part", "far"))
    x, y, z = v.T
    way = np.column_stack([0 * x, -normal[:, 2], normal[:, 1]])

    def turn(own, new):
        """Let the lines run another way where own is 1."""
        nonlocal way
        way = way + own[:, None] * (new - way)

    # Rings round the opening of the eye.
    mirror = np.column_stack([0 * x + 1, np.where(y > 0, 1.0, -1.0), 0 * x + 1])
    near = step(np.abs(y), 6, 11) * (1 - step(body.lids(v)[3], 5, 8)) * (np.abs(x - skeleton.EYE[0]) < 20)
    turn(near, _unit(np.cross(body.sight()[2] * mirror, v - skeleton.EYE * mirror)))
    # Below the eyes along the head.
    along = np.tile([1.0, 0.0, 0.0], (len(v), 1))
    turn(step(x, -36, -31) * (1 - step(z, -2, 3)) * (1 - near), along)
    s, place, *_ = funnel.line()
    slope = _unit(np.gradient(place, axis=0))
    at = np.searchsorted(s, funnel.beside(v)[0]).clip(0, len(s) - 1)
    tube = ((v > funnel.BOX[0]) & (v < funnel.BOX[1])).all(1) & (np.abs(funnel.outside(v)) < 1.5)
    turn(tube.astype(float), np.column_stack([slope[at, 0], 0 * x, slope[at, 1]]))
    # Away from the mouth, and farther out along the arms.
    lead, across = _unit(v), np.zeros_like(v)
    for k, arm in enumerate(skeleton.arms().values()):
        own = part == k
        line = _unit(np.gradient(arm.point, axis=0))
        tangent = np.stack([np.interp(far[own], arm.along, line[:, i]) for i in range(3)], -1)
        free = step(far[own], 25, 45)[:, None]
        lead[own] = _unit(lead[own] * (1 - free) + free * tangent)
        across[own] = arm.at(far[own], "side")
    crown = step(x, -9, 1)
    turn(crown, lead)
    turn(crown * (1 - step(np.sin(hide["turn"]), -0.85, -0.55)) * step(far, 6, 12), across)

    graph = surface.neighbors(f, len(v))
    for _ in range(3):
        way = 0.4 * way + 0.6 * (graph @ way)
        way = _unit(way - (way * normal).sum(1, keepdims=True) * normal)
    return way
