"""Assemble the parts into one closed skin."""

from dataclasses import dataclass
from functools import cache

import numpy as np

import adult
import arms
import body
import crown
import funnel
import mending
import skeleton
from sculptkit import mesh, surface
from sculptkit.dense import Field
from sculptkit.surface import step

#: The middle of the root of the left fin.
FIN = adult.value("fin", "root").mean(0)


class Hide(Field):
    """The field of the whole skin but the free arms. The kit adds up the round shapes. What has an inside of its own
    comes on top: the mantle is cut open, then the funnel is set in, then it and the lids are opened."""

    def __init__(self):
        super().__init__(body.GRAIN)
        self.relief, self.web = crown.Relief(), crown.Web()

    def _measured(self, points):
        points = np.asarray(points, float)
        closed, lifted = body.outline(points)
        d = body.largest(closed, -crown.hollow(points), 2.0) + crown.grooves(points)
        d = body.smallest(d, body.domes(points), 6.0)
        arm = crown.bases()(points)
        d = self.web.joined(points, body.smallest(d, arm, crown.FLOW), arm)
        close = np.flatnonzero(np.abs(d) < 16)
        p = points[close]
        soft = body.softened(p)
        lower, wall, below = body.opened(p, closed[close] + soft, lifted[close])
        shut = d[close] + soft
        d[close] = shut + lower
        near = np.flatnonzero(((p > funnel.BOX[0]) & (p < funnel.BOX[1])).all(1))
        if len(near):
            d[close[near]] = self._with_funnel(p[near], d[close[near]], below[near])
        # Where the edge of the mantle sinks into the flank, wall and head pass softly into each other and then into one
        # skin.
        _, angle = body.beside_edge(p)
        ends = step(angle, body.SHUT[1], body.ENDS[1])
        opened = body.smallest(d[close], wall, 0.35 + 1.1 * ends)
        d[close] = opened + ends * (shut - opened)
        close = np.flatnonzero(np.abs(d) < 3)
        d[close] += self.relief(points[close])
        return body.cut_eyes(points, crown.mouth(points, d))

    def _with_funnel(self, points, d, below):
        """Set the tube into the flesh of the head. Where the wall of the mantle lies on it the tube is pressed flat,
        outside and inside, so that its own wall stays as thick as it is."""
        own = body.largest(d, funnel.apart(points) - funnel.outside(points), 1.5)
        # They flow into each other at the root of the tube, but not where it leaves the head.
        soft = np.interp(points[:, 0], (funnel.BOX[0, 0], -45, -42, -36.5), (0.05, 3.4, 3.4, 0.25))
        soft = np.maximum(soft * (1 - step(np.abs(points[:, 1]), 9.5, 13)), 0.05)
        own = np.minimum(own, body.largest(body.smallest(own, funnel.tube(points), soft), body.GAP - below, 0.6))
        inside = np.maximum(funnel.hollow(points), body.GAP + adult.value("funnel", "wall") - below)
        return body.largest(own, -inside, 0.2)

    def size(self, points):
        """How long the edges of the triangles may be at some points, in mm: long on the plain mantle, shorter on its
        round end, and short round the eyes and wherever the skin ends in a thin lip."""
        x, y, z = points.T
        out = 1.9 - 1.0 * step(x, -64, -42) - 0.8 * (1 - step(x, -126, -108))
        # The feet of the fins spread on this skin.
        out = np.minimum(
            out, 0.8 + 0.12 * np.maximum(np.linalg.norm(np.column_stack([x, np.abs(y), z]) - FIN, axis=1) - 11, 0)
        )
        out = np.minimum(out, 0.19 + 0.22 * np.maximum(body.beside_lids(points) - 0.4, 0))
        ahead, angle = body.beside_edge(points)
        out = np.minimum(
            out, 0.38 + 0.25 * np.maximum(np.abs(ahead) - 0.8, 0) + 0.2 * np.maximum(angle - body.ENDS[1], 0)
        )
        low = (x > funnel.BOX[0, 0]) & (x < funnel.BOX[1, 0])
        along, *_ = funnel.beside(points[low])
        lip = 0.27 + 0.25 * np.maximum(np.abs(along - funnel.line()[-1]) - 0.9, 0)
        out[low] = np.minimum(out[low], np.where(z[low] < -8, lip, np.inf))
        front = x > -4
        out[front] = np.minimum(out[front], 0.26 + 0.075 * np.hypot(y, z)[front] + 0.04 * np.maximum(x[front], 0))
        off, left, _ = self.web.beside(points)
        # The web ends in a thin edge, which goes on along the arms as a crest.
        crest = (np.abs(off) < 1.6) & (x > 20)
        out = np.minimum(out, np.where(crest, 0.42 + 0.17 * np.maximum(left, 0), np.inf))
        # Nobody looks into the depth of the pocket, the funnel and the sockets.
        closed, _ = body.outline(points)
        pocket = (ahead < -3) & (closed < -1.6) & (angle < 85) & (x > funnel.BOX[0, 0] - 12)
        within = np.zeros(len(points), bool)
        within[low] = (funnel.hollow(points[low]) < 0.25) & (along < funnel.line()[-1] - 4)
        *_, high, lid = body.lids(points)
        socket = (lid < -0.7) & (high > 1) & (high < 5.6)
        return np.where(pocket | within | socket, np.maximum(out, 1.3), out)


