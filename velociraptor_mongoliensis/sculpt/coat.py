"""The coat: single feathers in even rows over the body, the arms, and the shoulder where it hangs over the folded wing."""

from types import SimpleNamespace

import bpy  # noqa: F401  (mathutils comes with it)
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

import plumage
from adult import FOREARM, HAND, JOINTS, SPINE, number
from sculptkit import feathers, pattern, surface
from sculptkit.field import Field
from sculptkit.surface import step

#: Outlines of single sheets. Each row holds how far along the feather it lies, its half width and how many points it has.
#: The last row is the round end: how far each point reaches across and along. Barbs belong to the paint, not to the outline.
SHAPES = {
    "long": (((0.0, 0.20, 2), (0.30, 0.76, 3), (0.64, 1.0, 5)), (-0.91, -0.70, -0.37, 0.0, 0.37, 0.70, 0.91),
             (0.83, 0.925, 0.982, 1.0, 0.982, 0.925, 0.83)),
    "middle": (((0.0, 0.26, 2), (0.36, 0.84, 3), (0.68, 1.0, 3)), (-0.90, -0.68, -0.35, 0.0, 0.35, 0.68, 0.90),
               (0.84, 0.93, 0.984, 1.0, 0.984, 0.93, 0.84)),
    "short": (((0.0, 0.40, 2), (0.56, 1.0, 3)), (-0.84, -0.36, 0.36, 0.84), (0.83, 0.985, 0.985, 0.83)),
    "tiny": (((0.0, 0.60, 2), (0.52, 1.0, 2)), (-0.70, 0.0, 0.70), (0.86, 1.0, 0.86)),
    # Wing coverts are stiffer and blunter.
    "closed": (((0.0, 0.12, 2), (0.22, 0.66, 3), (0.48, 1.0, 5), (0.76, 1.0, 5)), (-0.94, -0.78, -0.44, 0.0, 0.44, 0.78, 0.94),
               (0.875, 0.945, 0.987, 1.0, 0.987, 0.945, 0.875)),
}  # fmt: skip


def outline(name):
    """A shape's points, as shares of the half width across and of the length along, and its triangles."""
    rows, across, reach = SHAPES[name]
    x, s, f, start = [], [], [], 0
    lines = [(np.linspace(-half, half, n), np.full(n, at)) for at, half, n in rows] + [
        (np.array(across), np.array(reach))
    ]
    for i, (a, b) in enumerate(lines):
        x.append(a), s.append(b)
        n = len(a)
        if i + 1 < len(lines):
            m, left, right = len(lines[i + 1][0]), 0, 0
            while left < n - 1 or right < m - 1:
                # Step along whichever row lags behind, so that the triangles stay even.
                if right < m - 1 and (left == n - 1 or (right + 0.5) / (m - 1) <= (left + 0.5) / (n - 1)):
                    f.append((start + left, start + n + right + 1, start + n + right))
                    right += 1
                else:
                    f.append((start + left, start + left + 1, start + n + right))
                    left += 1
        start += n
    return np.concatenate(x), np.concatenate(s), np.array(f)


def flat(way, normal):
    """Directions laid down on the skin."""
    way = way - (way * normal).sum(1, keepdims=True) * normal
    return way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)


