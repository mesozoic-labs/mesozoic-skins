"""Assemble the parts into one closed skin.

The mantle, the head and the roots of fins and arms are found with marching cubes. The arms with their web and the blades of
the fins are too thin for that, so they are laid out by hand (see umbrella.py and fins.py) and sewn on.
"""

from dataclasses import dataclass

import numpy as np

import arms
import beak
import body
import fins
import mouth
import skeleton
import umbrella
import web
from crossing import itself
from dense import Field
from even import even, loops, turned
from sculptkit import surface

#: The size of a voxel over the plain parts of the body, in mm.
VOXEL = 36.0
#: How long the edges of the front mesh are at least and at most, and how far one may leave the round of the skin, in mm.
LEAST, COARSE, SAG = 5.0, 40.0, 0.4
#: Where there is something small to see: how long the edges are there and up to which distance from it, in mm.
SMALL = (
    ("left_lid", 4, 22),
    ("right_lid", 4, 22),
    ("mantle_edge", 4, 14),
    ("funnel", 12, 80),
    ("funnel_mouth", 4, 62),
    ("mouth", 4, 60),
    ("gape", 2.6, 9),
    ("mouth", 5, 108),
)
#: Arms and web are sewn on this far behind the mouth and the blades of the fins this far from the midline, in mm.
SEAM, CUT = 200.0, 690.0
#: Lips, funnel, mantle edge and eyes all lie in a short part of the body, and the fins leave it with thin edges. In these
#: stretches along x, y and z the voxels are smaller: where each begins and ends, how gently, and what share of the size is left.
#: The smallest are for the jaws, the mouth of the funnel and the slit in the mantle.
FINE = (
    ((-260, 290, 150, 0.35), (410, 455, 80, 0.35), (-256, -95, 50, 0.1), (222, 335, 50, 0.11)),
    ((-200, 200, 90, 0.17), (-56, 82, 40, 0.12), (-550, -480, 60, 0.35), (480, 550, 60, 0.35)),
    ((-560, -390, 90, 0.35), (-118, 130, 50, 0.2), (-528, -395, 40, 0.1), (-35, 72, 40, 0.11)),
)


@dataclass
class Hide:
    """The whole skin. part says for each vertex what it belongs to: the head, a fin or one of the eight webs, numbered like the
    arm in skeleton.ARMS that it starts from and reaching from the middle of that arm to the middle of the next. far says how far
    from the mouth it is along them, inside whether it is on the side of the mouth and the suckers, and across how far across its
    web it lies: 0 on the middle of the first arm, 1 and 2 where web and arms meet, 3 on the middle of the other arm."""

    v: np.ndarray
    f: np.ndarray
    part: np.ndarray
    far: np.ndarray
    inside: np.ndarray
    across: np.ndarray

    HEAD, LEFT_FIN, RIGHT_FIN = -1, -2, -3


class Stretched:
    """The field in a space where the parts with small details are stretched, so that even voxels there mesh them finely."""

    def __init__(self, field):
        self.field, self.maps = field, []
        for low, high, stretches in zip((-1100, -900, -900), (2100, 900, 700), FINE):
            x = np.arange(low, high + 1, 2.0)
            size = np.ones(len(x))
            for start, end, soft, share in stretches:
                deep = skeleton.step((x - start + soft) / soft) * skeleton.step((end + soft - x) / soft)
                size = np.minimum(size, 1 - (1 - share) * deep)
            count = np.concatenate([[0], np.cumsum(4.0 / (size[1:] + size[:-1]))])
            self.maps.append((x, count - np.interp(0, x, count)))

    def fit(self, axis, cut, block, near=120.0):
        """Make the voxels next to a cut a little smaller, so that a grid of whole blocks ends exactly there."""
        x, u = self.maps[axis]
        far, side = abs(np.interp(cut, x, u)), np.sign(cut)
        u += side * (block * np.ceil(far / block) - far) * np.clip((side * (x - cut) + near) / near, 0, None)

    def inward(self, p):
        """From the body to the stretched space."""
        return np.stack([np.interp(p[..., i], x, u) for i, (x, u) in enumerate(self.maps)], -1)

    def outward(self, p):
        return np.stack([np.interp(p[..., i], u, x) for i, (x, u) in enumerate(self.maps)], -1)

    def __call__(self, points):
        return self.field(self.outward(points))


def _pleats(points):
    """How deep the pleats of the web lie below the round of the head. None of them runs over the funnel."""
    deep, path = web.dents(points), body.LANDMARKS["funnel"]
    near = np.flatnonzero((deep > 0) & (points[:, 2] < path[:, 2].max()) & (np.abs(points[:, 1]) < 200))
    gap = surface.from_segments(points[near], path[:-1], path[1:])[0].min(1)
    deep[near] *= skeleton.step((gap - 55) / 60)
    return deep


def front(grain=3.0):
    """The field of everything but the far part of the arms and the blades of the fins."""
    f = Field(grain)
    body.add_trunk(f)
    mouth.hollow(f)
    # Outside the arms only show as pleats. Their backs lie deep enough here not to swell the outline.
    arms.add(f, (-300, 950), sunk=60)
    fins.add(f)
    body.add_folds(f)
    body.add_opening(f)
    body.add_eyes(f)
    mouth.add(f)
    f.dent = _pleats
    body.LANDMARKS["mouth"] = skeleton.MOUTH
    gap = beak.gape()[0]
    body.LANDMARKS["gape"] = np.concatenate([gap[:, 0], gap[::-1, -1]])
    return f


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


