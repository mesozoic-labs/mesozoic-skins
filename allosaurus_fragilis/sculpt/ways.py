"""Which way the wrinkles of the skin run, and how close together and how deep they are.

Each region of adult.json has a word for it. Here every word becomes a direction at each place of the skin, and the
directions of neighboring regions run into each other. Round the eye and the ear the lines part as water does round a
pillar. Long scales lie along the same lines.
"""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components, minimum_spanning_tree
from scipy.spatial import cKDTree

import regions
from adult import SPEC, head_frame, joint
from sculptkit import creases, surface
from sculptkit.pattern import noise
from sculptkit.surface import step

#: Wrinkles are drawn in these distances in mm. Each region takes the one that is nearest to its own.
SPACINGS = (4.5, 7.5, 12.0, 18.0)
#: The lines wander to both sides of their course: over how many mm, and by about how many degrees.
WANDER = ((85.0, 13.0), (26.0, 9.0))
#: Slopes in the side view in degrees, counted from straight up toward the tail: of wrinkles that run down and back, and
#: of steep ones that lean back at the top.
SLANT, STEEP = -42.0, 16.0


def units(v):
    """Each row of v with a length of 1."""
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _axes(q):
    """The direction of the body, of the head or of a limb at each place."""
    x, low, high = np.array(SPEC["stations"]["rows"], float)[:, :3].T
    slope = np.interp(q.x, x, np.gradient((low + high) / 2, x))
    axis = np.column_stack([1 + 0 * slope, 0 * slope, slope])
    head = step(q.head[:, 0], -90, 10)[:, None]
    axis = axis * (1 - head) + head * head_frame().turn(np.array((1.0, 0, 0)))
    leg, arm = regions.limbs(q)
    bones = (("hip", "knee"), ("knee", "ankle"), ("ankle", "toes")), (("shoulder", "elbow"), ("elbow", "wrist"))
    for own, chain in zip((leg, arm), bones):
        a, b = (np.array([joint(pair[k]) for pair in chain]) for k in (0, 1))
        way = units(b - a)[surface.from_segments(q.p, a, b)[0].argmin(1)]
        axis[own > 0.5] = way[own > 0.5]
    return units(axis)


def _words(q):
    """The direction at each place for every word of adult.json, for the left side."""
    axis, up = _axes(q), np.zeros_like(q.p) + (0, 0, 1.0)
    frame, one, ear = head_frame(), regions.eye(), np.array(SPEC["ear"]["center"], float)

    def leaning(degrees):
        a = np.deg2rad(degrees)
        return np.zeros_like(q.p) + (-np.sin(a), 0, np.cos(a))

    corner = one.place(one.opening[0] / 2, 0.0, 0.0)
    return {
        "along": axis,
        "across": np.cross(axis, q.n),
        "upright": np.zeros_like(up) + frame.turn(np.array((-0.16, 0, 1.0))),
        "steep": leaning(STEEP),
        "down and back": leaning(SLANT),
        "from the eye": frame.turn(q.head - corner),
        "round the eye": np.cross(frame.turn(one.out), q.p - frame(one.center)),
        "round the ear": np.cross((0, 1.0, 0), q.p - frame(ear)),
    }


def _agreed(way, f):
    """The same lines with signs that agree from each vertex to the next, as far as lines without a beginning allow it.
    They spread from one vertex to the others, always first where the lines run most alike."""
    count = len(way)
    a, b = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1), axis=0).T
    turned = 1.001 - np.abs((way[a] * way[b]).sum(1))
    tree = minimum_spanning_tree(coo_matrix((turned, (a, b)), shape=(count, count)).tocsr())
    _, piece = connected_components(tree, directed=False)
    sign = np.ones(count)
    for first in np.unique(piece, return_index=True)[1]:
        order, before = breadth_first_order(tree, first, directed=False)
        later = order[1:]
        same = np.sign((way[later] * way[before[later]]).sum(1) + 1e-12)
        for i, j, s in zip(later.tolist(), before[later].tolist(), same.tolist()):
            sign[i] = sign[j] * s
    return way * sign[:, None]