def lay(
    field,
    root,
    along,
    length,
    width,
    lift,
    shape="middle",
    rng=None,
    arch=0.055,
    roll=3.5,
    stray=3.5,
    march=5,
    sink=1.0,
):
    """Lay single feathers over a field. root and along have one row for each feather, the rest one number or one for each.

    lift is how high the tip stands over the field, arch how high the shaft stands over the edges, as a share of the width.
    roll is how many degrees each feather leans over the one below it, toward the back, and stray how many it points its own
    way. sink is how deep its root is hidden, in lifts.
    Returns points (feathers, points of each, 3), one feather's faces, and across, along, length and width.
    """
    rng = rng or np.random.default_rng(0)
    x, s, f = outline(shape)
    count = len(root)
    length, width, lift = (np.broadcast_to(np.asarray(a, float), count) for a in (length, width, lift))
    length, width = length * rng.uniform(0.92, 1.08, count), width * rng.uniform(0.94, 1.06, count)
    own = rng.uniform(0.90, 1.10, count) * np.where(rng.random(count) < 0.015, 1.2, 1.0)  # A few are ruffled.
    normal = field.normal(root)
    t = flat(along, normal)
    angle = np.deg2rad(rng.normal(0, stray, count))[:, None]
    t = np.cos(angle) * t + np.sin(angle) * np.cross(normal, t)
    line, over, ways = [np.array(root, float)], [normal], [t]
    for _ in range(march):  # Walk each shaft along the skin.
        p = field.project(line[-1] + t * (length / march)[:, None], 0.0, rounds=2)
        normal = field.normal(p)
        t = flat(t, normal)
        line.append(p), over.append(normal), ways.append(t)
    line, over, ways = (np.stack(a, 1) for a in (line, over, ways))
    s = np.broadcast_to(s, (count, len(s)))
    at = s * march
    i = np.minimum(at.astype(int), march - 1)
    part, each = (at - i)[..., None], np.arange(count)[:, None]

    def between(a):
        return a[each, i] * (1 - part) + a[each, i + 1] * part

    place, up, forward = between(line), between(over), between(ways)
    up /= np.maximum(np.linalg.norm(up, axis=2, keepdims=True), 1e-9)
    left = np.cross(up, forward)
    p = place + left * (x[None, :] * width[:, None] / 2)[..., None]
    rise = (lift * own)[:, None] * (0.12 + 0.88 * s**0.9) + arch * width[:, None] * (1 - x**2) * step(s, 0, 0.5)
    rise += np.tan(np.deg2rad(roll)) * np.clip(3 * left[..., 2], -1, 1) * x * width[:, None] / 2 * step(s, 0, 0.5)
    rise = np.where(s < 1e-9, -sink * lift[:, None], np.maximum(rise, 0.1))
    p = field.project(p.reshape(-1, 3), rise.ravel(), rounds=3).reshape(p.shape)
    # A feather whose neighborhood folds too sharply is turned over. Drop it.
    a, b, c = (p[:, f[:, k]] for k in range(3))
    facing = np.einsum("nij,nij->ni", np.cross(b - a, c - a), up[:, f].mean(2))
    if np.mean(facing < 0) > 0.5:
        f = f[:, ::-1]
        facing = -facing
    good = np.mean(facing > 0, axis=1) > 0.80
    x = np.broadcast_to(x, s.shape)
    return SimpleNamespace(
        points=p[good],
        faces=f,
        across=x[good],
        along=s[good],
        length=length[good],
        width=width[good],
        root=np.asarray(root)[good],
    )


#: How far apart neighbors in a row stand, as a share of their width.
ROW = 0.60


def even(field, root, along, room, rounds=24):
    """Move roots until each has the room it asks for: rows some way behind each other, set like bricks, as feather tracts are.

    along(places) gives the way feathers point there, room(places) how far apart rows and neighbors in a row stand.
    """
    p = np.array(root, float)
    for turn in range(rounds):
        if turn % 6 == 0:
            near = cKDTree(p).query(p, k=15, workers=-1)[1][:, 1:]
            behind, beside = room(p)
            behind = 1.155 * behind  # In a hexagonal pattern the rows stand closer than the neighbors in them.
            way = along(p)
        normal = field.normal(p)
        t = flat(way, normal)
        b = np.cross(normal, t)
        gap = p[near] - p[:, None]
        a, c = np.einsum("nkj,nj->nk", gap, t) / behind[:, None], np.einsum("nkj,nj->nk", gap, b) / beside[:, None]
        far = np.hypot(a, c) + 1e-6
        push = np.maximum(1.4 - far, 0) ** 2 / far
        move = -0.32 * np.stack([(push * a).sum(1), (push * c).sum(1)], 1)
        move *= np.minimum(1, 0.35 / np.maximum(np.linalg.norm(move, axis=1), 1e-9))[:, None]
        p = field.project(p + (move[:, 0] * behind)[:, None] * t + (move[:, 1] * beside)[:, None] * b, 0.0, rounds=2)
    return p