def fineness(v, f, n):
    """How long the edges may be at each vertex of the front mesh, in mm: short where the skin bends, and wherever there is
    something small to see."""
    links = surface.neighbors(f, len(v)).tocsr()
    one, two = np.repeat(np.arange(len(v)), np.diff(links.indptr)), links.indices
    way = np.maximum(np.linalg.norm(v[one] - v[two], axis=1), 2)
    bend = np.maximum.reduceat(np.linalg.norm(n[one] - n[two], axis=1) / way, links.indptr[:-1])
    # An edge across an arc of this radius leaves it by no more than SAG.
    size = np.clip(np.sqrt(8 * SAG / np.maximum(links @ (links @ bend), 1e-6)), LEAST, COARSE)
    marks = body.LANDMARKS
    for name, least, near in SMALL:
        line = np.atleast_2d(marks[name])
        gap = (
            surface.from_segments(v, line[:-1], line[1:])[0].min(1)
            if len(line) > 1
            else np.linalg.norm(v - line, axis=1)
        )
        size = np.minimum(size, least + 0.2 * np.maximum(gap - near, 0))
    # No edge is much longer than those beside it.
    for _ in range(80):
        size = np.minimum(size, np.minimum.reduceat(size[two] + 0.2 * way, links.indptr[:-1]))
    return size


def head(voxel=VOXEL, fine=True):
    """The voxel part of the skin, open behind the mouth and at both fins, and its field."""
    f = front()
    space = Stretched(f)
    for cut in (-CUT, CUT):
        space.fit(1, cut, 4 * voxel)
    low, high = space.inward(np.array([[skeleton.MOUTH[0] - SEAM + 25, -CUT, -720], [skeleton.TIP + 30, CUT, 560]]))
    v, t = surface.extract(space, low, high - (0, 0.01, 0), voxel)
    v = space.outward(v)
    # The skin outside and the skin round the mouth only meet far away, at the rim of the web. Keep both, but no crumbs.
    _, label = surface.pieces(t, len(v))
    v, t = surface.keep(v, t, np.bincount(label)[label] > 500)
    v = surface.relax(f, v, t, 2, 1)
    if fine:
        n = f.gradient(v)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        v, t = even(f, v, t, n, fineness(v, t, n))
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
    across = [np.zeros(count)]

    def sew(v1, f1, seams, kind, away, within, place):
        """Append a piece and close its seams."""
        base = sum(map(len, vertices))
        for own, other, round_, turn in seams:
            strip = _facing(t, sewn(own, round_(v[own]), other + base, round_(v1[other]), turn))
            faces.append(strip)
        faces.append(_facing(strip, f1 + base))
        for all_, own in ((vertices, v1), (part, kind), (far, away), (inside, within), (across, place)):
            all_.append(own)

    v1, f1, outer, inner, unit, away, within, place = umbrella.drawn(SEAM, field)
    middle = skeleton.axis(SEAM)

    def angle(p):
        return np.arctan2(p[:, 2] - middle[2], p[:, 1] - middle[1]) % (2 * np.pi)

    sew(v1, f1, [(rings[0], outer, angle, 2 * np.pi), (rings[1], inner, angle, 2 * np.pi)], unit, away, within, place)
    for line in (line for line, fin in zip(ends, at_fin) if fin):
        side = 1 if v[line, 1].mean() > 0 else -1
        v1, f1, first = fins.skin(side, np.abs(v[line, 1]).mean() + 12)
        # The blade starts on the skin that the voxel part ends with, and only gradually takes its own shape.
        own = 1 - surface.step(np.abs(v1[:, 1]), CUT + 20, CUT + 260)
        near = own > 0
        v1[near] += own[near, None] * (field.project(v1[near], rounds=4) - v1[near])
        kind = np.full(len(v1), Hide.LEFT_FIN if side > 0 else Hide.RIGHT_FIN)
        seam = (line, first, lambda p, side=side: fins.around(p, side), 2.0)
        sew(v1, f1, [seam], kind, np.zeros(len(v1)), np.zeros(len(v1), bool), np.zeros(len(v1)))
    v, t = np.vstack(vertices), np.vstack(faces)
    # The small triangles of the front mesh and the wide ones of the fins share their seam better with some edges turned.
    near = ((np.abs(np.abs(v[t][..., 1]) - CUT - 6) < 60) & (v[t][..., 0] > 0)).all(1)
    t[near] = turned(v, t[near])
    v = _untangle(_smooth_seams(field, v, t), t)
    return Hide(v, t, *(np.concatenate(x) for x in (part, far, inside, across)))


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


def _untangle(v, f, reach=180.0, rounds=40):
    """The creases between the arms are so sharp that one can fold over itself where the parts meet. Open it just there, by no
    more than it takes."""
    f, graph = f[np.abs(v[f].mean(1)[:, 0] - skeleton.MOUTH[0] + SEAM) < reach], surface.neighbors(f, len(v))
    for _ in range(rounds):
        crossed = np.unique(itself(v, f))
        if not len(crossed):
            break
        v[crossed] += 0.2 * (graph[crossed] @ v - v[crossed])
    return v