def lines(q, share, f):
    """The direction of the wrinkles at each vertex of the skin, on its own side of the animal."""
    words, graph = _words(q), surface.neighbors(f, len(q.p))
    mirror = np.column_stack([1 + 0 * q.side, q.side, 1 + 0 * q.side])
    total = np.zeros((len(q.p), 9))
    for name, row in regions.TABLE.items():
        if "wrinkles" not in row:
            continue
        way = words[row["wrinkles"]["way"]]
        way = units(way - (way * q.n).sum(1, keepdims=True) * q.n) * mirror
        weight = share[:, regions.NAMES.index(name)]
        # A line has no beginning and no end. So lines are added up as squares, which do not know their sign.
        total += weight[:, None] * (way[:, :, None] * way[:, None]).reshape(-1, 9)
    for _ in range(36):
        total = 0.5 * total + 0.5 * (graph @ total)
    way = np.linalg.eigh(total.reshape(-1, 3, 3))[1][:, :, -1]
    way = _round(way * mirror, q) * mirror
    normal = q.n * mirror
    way = units(way - (way * normal).sum(1, keepdims=True) * normal)
    turn = sum(np.deg2rad(most) * 2 * noise(q.there, size, 2, 41 + k) for k, (size, most) in enumerate(WANDER))
    turn = (turn * (0.25 + 0.75 * step(np.minimum(q.lid, 15 * q.ear), 14, 45)))[:, None]
    return _agreed(np.cos(turn) * way + np.sin(turn) * np.cross(normal, way), f)


def _round(way, q):
    """Let the lines part round the left eye and the ear behind it."""
    frame, one, c = head_frame(), regions.eye(), SPEC["ear"]
    eye = frame(one.center), frame.turn(one.ahead), frame.turn(one.up), np.array(one.opening) / 2 + (4, 5), 2.4
    ear = frame(np.array(c["center"], float)), frame.turn(np.array((1.0, 0, 0))), frame.turn(np.array((0, 0, 1.0)))
    for middle, ahead, up, half, reach in (eye, (*ear, np.array((c["width"], c["height"])) / 2 + 2, 2.2)):
        offset = np.column_stack([(q.p - middle) @ ahead, (q.p - middle) @ up])
        far = np.hypot(*(offset / half).T)
        use = np.flatnonzero((far < 1.5 * reach) & (np.linalg.norm(q.p - middle, axis=1) < 110))
        stream = np.column_stack([way[use] @ ahead, way[use] @ up])
        stream *= np.sign(stream[:, :1] + 1e-9)
        flow = creases.past(offset[use], half, units(stream + (0.25, 0)))
        flow = flow[:, :1] * ahead + flow[:, 1:] * up
        near = (1 - step(far[use], 0.55 * reach, 1.5 * reach))[:, None]
        old = way[use] * np.sign((way[use] * flow).sum(1, keepdims=True) + 1e-9)
        way[use] = old + near * (flow - old)
    return way


def agreement(p, way, reach):
    """From 0 to 1 how well the lines agree with those within reach of each place. Where they run against each other, as
    in the cleft between two toes, a wrinkle would end as if it was cut."""
    near = cKDTree(p).query(p, k=24, distance_upper_bound=reach, workers=2)[1]
    total = np.vstack([way, np.zeros(3)])[near].sum(1)
    return np.linalg.norm(total, axis=1) / (near < len(p)).sum(1)


def strengths(share, agreed):
    """How deep wrinkles of each distance in SPACINGS are at every place, in mm. agreed comes from agreement()."""
    out = np.zeros((len(share), len(SPACINGS)), np.float32)
    for name, row in regions.TABLE.items():
        if c := row.get("wrinkles"):
            nearest = np.abs(np.log(np.array(SPACINGS) / c["apart"])).argmin()
            out[:, nearest] += c["deep"] * share[:, regions.NAMES.index(name)]
    return out * step(agreed, 0.55, 0.9)[:, None]