def scattered(field, v, f, rng, density=1.0):
    """Where the feathers of the body stand: their roots and headings, with length, width and lift."""
    size, wish = plumage.growth(v)
    flow = feathers.flow(v, f, field.normal(v), wish, rounds=8, hold=0.35)

    def room(q):
        s = plumage.growth(q)[0]
        return s[:, 1], ROW * s[:, 2]

    p, _, _ = pattern.scatter(v, f, lambda q: np.sqrt(np.prod(room(q), axis=0) / density), rng)
    root = even(field, field.project(p, 0.0, rounds=3), lambda q: surface.nearest(v, q, flow), room)
    root = root[
        (rng.random(len(root)) > step(plumage.bare(root), 0.35, 0.95)) & (root[:, 0] > SPINE(SPINE.tail_tip)[0] + 4)
    ]
    size, _ = plumage.growth(root)
    return SimpleNamespace(
        root=root, along=surface.nearest(v, root, flow), length=size[:, 0], width=size[:, 2], lift=raised(size[:, 0])
    )


def raised(length):
    """How high the tip of a feather stands over the surface that the coat is laid on."""
    return np.clip(0.035 * length, 0.26, 2.4)


def laid(field, spots, rng, chosen=None):
    """Lay scattered feathers, the smaller ones with fewer triangles."""
    out = []
    chosen = np.ones(len(spots.root), bool) if chosen is None else chosen
    for shape, low, high in (("long", 26, 1e9), ("middle", 11, 26), ("short", 5.5, 11), ("tiny", 0, 5.5)):
        use = chosen & (spots.length >= low) & (spots.length < high)
        if use.any():
            out.append(
                lay(
                    field,
                    spots.root[use],
                    spots.along[use],
                    spots.length[use],
                    spots.width[use],
                    spots.lift[use],
                    shape,
                    rng,
                )
            )
    return out


def flipped(kind):
    """The same feathers on the other side of the body."""
    turned = SimpleNamespace(**vars(kind))
    turned.points, turned.root, turned.faces = kind.points * (1, -1, 1), kind.root * (1, -1, 1), kind.faces[:, ::-1]
    return turned


def open_(kinds, v, normal, reach=14.0):
    """Which places on the surface no feather covers, looking straight out from it."""
    points, faces, _ = feathers.merged([(k.points, k.faces) for k in kinds])
    tree = BVHTree.FromPolygons(points.tolist(), faces.tolist())
    return np.array(
        [tree.ray_cast(a, b, reach)[0] is None for a, b in zip((v - 0.5 * normal).tolist(), normal.tolist())]
    )


def filled(field, v, f, flow, length, width, kinds, chosen, rng, rounds=4):
    """Add feathers wherever the skin still shows. chosen marks the vertices that the coat has to cover."""
    kinds = list(kinds)
    # Look between the vertices too: at the middle of every triangle and of its sides.
    f = f[chosen[f].all(1)]
    sides = np.unique(np.sort(np.vstack([f[:, :2], f[:, 1:], f[:, ::2]]), axis=1), axis=0)
    v, flow, length, width = (
        np.concatenate([a[chosen], a[f].mean(1), a[sides].mean(1)]) for a in (v, flow, length, width)
    )
    normal = field.normal(v)
    for _ in range(rounds):
        gaps = np.flatnonzero(open_(kinds, v, normal))
        if not len(gaps):
            break
        # One feather for each gap: take the vertices in random order and drop those close to one already taken.
        order, taken = rng.permutation(gaps), []
        near, free = cKDTree(v[order]), np.ones(len(gaps), bool)
        for i, k in enumerate(order):
            if free[i]:
                taken.append(k)
                free[near.query_ball_point(v[k], 0.45 * width[k])] = False
        taken = np.array(taken)
        reach = 0.9 * length[taken]
        root = field.project(v[taken] - flow[taken] * (0.60 * reach)[:, None], 0.0, rounds=4)
        kinds += laid(
            field,
            SimpleNamespace(root=root, along=flow[taken], length=reach, width=width[taken], lift=0.8 * raised(reach)),
            rng,
        )
    return kinds