@cache
def field():
    return Hide()


#: The stretches along x that get a grid of their own: from where on, about how large a voxel is, and how far they reach
#: to the sides, in mm. The first two meet inside the mantle and the last two behind the mouth, where the skin is one
#: plain ring.
STRETCHES, FRONT = ((-130.0, 1.2, 27.0), (-57.0, 0.4, 27.0), (-6.0, 0.3, 34.0)), 36.5

#: How far the middle of an edge may lie off the skin, how far at the lids, whose line on the dark eye everybody sees,
#: and the length below which no edge is split for that, in mm.
ERROR, LIDS, SHORTEST = 0.05, 0.012, 0.3


def boxes(coarse=1.0):
    """The grids for mesh.start(). Each measures a multiple of four voxels, and one fine voxel lies between two of
    them."""
    out, ends = [], [start for start, *_ in STRETCHES[1:]] + [FRONT]
    for i, ((start, voxel, wide), end) in enumerate(zip(STRETCHES, ends)):
        gap = voxel * coarse if i else 0
        long = end - start - gap
        voxel = long / (4 * np.ceil(long / (4 * voxel * coarse)))
        side = 2 * voxel * np.ceil(wide / (2 * voxel))
        out.append(((start + gap, -side, -side), (end, side, side), voxel))
    return out


def carved(say, coarse=1.0):
    """The mesh of everything but the free arms, as the grids give it."""
    hide = field()

    def size(points):
        return coarse * hide.size(points)

    def error(points):
        return np.where(body.beside_lids(points) < 0.8, LIDS, ERROR)

    v, f = mesh.carve(hide, boxes(coarse), size, error, SHORTEST, say=say)
    # On the smooth back many more triangles can be spared than carve() takes away.
    v, f, n, *_ = mesh.merge(v, f, surface.normals(v, f), size(v), error(v), passes=12)
    v, n = mesh.settle(hide, v, f, n, rounds=2)
    f = mesh.flip(v, f, n)
    say(f"{len(f):,} triangles when more of them are merged")
    return v, f


#: The free arms begin at this x, in mm. What mending.evened() needs to know for the open rings there.
SEAM, RING = FRONT - 1.5, (0.2, 0.8, 0.03)


def mended(v, f):
    """That mesh as one plain skin with a web as thin as it is and eight even rings, at which the free arms begin."""
    v = field().web.pressed(v)
    # The grid ends in teeth, and two of them may share a corner. So they go before anything is mended.
    v, f, beyond = mesh.cut(v, f, v[:, 0] - SEAM)
    v, f = mending.evened(v, f[~beyond], *RING)
    v, f = mending.without_crumbs(*mending.without_tunnels(v, f))
    # Where a gap ends, as at the bottom of the pocket behind the edge of the mantle, triangles lie folded over each
    # other. Unfolding draws a few of them out to mere lines.
    for passes in (24, 8):
        v, f = mending.without_lines(mesh.unfold(v, f, passes=passes), f)
    return v, f


@dataclass
class Skin:
    """The whole skin in mm. part says for each vertex which arm in skeleton.ARMS it belongs to, -1 for the body behind
    the mouth. far is how far from the mouth it lies along that arm, turn its angle round the arm from the side in
    radians (above 0 on the back of the arm), and inside whether it looks to the mouth and may carry suckers."""

    v: np.ndarray
    f: np.ndarray
    part: np.ndarray
    far: np.ndarray
    turn: np.ndarray
    inside: np.ndarray


def sewn(v, f):
    """Go on from the open rings at the arms of a mesh of the body to the tips."""
    rings = surface.loops(f)
    if len(rings) != 8 or max(np.abs(v[ring, 0] - SEAM).max() for ring in rings) > 0.01:
        raise RuntimeError(f"The body has {len(rings)} open edges, but there are eight arms")
    middle = np.array([v[ring].mean(0) for ring in rings])
    own, s, angle, _ = field().relief.beside(v)
    front = v[:, 0] > -3
    vs, fs, part, far = [v], [f], [np.where(front, own, -1)], [np.where(front, s, 0)]
    turn = [np.where(front, angle, np.pi / 2)]
    for k, (name, arm) in enumerate(skeleton.arms().items()):
        ring = rings[np.linalg.norm(middle - arm.at(40.0), axis=1).argmin()]
        new, s, angle, t = arms.tube(name, v[ring])
        count = sum(map(len, vs))
        vs.append(new), fs.append(np.append(ring, count + np.arange(len(new)))[t])
        part.append(np.full(len(new), k)), far.append(s), turn.append(angle)
    part, far, turn = (np.concatenate(values) for values in (part, far, turn))
    v, f = np.vstack(vs), np.vstack(fs)
    # A sliver at a seam shades as a speck. With its long edge turned the other way across it is gone.
    return Skin(v, mesh.flip(v, f, surface.normals(v, f)), part, far, turn, (np.sin(turn) < 0.1) & (part >= 0))


def hide(say=lambda line: None, coarse=1.0):
    """The whole skin. coarse makes voxels and triangles larger, to try things out."""
    out = sewn(*mended(*carved(say, coarse)))
    say(f"{len(out.f):,} triangles with all arms")
    return out
