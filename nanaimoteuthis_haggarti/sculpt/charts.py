"""Cut the finished meshes into pieces that lie flat, and lay these out in their images.

The skin has three images: the body with its fins, the outside of arms and web, and their inside. Cuts run where few people look:
along the middle of back and belly, round the roots of the fins, and along the valleys between the arms. The image of the outside
reaches round the rim of the web, so that nothing is cut where the light shines through. No cut runs along the rim of a fin
either. MuJoCo works out the light on both sides of a cut by itself, and on a round rim that shows as a line.
"""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, dijkstra, maximum_flow

import fins
import skeleton
import web
from sculptkit import atlas, surface

#: How far the image of the outside of the web reaches round its rim, in mm. Light only soaks through the web where both of its
#: faces belong to the same mesh, so this has to be more than the width of the thin rim.
AROUND_RIM = 325.0
#: How far the upper side of a fin reaches round its rim onto the lower side, in mm.
AROUND_FIN = 50.0
#: Up to this distance from the mouth the inside of the closed arms is a dark tube. Nobody looks into it until the web opens.
#: Between the first two numbers, in mm, lie the lips. The tube gets this share of the pixels to a millimeter.
TUBE, LIPS, COARSE = 2150.0, 140.0, 0.65
#: The seam between two arms runs along this place of their bay if it has an even number of valleys, and in the middle otherwise.
FIRST_VALLEY = 1 + 1 / 3


def edges(v, f):
    """How long the edge between any two neighboring vertices is, as a sparse matrix."""
    links = surface.neighbors(f, len(v)).tocsr()
    one = np.repeat(np.arange(len(v)), np.diff(links.indptr))
    links.data = np.linalg.norm(v[one] - v[links.indices], axis=1)
    return links


def _arm(hide, f):
    """The arm that each triangle of arms and web belongs to, with half of the web on both sides."""
    cut = np.full(len(skeleton.ARMS), 1.5)
    for k, sector in enumerate(web.sectors()):
        if len(list(sector.inner(np.arange(200.0, 4000, 25)))) == 2:
            cut[k] = FIRST_VALLEY
    unit = hide["part"][f]
    own = unit >= 0
    across = np.where(own, hide["across"][f], 0).sum(1) / own.sum(1)
    low, high = np.where(own, unit, 99).min(1), unit.max(1)
    arm = (low + (across > cut[low])) % len(cut)
    # Triangles over the middle of an arm have corners in two bays.
    return np.where(low == high, arm, np.where((low == 0) & (high == len(cut) - 1), 0, high))


def _left(v, f, room=40.0):
    """Which triangles of the body lie on its left. The cut along the middle of back and belly takes the shortest row of edges
    within room mm of it, so that it runs straight instead of round every other triangle."""
    edge = np.sort(np.concatenate([f[:, [i, (i + 1) % 3]] for i in range(3)]), axis=1)
    order = np.lexsort(edge.T)
    two = np.flatnonzero((edge[order][1:] == edge[order][:-1]).all(1))
    a, b, ends = order[two] % len(f), order[two + 1] % len(f), v[edge[order[two]]]
    y = v[f].mean(1)[:, 1]
    # All triangles farther left are one node and all farther right another one. As much as possible flows from node to node
    # through the edges, the more the longer they are. The narrowest place on the way is the shortest row.
    node = np.where(y > 0, 0, 1)
    near = np.flatnonzero(np.abs(y) < room)
    node[near] = 2 + np.arange(len(near))
    wide = np.linalg.norm(ends[:, 0] - ends[:, 1], axis=1) * (1 + (ends[:, :, 1].mean(1) / 15) ** 2)
    links = coo_matrix((np.rint(20 * wide).astype(np.int32), (node[a], node[b])), shape=(2 + len(near),) * 2).tocsr()
    links = (links + links.T).tocsr().astype(np.int32)
    free = links - maximum_flow(links, 0, 1).flow
    free.eliminate_zeros()
    reached = np.zeros(2 + len(near), bool)
    reached[breadth_first_order(free, 0, return_predecessors=False)] = True
    return reached[node]


def cut(hide):
    """The three parts of the skin: {name: (its triangles, the piece that each of them lies in, its share of the pixels)}. hide
    holds the arrays of animal.Hide."""
    v, f, part, inside = hide["v"], hide["f"], hide["part"], hide["inside"]
    middle, normal = v[f].mean(1), surface.normals(v, f)[f].mean(1)
    crown, within = part[f].max(1) >= 0, inside[f].sum(1) > 1

    own, fin = ~crown & ~within, part[f].min(1) < -1
    label = np.zeros(len(f), int)
    label[own] = _left(v, f[own])
    below = (normal[:, 2] < 0) & (fins.edge(middle)[0] > AROUND_FIN)
    label[fin] = 2 + 2 * below[fin] + (middle[fin, 1] > 0)
    out = {"body": (f[own], label[own], np.ones(own.sum()))}

    arm = np.zeros(len(f), int)
    arm[crown] = _arm(hide, f[crown])
    # The strip just inside the rim, measured over the skin.
    links = edges(v, f)
    rim = dijkstra(links, indices=np.flatnonzero(~inside & (part >= 0)), min_only=True, limit=2 * AROUND_RIM)
    free = (hide["across"] > 1.02) & (hide["across"] < 1.98) & (rim < AROUND_RIM)
    outside = crown & (~within | free[f].all(1))
    out["outside"] = f[outside], arm[outside], np.ones(outside.sum())

    own = (crown | within) & ~outside
    behind = np.linalg.norm(middle[own] - skeleton.MOUTH, axis=1)
    label, tube = arm[own], np.where(crown[own], hide["far"][f[own]].mean(1), behind) < TUBE
    label[tube] += 8
    head, lips = ~crown[own], ~crown[own] & (behind < LIPS)
    label[head] = 16 + (middle[own][head, 1] > 0)
    label[lips] = 18
    out["inside"] = f[own], label, np.where(tube & ~lips, COARSE, 1.0)
    return out