def mantle(body, wing, spacing=3.0):
    """The side of the body with the folded wing on it, melted together for the shoulder's feathers to lie on."""
    low, high = np.array([-70.0, 20.0, 230.0]), np.array([345.0, 146.0, 560.0])
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    both_ = Field(grain=1.6)
    both_.sheet(wing, 9.0, blend=4, side=1)
    p = q.reshape(-1, 3)
    d = np.minimum(body(p), both_(p)).reshape(q.shape[:3])
    out = Field(grain=1.6)
    out.volume(gaussian_filter(d, 9 / spacing) - 1.5, low, spacing, blend=1, side=1)
    return out


def body_coat(field, v, f, press, cover, rng):
    """The coat of everything but the forearms. The feathers of the shoulder hang over the folded wing.

    press pushes the feathers in that lie under the wing, and cover is the surface of the wing.
    """
    spots = scattered(field, v, f, rng)
    hanging = _hanging(spots.root)
    kinds = laid(field, spots, rng, ~hanging)
    size, wish = plumage.growth(v)
    flow = feathers.flow(v, f, field.normal(v), wish, rounds=8, hold=0.35)
    kinds = filled(
        field,
        v,
        f,
        flow,
        size[:, 0],
        size[:, 2],
        kinds,
        (plumage.bare(v) < 0.02) & (size[:, 0] > 5) & ~_hanging(v, 14),
        rng,
    )
    kinds = press(kinds)
    over = mantle(field, cover)
    for side in (1, -1):
        use = hanging & (spots.root[:, 1] * side > 0)
        turned = SimpleNamespace(
            **{k: a[use] * (1, side, 1) if a.ndim == 2 else a[use] for k, a in vars(spots).items()}
        )
        turned.root = over.project(turned.root, 0.0, rounds=6)
        turned.lift = 0.8 * turned.lift
        turned.length = turned.length * np.interp(
            turned.root[:, 2], [380, 450], [0.74, 1.0]
        )  # Shorter where the elbow folds.
        kinds += [k if side == 1 else flipped(k) for k in laid(over, turned, rng)]
    return kinds


def _hanging(p, margin=0.0):
    """The feathers of the shoulder and flank that hang over the folded elbow and the upper edge of the wing."""
    x, y, z = np.asarray(p).T
    elbow = JOINTS["elbow"]
    return (
        (np.abs(y) > 40)
        & (z > elbow[2] + 4 + 0.30 * np.abs(x - elbow[0] - 10) + margin)
        & (z < 500)
        & (x > 70 + margin)
        & (x < 310 - margin)
    )


def wrapped(arm, cover, spacing=2.5):
    """The outside of the arm with the wing's larger coverts on it, melted together for the small coverts to lie on. Left side."""
    low, high = np.array([60.0, 50.0, 140.0]), np.array([335.0, 140.0, 455.0])
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    lid = Field(grain=1.2)
    lid.sheet(cover - (0, 4.8, 0), 14.0, blend=2, side=1)
    p = q.reshape(-1, 3)
    d = np.minimum(arm(p), lid(p)).reshape(q.shape[:3])
    out = Field(grain=1.2)
    out.volume(gaussian_filter(d, 4 / spacing) - 0.5, low, spacing, blend=1, side=1)
    return out, low, high


def depth(p):
    """How far behind the front edge of the folded arm places lie, and how far along the hand from the wrist."""
    along, out = (p - HAND.origin) @ HAND.along, (p - HAND.origin) @ HAND.front
    lower = np.interp(FOREARM.share(p), [0, 1], [22, 15.5]) - (p - FOREARM.a) @ FOREARM.front
    hand = np.interp(along, [-4, 20, 56, 92, 112], [15.5, 17.5, 13, 9.5, 6.5]) - out
    return np.minimum(lower, hand), along


