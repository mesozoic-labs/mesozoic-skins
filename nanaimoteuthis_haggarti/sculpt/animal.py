"""Assemble the parts into one closed skin.

The mantle, the head and the roots of fins and arms are found with marching cubes. The arms with their web and the blades of
the fins are too thin for that, so they are laid out by hand (see umbrella.py and fins.py) and sewn on.
"""

from dataclasses import dataclass

import numpy as np

import arms
import body
import fins
import mouth
import skeleton
import umbrella
import web
from dense import Field
from sculptkit import surface

#: The size of a voxel over the plain parts of the body, in mm.
VOXEL = 36.0
#: How long an edge of the mesh may be over the plain parts, in mm.
COARSE = 40.0
#: Arms and web are sewn on this far behind the mouth and the blades of the fins this far from the midline, in mm.
SEAM, CUT = 200.0, 690.0
#: Lips, funnel, mantle edge and eyes all lie in a short part of the body, and the fins leave it with thin edges. In these
#: stretches along x, y and z, given with their ends and how gently they begin, the voxels are this much smaller.
FINE, CLOSER = (((-260, 290, 150), (410, 455, 80)), ((-200, 200, 90),), ((-560, -390, 90), (80, 130, 60))), 0.35


@dataclass
class Hide:
    """The whole skin. part says for each vertex what it belongs to: the head, a fin or one of the eight webs, numbered like the
    arm in skeleton.ARMS that it starts from and reaching from the middle of that arm to the middle of the next. far says how far
    from the mouth it is along them, and inside whether it is on the side of the mouth and the suckers."""

    v: np.ndarray
    f: np.ndarray
    part: np.ndarray
    far: np.ndarray
    inside: np.ndarray

    HEAD, LEFT_FIN, RIGHT_FIN = -1, -2, -3


class Stretched:
    """The field in a space where the parts with small details are stretched, so that even voxels there mesh them finely."""

    def __init__(self, field):
        self.field, self.maps = field, []
        for low, high, stretches in zip((-1100, -900, -900), (2100, 900, 700), FINE):
            x = np.arange(low, high + 1, 2.0)
            size = np.ones(len(x))
            for start, end, soft in stretches:
                deep = skeleton.step((x - start + soft) / soft) * skeleton.step((end + soft - x) / soft)
                size = np.minimum(size, 1 - (1 - CLOSER) * deep)
            count = np.concatenate([[0], np.cumsum(4.0 / (size[1:] + size[:-1]))])
            self.maps.append((x, count - np.interp(0, x, count)))

    def inward(self, p):
        """From the body to the stretched space."""
        return np.stack([np.interp(p[..., i], x, u) for i, (x, u) in enumerate(self.maps)], -1)

    def outward(self, p):
        return np.stack([np.interp(p[..., i], u, x) for i, (x, u) in enumerate(self.maps)], -1)

    def __call__(self, points):
        return self.field(self.outward(points))


def front(grain=3.0):
    """The field of everything but the far part of the arms and the blades of the fins."""
    f = Field(grain)
    body.add_trunk(f)
    mouth.hollow(f)
    # Outside the arms only show as pleats. Their backs lie deep enough here not to swell the outline.
    arms.add(f, (-300, 950), sunk=60)
    fins.add(f)
    body.add_folds(f)
    body.add_funnel(f)
    body.add_opening(f)
    body.add_eyes(f)
    mouth.add(f)
    f.dent = web.dents
    return f


def loops(f):
    """The open edges of a mesh as closed lines of vertex numbers."""
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    count = f.max() + 1
    alone = ~np.isin(edge[:, 0] * count + edge[:, 1], edge[:, 1] * count + edge[:, 0])
    follow = dict(edge[alone].tolist())
    out = []
    while follow:
        line = [next(iter(follow))]
        while line[-1] in follow:
            line.append(follow.pop(line[-1]))
        out.append(np.array(line[:-1]))
    return out


def sewn(one, a, two, b, turn):
    """A strip of triangles between two closed lines of vertices. a and b say how far round each vertex lies, up to turn."""

    def ordered(line, at):
        step = (np.diff(at) + turn / 2) % turn - turn / 2
        if np.median(step) < 0:
            line, at = line[::-1], at[::-1]
        first = at.argmin()
        line, at = np.roll(line, -first), np.roll(at, -first)
        return np.append(line, line[0]), np.append(np.maximum.accumulate(at), at[0] + turn)

    (one, a), (two, b) = ordered(one, a), ordered(two, b)
    i, j, out = 0, 0, []
    while i < len(one) - 1 or j < len(two) - 1:
        if j == len(two) - 1 or (i < len(one) - 1 and a[i + 1] < b[j + 1]):
            out.append((one[i], one[i + 1], two[j]))
            i += 1
        else:
            out.append((one[i], two[j + 1], two[j]))
            j += 1
    return np.array(out)


def _facing(f, strip):
    """The strip with its triangles turned the way that fits the mesh it is sewn to: a shared edge runs both ways."""
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    mine = np.vstack([strip[:, [0, 1]], strip[:, [1, 2]], strip[:, [2, 0]]])
    count = max(f.max(), strip.max()) + 1
    same = np.isin(mine[:, 0] * count + mine[:, 1], edge[:, 0] * count + edge[:, 1]).sum()
    return strip[:, ::-1] if same > 10 else strip