def _sides(corners, rows):
    """The left and the right edge of a piece at these heights. corners are the corners of its triangles, three by three."""
    a, b = corners.reshape(-1, 3, 2), np.roll(corners.reshape(-1, 3, 2), -1, 1)
    p = np.concatenate([a + t * (b - a) for t in np.linspace(0, 1, 6)]).reshape(-1, 2)
    at = np.clip(np.searchsorted(rows, p[:, 1]), 1, len(rows) - 1)
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    for i in (at, at - 1):
        np.minimum.at(left, i, p[:, 0])
        np.maximum.at(right, i, p[:, 0])
    return left, right


def _turned(p, angle):
    out = p @ np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
    return out - out.min(0)


def side_by_side(uv, label, gap=0.003, tries=3000, seed=2):
    """Lay long tapering pieces side by side, head to tail, and one of them across their ends. They fill half as much again of
    the image as they would the way Blender packs them. The size of the pieces against each other stays the same."""
    rng, ways, tall = np.random.default_rng(seed), [], 0
    for name in np.unique(label):
        p = uv[label == name].reshape(-1, 2).astype(float)
        upright = min(np.linspace(0, np.pi, 180, endpoint=False), key=lambda a: np.ptp(_turned(p, a)[:, 0]))
        ways.append([_turned(p, upright + a + b) for b in (0, np.pi) for a in np.deg2rad((-6, -4, -2, 0, 2, 4, 6))])
        tall = max(tall, *(w[:, 1].max() for w in ways[-1]))
    rows, gap = np.linspace(0, tall, 500), gap * 1.3 * tall
    # Each of them may stand on the lower or on the upper edge.
    ways = [[w + (0, up) for w in piece for up in (0, tall - w[:, 1].max())] for piece in ways]
    sides = [[_sides(w, rows) for w in piece] for piece in ways]

    def row(order, way):
        """Where each piece stands when they are pushed together, and how wide they are in all."""
        end, at = np.zeros(len(rows)), []
        for i in order:
            left, right = sides[i][way[i]]
            at.append(max(np.max(end - left), -left.min()) + gap)
            end = np.maximum(end, right + at[-1])
        return end.max(), at

    best = np.inf, None
    for across in range(len(ways)):
        lying = min((_turned(w, np.pi / 2) for w in ways[across]), key=lambda w: w[:, 1].max())
        order = rng.permutation([i for i in range(len(ways)) if i != across])
        way, now = rng.integers(len(ways[0]), size=len(ways)), np.inf
        for t in range(tries):
            one, two = order.copy(), way.copy()
            i, j = rng.integers(len(one), size=2)
            if t % 2:
                one[i], one[j] = one[j], one[i]
            else:
                two[one[i]] = rng.integers(len(ways[0]))
            wide = row(one, two)[0]
            if wide < now * (1 + 0.01 * (1 - t / tries) * rng.random() ** 2):
                order, way, now = one, two, wide
            side = max(wide, tall + lying[:, 1].max() + 2 * gap) + gap
            if side < best[0]:
                best = side, (across, lying, one, two)
    side, (across, lying, order, way) = best
    out, names = np.empty_like(uv), np.unique(label)
    for i, x in zip(order, row(order, way)[1]):
        out[label == names[i]] = ((ways[i][way[i]] + (x, gap)) / side).reshape(-1, 3, 2)
    out[label == names[across]] = ((lying + (gap, tall + 2 * gap)) / side).reshape(-1, 3, 2)
    return out


def flat(v, f, label, share, margin=0.002, least=0.4):
    """UVs for the corners of the triangles f, and the piece each of them lies in at last."""
    used, corner = np.unique(f, return_inverse=True)
    corner = corner.reshape(-1, 3)
    label = atlas.tidy(corner, label, len(used), smallest=60, share=0.03)
    label = atlas.straighten(corner, label, len(used), rounds=6)
    label = atlas.tidy(corner, label, len(used), smallest=60, share=0.03)
    # All of a piece gets the same number of pixels to a millimeter.
    count = np.maximum(np.bincount(label), 1)
    density = (np.bincount(label, share) / count)[label]
    return atlas.unwrap(v[used] / 1000, corner, label, density=density, margin=margin, least=least), label


def pixels(v, f, uv, size):
    """How many mm of skin one pixel covers on each triangle."""
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
    d1, d2 = (uv[:, 1] - uv[:, 0]) * size, (uv[:, 2] - uv[:, 0]) * size
    skin = np.linalg.norm(np.cross(e1, e2), axis=1)
    return np.sqrt(skin / np.maximum(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]), 1e-9))