def arm_coat(arm, cover, rng, density=1.1):
    """The small feathers of the forearm and the hand, up to the last joints of the fingers, less far on the palm. Left side.

    On the outside they are the small coverts of the wing: tiny along the front edge, and longer from row to row behind it.
    """
    field, low, high = wrapped(arm, cover)
    v, f = surface.largest(*surface.extract(field, low + 4, high - 4, 3.0))
    normal = field.normal(v)
    outside = step(normal[:, 1], -0.35, 0.25)
    back, along = depth(v)
    # Everything points almost straight back, on the hand a little down.
    inner = np.interp(along, [-10, 25], [188, 204])
    outer = np.where(along < 0, np.interp(FOREARM.share(v), [0, 1], [174, 187]), np.interp(along, [0, 118], [190, 207]))
    heading = np.deg2rad(outside * outer + (1 - outside) * inner)
    wish = np.column_stack([np.cos(heading), np.zeros(len(v)), np.sin(heading)])
    flow = feathers.flow(v, f, normal, wish, rounds=6, hold=0.4)
    taper = np.interp(along, [0, 60, 98, 112], [1.0, 0.80, 0.55, 0.30])
    longer = np.interp(back, [0, 5, 24], [11, 14, 36]) * taper
    shorter = np.interp(along, [-90, 0, 60, 98, 112], [30, 23, 16, 11, 5]) * np.interp(back, [0, 12], [0.55, 1])
    length = np.maximum(outside * longer + (1 - outside) * shorter, 4.0)

    def room(q):
        reach = surface.nearest(v, q, length)
        return 0.38 * reach, ROW * 0.31 * reach

    def grown(q, normal, margin=0.0):
        """Where they grow: all around the arm, but on the outside only in front of the roots of the larger coverts."""
        back, along = depth(q)
        last = np.interp(along, [-10, 0, 118], [24, 23, 11]) - margin
        inside = normal[:, 1] < 0.1
        return (arm(q) < 5.0) & (along < np.where(inside, 95, 112) - 2 * margin) & (inside | (back < last))

    use = grown(v, normal, -8.0)
    index = np.full(len(v), -1)
    part = f[use[f].all(1)]
    kept = np.unique(part)
    index[kept] = np.arange(len(kept))
    p, _, _ = pattern.scatter(v[kept], index[part], lambda q: np.sqrt(np.prod(room(q), axis=0) / density), rng)
    root = even(field, field.project(p, 0.0, rounds=3), lambda q: surface.nearest(v, q, flow), room)
    root = root[grown(root, field.normal(root))]
    reach = surface.nearest(v, root, length)
    spots = SimpleNamespace(
        root=root, along=surface.nearest(v, root, flow), length=reach, width=0.31 * reach, lift=0.048 * reach
    )
    out = field.normal(root)[:, 1] > 0.1
    kinds = laid(field, spots, rng, out)
    spots.root = arm.project(root, 0.0, rounds=4)
    kinds += laid(arm, spots, rng, ~out)
    # The feathers part where the wrist points forward. A few that hang down over it close the star that is left.
    down = flat(np.broadcast_to([-0.25, 0.30, -1.0], v.shape), normal)
    front = v[:, 0] > v[:, 0].max() - 16
    flow, length = np.where(front[:, None], down, flow), np.where(front, 0.9, 1.0) * length
    use = grown(v, normal, 5.0)
    kinds = filled(field, v, f, flow, length, 0.36 * length, kinds, use & (normal[:, 1] > 0.0), rng)
    return filled(
        arm, arm.project(v, 0.0, rounds=4), f, flow, length, 0.36 * length, kinds, use & (normal[:, 1] < 0.3), rng
    )