def fineness(p):
    """How long the edges of the front mesh may be, in mm: short where there is something small to see."""
    step, marks = surface.step, body.LANDMARKS
    left = np.column_stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]])
    size = np.minimum(
        COARSE, 7.5 + (COARSE - 7.5) * step(np.linalg.norm((left - skeleton.EYE) / (1, 0.7, 1), axis=1), 85, 240)
    )
    for line in fins.corners(CUT + 10):
        gap = surface.from_segments(left, line[:-1], line[1:])[0].min(1)
        size = np.minimum(size, 13 + (COARSE - 13) * step(gap, 30, 130))
    for name, least, near, far in (("funnel", 12, 80, 220), ("mantle_edge", 7, 24, 160)):
        line = marks[name]
        gap = surface.from_segments(p, line[:-1], line[1:])[0].min(1)
        size = np.minimum(size, least + (COARSE - least) * step(gap, near, far))
    size = np.minimum(size, 6.5 + (COARSE - 6.5) * step(np.linalg.norm(p - marks["funnel_mouth"], axis=1), 65, 180))
    size = np.minimum(size, COARSE - 18 * step(-p[:, 0], 60, 200))  # The pleats begin here.
    return np.minimum(size, 5.5 + (COARSE - 5.5) * step(np.linalg.norm(p - skeleton.MOUTH, axis=1), 105, 200))


def head(voxel=VOXEL, fine=True):
    """The voxel part of the skin, open behind the mouth and at both fins, and its field."""
    f = front()
    space = Stretched(f)
    low, high = space.inward(np.array([[skeleton.MOUTH[0] - SEAM + 25, -CUT, -720], [skeleton.TIP + 30, CUT, 560]]))
    # The grid is made of blocks of four voxels. It has to end exactly at the cuts through the fins.
    blocks = np.round((high[1] - low[1]) / (4 * voxel))
    low[1] = -2 * voxel * blocks
    v, t = surface.extract(space, low, (high[0], -low[1] - 0.01, high[2]), voxel)
    v = space.outward(v)
    # The skin outside and the skin round the mouth only meet far away, at the rim of the web. Keep both, but no crumbs.
    _, label = surface.pieces(t, len(v))
    v, t = surface.keep(v, t, np.bincount(label)[label] > 500)
    v = surface.relax(f, v, t, 5, 2)
    if fine:
        v, t = surface.refine(f, v, t, fineness, rounds=2)
    return v, t, f


def hide(voxel=VOXEL, fine=True):
    """The whole skin."""
    v, t, field = head(voxel, fine)
    ends, count = loops(t), len(v)
    at_fin = [np.abs(v[line, 1]).min() > CUT - 60 for line in ends]
    rings = [line for line, fin in zip(ends, at_fin) if not fin]
    rings.sort(key=lambda line: -np.linalg.norm(np.ptp(v[line], axis=0)))
    if sum(at_fin) != 2 or len(rings) != 2:
        raise RuntimeError(f"The front mesh has {len(ends)} open edges instead of four")
    _, piece = surface.pieces(t, count)
    round_mouth = piece == piece[np.linalg.norm(v - skeleton.MOUTH, axis=1).argmin()]
    vertices, faces, part, far, inside = [v], [t], [np.full(count, Hide.HEAD)], [np.zeros(count)], [round_mouth]

    def sew(v1, f1, seams, kind, away, within):
        """Append a piece and close its seams."""
        base = sum(map(len, vertices))
        for own, other, round_, turn in seams:
            strip = _facing(t, sewn(own, round_(v[own]), other + base, round_(v1[other]), turn))
            faces.append(strip)
        faces.append(_facing(strip, f1 + base))
        for all_, own in ((vertices, v1), (part, kind), (far, away), (inside, within)):
            all_.append(own)

    v1, f1, outer, inner, unit, away, within = umbrella.drawn(SEAM, field)
    middle = skeleton.axis(SEAM)

    def angle(p):
        return np.arctan2(p[:, 2] - middle[2], p[:, 1] - middle[1]) % (2 * np.pi)

    sew(v1, f1, [(rings[0], outer, angle, 2 * np.pi), (rings[1], inner, angle, 2 * np.pi)], unit, away, within)
    for line in (line for line, fin in zip(ends, at_fin) if fin):
        side = 1 if v[line, 1].mean() > 0 else -1
        v1, f1, first = fins.skin(side, np.abs(v[line, 1]).mean() + 12)
        # The blade starts on the skin that the voxel part ends with, and only gradually takes its own shape.
        own = 1 - surface.step(np.abs(v1[:, 1]), CUT + 20, CUT + 260)
        near = own > 0
        v1[near] += own[near, None] * (field.project(v1[near], rounds=4) - v1[near])
        kind = np.full(len(v1), Hide.LEFT_FIN if side > 0 else Hide.RIGHT_FIN)
        seam = (line, first, lambda p, side=side: fins.around(p, side), 2.0)
        sew(v1, f1, [seam], kind, np.zeros(len(v1)), np.zeros(len(v1), bool))
    v, t = np.vstack(vertices), np.vstack(faces)
    v = _smooth_seams(field, v, t)
    return Hide(v, t, np.concatenate(part), np.concatenate(far), np.concatenate(inside))


def _smooth_seams(field, v, f, reach=110.0, rounds=10):
    """Even out the strips that join the parts."""
    back = np.abs(v[:, 0] - skeleton.MOUTH[0] + SEAM)
    aside = np.where(v[:, 0] > 0, np.abs(np.abs(v[:, 1]) - CUT - 6), 1e9)
    gap = np.minimum(back, 1.6 * aside)
    near = np.flatnonzero(gap < reach)
    weight = 0.5 * (1 - surface.step(gap[near], 0.35 * reach, reach))[:, None]
    graph = surface.neighbors(f, len(v))[near]
    for turn in range(rounds):
        v[near] += weight * (graph @ v - v[near])
        if turn % 3 == 2 or turn == rounds - 1:
            v[near] = field.project(v[near], rounds=2)
    return v