def fringe(kind, loose, rng):
    """Barbs that stick out over the round end of loose feathers one by one, so that the end is soft and not a hard edge.

    loose has one number for each feather. Each barb is one thin triangle that leaves the vane like the barbs in it do and
    lies down on the coat. Returns vertices, triangles, each vertex's feather, and its place across and along that feather.
    """
    single = number("barbs", "single")
    most = single["most"] * loose * np.interp(kind.length, [3, 12, 30], [0.45, 0.7, 1.0])
    count = np.floor(most + rng.random(len(most))).astype(int)
    of = np.repeat(np.arange(len(count)), count)
    n = len(of)
    x, s = kind.across[0], kind.along[0]
    # A smooth surface through the points of each feather gives the place of its edge and its slopes there.
    fit = np.linalg.pinv(np.column_stack([np.ones_like(x), x, s, x * s, x * x, s * s])) @ kind.points
    start = s[np.isclose(np.abs(x), 1)].max()  # Where the round end begins.
    turn = np.deg2rad(rng.uniform(-82, 82, n))
    u, t = 0.93 * np.sin(turn), start + 0.94 * (1 - start) * np.cos(turn)
    c = fit[of]

    def at(*row):
        return np.einsum("nk,nkj->nj", np.column_stack(np.broadcast_arrays(*row, np.zeros(n))[:-1]), c)

    edge = at(np.ones(n), u, t, u * t, u * u, t * t)
    half, length = kind.width[of, None] / 2, kind.length[of, None]
    side = at(np.zeros(n), np.ones(n), np.zeros(n), t, 2 * u, np.zeros(n)) / half
    ahead = at(np.zeros(n), np.zeros(n), np.ones(n), u, np.zeros(n), 2 * t) / length
    side, ahead = (a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9) for a in (side, ahead))
    up = np.cross(ahead, side)
    a, b, d = (kind.points[of][:, kind.faces[:, i]] for i in range(3))
    face = np.cross(b - a, d - a).sum(1)
    up *= np.sign((up * face).sum(1))[:, None]
    lean = 0.62 * turn + rng.normal(0, 0.14, n)
    out = np.sin(lean)[:, None] * side + np.cos(lean)[:, None] * ahead
    reach = np.minimum(single["length"] * length[:, 0], single["longest"]) * rng.uniform(0.55, 1.25, n)
    wide = np.minimum(single["width"], 0.09 * kind.width[of] + 0.12) * rng.uniform(0.7, 1.2, n)
    across = np.cross(up, out) * wide[:, None] / 2
    # Its root lies under the vane, so that only what sticks out can be seen.
    inside, beyond = 0.24 * reach[:, None], 0.76 * reach[:, None]
    root = edge - inside * out - (0.15 + 0.015 * kind.width[of, None]) * up
    tip = edge + beyond * out + (rng.normal(-0.02, 0.05, n) * beyond[:, 0])[:, None] * up
    v = np.stack([root - across, root + across, tip], 1)
    turned = (np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) * up).sum(1) < 0
    f = np.arange(3 * n).reshape(-1, 3)
    f[turned] = f[turned][:, ::-1]
    du, dt = inside[:, 0] * np.sin(lean) / half[:, 0], inside[:, 0] * np.cos(lean) / length[:, 0]
    place = [np.column_stack([u - du, u - du, u]).ravel(), np.column_stack([t - dt, t - dt, t]).ravel()]
    return v.reshape(-1, 3), f, np.repeat(of, 3), *place


def fringes(kinds, loose, rng):
    """The single barbs of all kinds of feathers as one mesh. loose has one number for each feather, in the order of the kinds."""
    out, first, start = [], 0, 0
    for kind in kinds:
        n = len(kind.root)
        v, f, of, across, along = fringe(kind, loose[first : first + n], rng)
        out.append((v, f + start, of + first, across, along))
        first, start = first + n, start + len(v)
    v, f, owner, across, along = (np.concatenate(part) for part in zip(*out))
    return SimpleNamespace(v=v, f=f, owner=owner, across=across, along=along)
