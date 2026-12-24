"""The coat: single feathers in rows over the body, the arms, and the shoulder where it hangs over the folded wing."""

from types import SimpleNamespace

import bpy  # noqa: F401  (mathutils comes with it)
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

import head
import layers
import plumage
from adult import FOREARM, HAND, HEAD, JOINTS, SPINE, number
from sculptkit import feathers, pattern, surface
from sculptkit.field import Field
from sculptkit.surface import step

#: Outlines of single sheets. Each row holds how far along the feather it lies, its half width and how many points it
#: has. Then its end, smooth for a small or stiff feather: how far each point reaches across and along. The small ones
#: of face and legs are pointed, or they would look like scales. The end of a larger one splits into clumps of barbs,
#: and the number says into how many.
SHAPES = {
    "long": (((0.0, 0.20, 2), (0.30, 0.76, 3), (0.64, 1.0, 5)), 4),
    "middle": (((0.0, 0.24, 2), (0.36, 0.84, 3), (0.68, 1.0, 3)), 3),
    "short": (((0.0, 0.22, 2), (0.44, 1.0, 3)), ((-0.66, -0.17, 0.17, 0.66), (0.75, 0.99, 0.99, 0.75))),
    "tiny": (((0.0, 0.30, 2), (0.38, 1.0, 2)), ((-0.42, 0.0, 0.42), (0.79, 1.0, 0.79))),
    # The coverts of wing and tail are stiffer and blunter, and closed.
    "covert": (((0.0, 0.20, 2), (0.36, 0.84, 3), (0.68, 1.0, 3)),
               ((-0.90, -0.68, -0.35, 0.0, 0.35, 0.68, 0.90), (0.84, 0.93, 0.984, 1.0, 0.984, 0.93, 0.84))),
    "closed": (((0.0, 0.12, 2), (0.22, 0.66, 3), (0.48, 1.0, 5), (0.76, 1.0, 5)),
               ((-0.975, -0.90, -0.75, -0.53, -0.27, 0.0, 0.27, 0.53, 0.75, 0.90, 0.975),
                (0.83, 0.893, 0.945, 0.98, 0.996, 1.0, 0.996, 0.98, 0.945, 0.893, 0.83))),
}  # fmt: skip


def strips(sizes):
    """Triangles between rows of points, from the root of a feather to its end. sizes counts the points of each row."""
    f, start = [], 0
    for n, m in zip(sizes, sizes[1:]):
        left, right = 0, 0
        while left < n - 1 or right < m - 1:
            # Step along whichever row lags behind, so that the triangles stay even.
            if right < m - 1 and (left == n - 1 or (right + 0.5) / (m - 1) <= (left + 0.5) / (n - 1)):
                f.append((start + left, start + n + right + 1, start + n + right))
                right += 1
            else:
                f.append((start + left, start + left + 1, start + n + right))
                left += 1
        start += n
    return np.array(f)


def woven(x, y, first, n, m):
    """Triangles between a row of n points and the m points of a frayed end behind it, so that none is turned over.

    x and y hold the points of many feathers, one feather in each row, and first says where the row begins. All share
    the triangles that fit them best: of all ways to step along the two rows the one with the evenest triangles.
    """

    def cost(*corners):
        (ax, ay), (bx, by), (cx, cy) = ((x[:, i], y[:, i]) for i in corners)
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        sides = (bx - ax) ** 2 + (by - ay) ** 2 + (cx - bx) ** 2 + (cy - by) ** 2 + (ax - cx) ** 2 + (ay - cy) ** 2
        even = 2 * 3**0.5 * area / np.maximum(sides, 1e-9)
        return np.mean(1 - even + 20 * (even < 0.01))

    low, end = first, first + n
    best, came = {(0, 0): 0.0}, {}
    for i in range(n):
        for k in range(m):
            for before, corners in (
                ((i - 1, k), (low + i - 1, low + i, end + k)),
                ((i, k - 1), (low + i, end + k, end + k - 1)),
            ):
                if before in best:
                    total = best[before] + cost(*corners)
                    if total < best.get((i, k), np.inf):
                        best[i, k], came[i, k] = total, (before, corners)
    at, out = (n - 1, m - 1), []
    while at in came:
        at, corners = came[at]
        out.append(corners)
    return np.array(out[::-1])


def outline(name):
    """A smooth shape's points, as shares of the half width across and of the length along, and its triangles."""
    rows, (across, reach) = SHAPES[name]
    x = [np.linspace(-half, half, n) for _, half, n in rows] + [np.array(across)]
    s = [np.full(n, at) for at, _, n in rows] + [np.array(reach)]
    return np.concatenate(x), np.concatenate(s), strips([len(a) for a in x])


def frayed(name, length, width, loose, rng):
    """The outlines of larger feathers, no two alike. Their round ends part into unequal clumps of barbs.

    Between two clumps a narrow notch runs inward, the way barbs leave the shaft. loose says how frayed each feather is.
    Returns places across and along, one row for each feather, the triangles, and which points lie on the clumps' ends.
    """
    rows, clumps = SHAPES[name]
    count, start = len(length), rows[-1][0]
    wide = 132 / clumps  # Degrees of the round end that one clump takes, as seen from its middle.
    part = -66 + wide * (np.arange(1, clumps) + rng.uniform(-0.30, 0.30, (count, clumps - 1)))
    side = np.full((count, 1), 66.0)
    edge = np.hstack([-side, part, side])
    gap = np.hstack([0 * side, np.rad2deg(rng.uniform(0.04, 0.095, part.shape)), 0 * side])
    ragged = (0.05 + 0.13 * loose)[:, None]
    reach = 1 - ragged * rng.random((count, clumps)) ** 1.3
    reach /= reach.max(1, keepdims=True)
    deep = rng.uniform(0.1, 1.0, part.shape) * np.minimum(1.2 + 3.0 * loose, 0.08 * length)[:, None]

    def rim(degrees, far):
        turn = np.deg2rad(degrees)
        across = np.sign(turn) * np.abs(np.sin(turn)) ** 0.88 * (0.45 + 0.55 * far)
        return across, start + (1 - start) * far * np.cos(turn) ** 0.88

    x, s, ends = [], [], []
    for i in range(clumps):
        a, b = edge[:, i] + gap[:, i], edge[:, i + 1] - gap[:, i + 1]
        middle = a + (b - a) * rng.uniform(0.35, 0.65, count)
        corner = 1 - ragged[:, 0] * rng.uniform(0.15, 0.5, (2, count))
        for degrees, far in ((a, corner[0]), (middle, 1.0), (b, corner[1])):
            across, along = rim(degrees, reach[:, i] * far)
            ends.append(len(x)), x.append(across), s.append(along)
        if i + 1 < clumps:
            # Toward the middle of the last row, as barbs leave the shaft. So no notch can turn a triangle over.
            across, along = rim(edge[:, i + 1], np.minimum(reach[:, i], reach[:, i + 1]) * 0.985)
            inward = np.stack([-across * width / 2, (start - along) * length])
            inward *= deep[:, i] / np.linalg.norm(inward, axis=0)
            x.append(across + inward[0] / (width / 2)), s.append(along + inward[1] / length)
    sizes = [n for *_, n in rows]
    across = np.concatenate([np.linspace(-half, half, n) for _, half, n in rows])
    along = np.repeat([r[0] for r in rows], sizes)
    x, s = (np.hstack([np.broadcast_to(a, (count, len(a))), np.stack(b, 1)]) for a, b in ((across, x), (along, s)))
    half, first = (width / 2)[:, None], sum(sizes[:-1])
    last = woven(x * half, s * length[:, None], first, sizes[-1], 4 * clumps - 1)
    return x, s, np.vstack([strips(sizes), last]), sum(sizes) + np.array(ends)


def tufts(length, width, rng, part=11.0, threads=5):
    """Tufts of single threads, laid out like the outlines of feathers. A thread is one thin triangle.

    Each starts at its own place on the skin and points a little its own way, by about part degrees, or they would stand
    there like crowns. Returns places across and along, the triangles, and how far up its own thread each point lies.
    """
    count, thin = len(length), (0.25 + 0.013 * length)[:, None]
    turn = np.deg2rad(rng.normal(0, part, (count, threads)))
    reach, start = rng.uniform(0.5, 1.0, (count, threads)), rng.uniform(-0.6, 0.2, (count, threads))
    at = (np.linspace(-0.7, 0.7, threads) + rng.uniform(-0.2, 0.2, (count, threads))) * width[:, None]
    tip = at + np.tan(turn) * reach * length[:, None]
    x = np.stack([at - thin / 2, at + thin / 2, tip], 2).reshape(count, -1) / (width[:, None] / 2)
    s = np.stack([start, start, start + reach], 2).reshape(count, -1)
    return x, s, np.arange(3 * threads).reshape(-1, 3), np.stack([0 * reach, 0 * reach, reach], 2).reshape(count, -1)


def flat(way, normal):
    """Directions laid down on the skin."""
    way = way - (way * normal).sum(1, keepdims=True) * normal
    return way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)


def folded(points, faces):
    """The sharpest angle in degrees between two neighboring triangles of each feather, without those at its root."""
    a, b, c = (points[:, faces[:, k]] for k in range(3))
    normal = np.cross(b - a, c - a)
    normal /= np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-9)
    shared = (faces[:, None, :, None] == faces[None, :, None]).any(3).sum(2) == 2
    shared &= (faces.min(1) > 1)[:, None] & (faces.min(1) > 1)
    i, j = np.nonzero(np.triu(shared))
    least = np.einsum("nij,nij->ni", normal[:, i], normal[:, j]).min(1, initial=1.0)
    return np.rad2deg(np.arccos(np.clip(least, -1, 1)))


def lay(field, root, along, length, width, lift, shape="middle", rng=None, loose=0.5, wild=1.0, arch=0.055, roll=3.5,
        sink=1.0, deep=0.0, part=11.0, march=5):  # fmt: skip
    """Lay single feathers over a field. root and along have a row for each feather, the rest one number or one each.

    lift is how high the tip stands over the field, arch how high the shaft stands over the edges, as a share of the
    width. roll is how many degrees each feather leans over the one below it, toward the back. sink is how deep its root
    is hidden, in lifts, and deep the least of it in millimeters. loose says how frayed its end is, and wild how much
    neighbors differ: each points a little its own way, and tufts of them drift together. part is how many degrees the
    threads of a tuft part. Returns points (feathers, points of each, 3), one feather's faces, and across, along, length
    and width.
    """
    rng = rng or np.random.default_rng(0)
    count = len(root)
    length, width, lift, loose, wild, deep = (
        np.broadcast_to(np.asarray(a, float), count) for a in (length, width, lift, loose, wild, deep)
    )
    length = length * (1 + rng.uniform(-0.17, 0.17, count) * wild)
    width = width * (1 + rng.uniform(-0.17, 0.17, count) * wild)
    own = 1 + rng.uniform(-0.25, 0.25, count) * wild
    own *= np.where(rng.random(count) < 0.045 * wild, 1.8, 1.0) * (1 + 0.5 * wild * pattern.noise(root, 38, 1, 57))
    rim = high = None
    if shape == "tuft":
        x, s, f, high = tufts(length, width, rng, part)
        arch = roll = 0.0
    elif isinstance(SHAPES[shape][1], int):
        x, s, f, rim = frayed(shape, length, width, loose, rng)
    else:
        x, s, f = outline(shape)
        x, s = np.broadcast_to(x, (count, len(x))), np.broadcast_to(s, (count, len(s)))
    high = s if high is None else high
    normal = field.normal(root)
    t = flat(along, normal)
    angle = rng.normal(0, 1, count) * (2.5 + 3.5 * wild) + 22 * wild * pattern.noise(root, 45, 1, 31)
    angle = np.deg2rad(angle)[:, None]
    t = np.cos(angle) * t + np.sin(angle) * np.cross(normal, t)
    line, over, ways = [np.array(root, float)], [normal], [t]
    for _ in range(march):  # Walk each shaft along the skin.
        p = field.project(line[-1] + t * (length / march)[:, None], 0.0, rounds=2)
        normal = field.normal(p)
        t = flat(t, normal)
        line.append(p), over.append(normal), ways.append(t)
    line, over, ways = (np.stack(a, 1) for a in (line, over, ways))
    at = s * march
    i = np.clip(at.astype(int), 0, march - 1)
    part, each = (at - i)[..., None], np.arange(count)[:, None]

    def between(a):
        return a[each, i] * (1 - part) + a[each, i + 1] * part

    place, up, forward = between(line), between(over), between(ways)
    up /= np.maximum(np.linalg.norm(up, axis=2, keepdims=True), 1e-9)
    left = np.cross(up, forward)
    level = place + left * (x * width[:, None] / 2)[..., None]
    # What one feather stands higher or lower than the next shows only toward its tip, and its root stays hidden.
    rise = lift[:, None] * (0.12 + 0.88 * high**0.9 + (own[:, None] - 1) * high**2.5)
    # Toward its end the feather is flat across, or the clumps of barbs there would stand like folds in paper.
    rise += arch * width[:, None] * (1 - x**2) * step(high, 0, 0.5) * (1 - 0.85 * step(high, 0.55, 0.95))
    rise += np.tan(np.deg2rad(roll)) * np.clip(3 * left[..., 2], -1, 1) * x * width[:, None] / 2 * step(high, 0, 0.5)
    rise = np.where(high < 1e-9, -np.maximum(sink * lift, deep)[:, None], np.maximum(rise, 0.1))
    p = field.project(level.reshape(-1, 3), rise.ravel(), rounds=3).reshape(level.shape)
    if shape in ("tiny", "short"):
        # Over a sharp edge a sheet that clings to the skin would fold. A feather is stiff across: there it stays flat.
        stiff = folded(p, f) > 40
        p[stiff] = (level + rise[..., None] * up)[stiff]
    # A feather whose neighborhood folds too sharply is turned over. Drop it.
    a, b, c = (p[:, f[:, k]] for k in range(3))
    facing = np.einsum("nij,nij->ni", np.cross(b - a, c - a), up[:, f].mean(2))
    if np.mean(facing < 0) > 0.5:
        f = f[:, ::-1]
        facing = -facing
    good = np.mean(facing > 0, axis=1) > 0.80
    return SimpleNamespace(
        points=p[good],
        faces=f,
        rim=rim,
        across=np.clip(x[good], -1, 1),
        along=high[good],
        length=length[good],
        width=width[good],
        loose=loose[good],
        root=np.asarray(root)[good],
    )


def even(field, root, along, room, rounds=24):
    """Move roots until each has the room it asks for: rows some way apart, set like bricks, as in feather tracts.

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
    """Where the feathers of the body stand: roots and headings, with everything that laid() has to know of them."""
    size, wish = plumage.growth(v)
    flow = feathers.flow(v, f, field.normal(v), wish, rounds=8, hold=0.35)

    def room(q):
        s = plumage.growth(q)[0]
        return s[:, 1], plumage.ROW * s[:, 2]

    p, _, _ = pattern.scatter(v, f, lambda q: np.sqrt(np.prod(room(q), axis=0) / density), rng)
    root = even(field, field.project(p, 0.0, rounds=3), lambda q: surface.nearest(v, q, flow), room)
    # Those of tail_end() close the end of the tail. Any that grew there would fold around it.
    root = root[root[:, 0] > TAIL_END + 34]
    # Tufts of threads stand among the smallest feathers or take their place.
    dense = size[:, 5]
    part = f[dense[f].min(1) > 0.012]
    p = v[:0]
    if len(part):
        p, _, _ = pattern.scatter(v, part, lambda q: np.maximum(surface.nearest(v, q, dense), 0.01) ** -0.5, rng)
    tuft = np.arange(len(root) + len(p)) >= len(root)
    root = np.vstack([root, field.project(p, 0.0, rounds=3)])
    size = plumage.growth(root)[0]
    size[tuft, 0] = np.maximum(size[tuft, 0], 4.5)
    # Below the ankle's closed coat a few slim feathers stand scattered between the tufts.
    instead = np.where(tuft, 0, size[:, 6]) > rng.uniform(0.30, 1.0, len(root))
    size[:, 2] *= np.where(tuft, 1, 1 - 0.40 * size[:, 6])
    bare = np.where(tuft, plumage.bare(root, plumage.AHEAD), plumage.bare(root))
    keep = ~instead & (rng.random(len(root)) > step(bare, 0.15, 0.95))
    along = surface.nearest(v, root, flow)
    # In front of the eye the feathers point at it. They end where the bare ring begins.
    left = np.where(root[:, 1:2] < 0, (1, -1, 1), 1)
    keep &= ~(tuft & plumage.lips(root * left))
    keep &= (root[:, 0] < 480) | (plumage.beside((root + 0.9 * size[:, :1] * along) * left) > -0.3)
    root, along, size, tuft = (a[keep] for a in (root, along, size, tuft))
    # None stands alone in front of the others on the face, or below them at the ankle.
    plain = np.flatnonzero(~tuft & ((root[:, 0] > 480) | (root[:, 2] < 165)))
    third = cKDTree(root[plain]).query(root[plain], k=4)[0][:, 3]
    alone = plain[third > 2.4 * np.sqrt(np.prod(room(root[plain]), axis=0))]
    return planted(*(np.delete(a, alone, axis=0) for a in (root, along, size, tuft)))


def planted(root, along, size, tuft=False):
    """Roots and headings of feathers with what plumage.growth() says about each. tuft marks single threads."""
    length, _, width, _, loose = size[:, :5].T
    tuft = np.broadcast_to(tuft, len(root))
    return SimpleNamespace(
        root=root,
        along=along,
        length=length,
        width=width,
        lift=np.where(tuft, np.minimum(0.34 * length, 1.2 + 0.1 * length), plumage.raised(length)),
        loose=loose,
        tuft=tuft,
        # Small feathers, closed ones and those of the legs lie in better order.
        wild=np.interp(length, [9, 28], [0.50, 1.0])
        * np.interp(loose, [0.12, 0.4], [0.35, 1.0])
        * np.interp(root[:, 2], [235, 330], [0.55, 1.0]),
    )


def laid(field, spots, rng, chosen=None):
    """Lay planted feathers, the smaller ones with fewer triangles."""
    out = []
    chosen = np.ones(len(spots.root), bool) if chosen is None else chosen
    shape = np.array(["tiny", "short", "middle", "long"])[np.digitize(spots.length, [5.5, 11, 26])]
    shape = np.where((spots.loose < 0.2) & (spots.length > 11), "covert", shape)
    shape = np.where(spots.tuft, "tuft", shape)
    for name in np.unique(shape[chosen]):
        a = {k: v[chosen & (shape == name)] for k, v in vars(spots).items() if k != "tuft"}
        # The first small feathers beside bare skin come out of it with narrow roots that lie well below.
        out.append(lay(field, shape=name, rng=rng, deep=np.interp(a["length"], [10, 24], [0.9, 0.0]), **a))
    return out


def flipped(kind):
    """The same feathers on the other side of the body."""
    turned = SimpleNamespace(**vars(kind))
    turned.points, turned.root, turned.faces = kind.points * (1, -1, 1), kind.root * (1, -1, 1), kind.faces[:, ::-1]
    return turned


def open_(kinds, v, ways, reach=14.0):
    """Which places on the surface can be seen between the feathers from any of some directions."""
    points, faces, _ = feathers.merged([(k.points, k.faces) for k in kinds])
    tree = BVHTree.FromPolygons(points.tolist(), faces.tolist())
    out = np.zeros(len(v), bool)
    for way, start in ways:
        left = np.flatnonzero(~out)
        rays = zip(start[left].tolist(), way[left].tolist())
        out[left] = [tree.ray_cast(a, b, reach)[0] is None for a, b in rays]
    return out


def filled(field, v, f, flow, size, kinds, chosen, rng, rounds=5):
    """Add feathers wherever the skin still shows.

    chosen marks the vertices that the coat has to cover, size holds what plumage.growth() gives for each.
    """
    kinds = list(kinds)
    # Look between the vertices too: at the middle of every triangle and of its sides, and closer among small feathers.
    f = f[chosen[f].all(1)]
    sides = np.unique(np.sort(np.vstack([f[:, :2], f[:, 1:], f[:, ::2]]), axis=1), axis=0)
    small, near = f[size[f, 0].max(1) < 26], np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4]]) / 6
    v, flow, size = (
        np.concatenate([a[chosen], a[f].mean(1), a[sides].mean(1), *np.einsum("mk,nkj->mnj", near, a[small])])
        for a in (v, flow, size)
    )
    normal = field.normal(v)
    beside, before = np.cross(normal, flow), np.full((1, 3), 1e6)
    for _ in range(rounds):
        # Look straight at the skin, from behind under the tips, and from both sides.
        ways = [(normal, v - 0.5 * normal)]
        for slant in (flow, beside, -beside):
            ways.append((flat(normal + slant, 0 * normal), v - 0.5 * normal))
        gaps = open_(kinds, v, ways)
        # What one feather left open, at a sharp corner for example, a second one on the same place does not close.
        gaps &= cKDTree(before).query(v)[0] > 0.3 * size[:, 2]
        if not gaps.any():
            break
        v, flow, size, normal, beside = (a[gaps] for a in (v, flow, size, normal, beside))
        # One feather for each gap: take the places in random order and drop those close to one already taken.
        order, taken = rng.permutation(len(v)), []
        near, free = cKDTree(v[order]), np.ones(len(v), bool)
        for i, k in enumerate(order):
            if free[i]:
                taken.append(k)
                free[near.query_ball_point(v[k], 0.45 * size[k, 2])] = False
        taken = np.array(taken)
        before = np.vstack([before, v[taken]])
        more = planted(v[taken], flow[taken], size[taken])
        more.length, more.lift, more.wild = 0.9 * more.length, 0.7 * more.lift, 0.5 * more.wild
        more.root = field.project(more.root - more.along * (0.60 * more.length)[:, None], 0.0, rounds=4)
        kinds += laid(field, more, rng)
    return kinds


def spanned(fields, low, high, ball=40.0, blur=7.0, spacing=3.0):
    """Parts of the body melted together for feathers to lie on, with the hollows between them spanned. Left side.

    From low to high there has to be room for the roots too: beyond the ends the surface curls into the body.
    """
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    p = q.reshape(-1, 3)
    d = np.min([f(p) for f in fields], axis=0).reshape(q.shape[:3])
    d = plumage.bridged(np.clip(d, -60, 60), spacing, ball)
    out = Field(grain=1.6)
    out.volume(gaussian_filter(d, blur / spacing) - 1.5, low, spacing, blend=1, side=1)
    return out


def mantle(body, arm, wing):
    """The side of the body with the folded arm and wing on it, for the feathers of the shoulder, and what it spans."""
    lid, own = Field(grain=1.6), wrapped(arm, wing)[0]
    # The coverts of the last feather reach over the end of the wing's surface.
    wing = np.concatenate([wing, wing[-1:] + 3 * (wing[-1:] - wing[-2:-1])])
    lid.sheet(wing, 6.4, blend=4, side=1)

    def small(p):
        """What the arm's own small feathers reach up to."""
        return own(p) - 1.8

    parts = body, lid, small
    return spanned(parts, (-70.0, 0.0, 230.0), (390.0, 146.0, 560.0)), parts


def rump(body, fan):
    """The side of the hips with the first feathers of the tail's fan on it, for the last ones of the hips, and both."""
    lid = Field(grain=1.6)
    lid.sheet(fan, 3.0, blend=4, side=1)
    return spanned((body, lid), (-260.0, 0.0, 360.0), (110.0, 116.0, 540.0), ball=60.0), (body, lid)


#: Where the bones of the tail end, and from where on its small feathers lie on the coverts.
TAIL_END, ON_COVERTS = SPINE(SPINE.tail_tip)[0], 70.0


def tail_end(field, spots, last, lid, rng, spacing=1.0):
    """The end of the tail's small coat: its last feathers lie on the coverts, where those of both sides meet, and six
    straight ones close it. lid holds how high the coverts reach above and below."""
    end = SPINE(SPINE.tail_tip)
    low, high = end - (60, 18, 16), end + (ON_COVERTS + 20, 18, 22)
    q = plumage.mesh([np.arange(a, b + spacing, spacing) for a, b in zip(low, high)])
    p = q.reshape(-1, 3)
    coverts = np.max([p[:, 2] - lid[1](p), -lid[-1](p) - p[:, 2], np.abs(p[:, 1]) - 5.5], axis=0)
    both = gaussian_filter(np.minimum(field(p), coverts).reshape(q.shape[:3]), 1.2 / spacing)
    over = Field(grain=1.0)
    over.volume(both, low, spacing, blend=1)
    kinds = laid(over, spots, rng, last)
    ahead, aside = np.array([28.0, 30.0, 23.0] * 2), np.array([-4.2, 4.2, 0.0] * 2)
    upward = np.repeat([1.0, -1.0], 3)[:, None] * (0, 0, 1)
    root = over.trace(end + np.column_stack([ahead, aside, 0 * ahead]), upward, reach=20)
    way = np.column_stack([0 * aside - 1, -0.05 * aside, 0 * aside])
    return [*kinds, lay(over, root, way, 37.0, 9.5, 1.0, "middle", rng, loose=0.25, wild=0.15)]


def body_coat(field, v, f, arm, press, cover, fan, lid, rng):
    """The coat of everything but the forearms.

    The feathers of the shoulder hang over the elbow and the folded wing, and the last ones of the hips over the
    beginning of the tail's fan. arm is the surface of the arm's own coat, press pushes the feathers in that lie under
    the wing, cover is the surface of the wing, and fan that of the first feathers of the tail. lid says how high the
    tail's coverts reach. Returns those on the body and those that hang over its neighbors.
    """
    spots = scattered(field, v, f, rng)
    size, wish = plumage.growth(v)
    flow = feathers.flow(v, f, field.normal(v), wish, rounds=8, hold=0.35)
    hanging, behind = _hanging(spots.root), _before_fan(spots.root, fan)
    last = spots.root[:, 0] < TAIL_END + ON_COVERTS
    kinds = laid(field, spots, rng, ~hanging & ~behind & ~last) + tail_end(field, spots, last, lid, rng)
    chosen = (plumage.bare(v) < 0.02) & (size[:, 6] < 0.3) & ~_hanging(v, 14) & ~_before_fan(v, fan, 8)
    chosen &= v[:, 0] > TAIL_END + 25
    kinds = press(filled(field, v, f, flow, size, kinds, chosen, rng))
    kinds += ears(field, rng)
    draped = shoulder(field, arm, cover, spots, hanging, kinds, rng)
    draped += _draped(*rump(field, fan), spots, behind, lambda p: _before_fan(p, fan), kinds, rng)
    for kind in kinds:
        if vaned(kind):
            pointed(kind)
    more = extra(field)
    layers.parted([k for k in kinds + draped + more if vaned(k)])
    # Settling all of them once more after this bares more corners than it hides.
    press(kinds + more)
    return kinds, draped, more


def pointed(kind, low=225.0, high=285.0):
    """Give the feathers below the knee slim ends, in place. Only those show, and round ones would look like scales."""
    leg = 1 - step(kind.root[:, 2:], low, high)
    if not leg.any():
        return
    x, s = kind.across, kind.along
    slim = x * (1 + leg * (np.interp(s, [0.35, 0.68, 0.85, 1.0], [1.0, 0.72, 0.46, 0.12]) - 1))
    surface = smooth(kind)
    kind.points = kind.points + np.einsum("nmk,nkj->nmj", _terms(slim, s) - _terms(x, s), surface)
    kind.across = slim


#: A few more feathers where the plain body would show: at the hips above the thigh, and in the armpit, which one sees
#: when the wing opens. The place that each one covers, its length and its width.
EXTRA = (
    ((-30, -60, 355), 46, 17), ((-30, 58, 353), 46, 17), ((-52, -56, 364), 46, 17),
    ((224, -86, 336), 40, 15), ((196, -78, 350), 40, 15), ((170, -92, 362), 40, 15),
    ((224, 86, 336), 40, 15), ((182, 90, 352), 40, 15), ((258, -72, 360), 36, 14),
)  # fmt: skip


def extra(field):
    """The feathers of EXTRA. They have their own random numbers, so that all others stay as they are."""
    place, length, width = (np.array(a, float) for a in zip(*EXTRA))
    place = field.project(place, 0.0, rounds=6)
    size, along = plumage.growth(place)
    size[:, 0], size[:, 2] = length, width
    root = field.project(place - 0.62 * length[:, None] * flat(along, field.normal(place)), 0.0, rounds=6)
    spots = planted(root, along, size)
    spots.lift, spots.wild = 0.7 * spots.lift, 0.4 * spots.wild
    return laid(field, spots, np.random.default_rng(29))


def settled(kinds, draped, lids, near=8.0, free=5.9):
    """Settle the feathers that hang over wing and tail together with those of the body beside them, in place.

    lids holds what they hang over, as layers.parted() takes it. Body feathers that touch it stay as they are.
    """

    def away(tree, kind):
        """How far each feather is from the nearest point of others."""
        points = kind.points.reshape(-1, 3)
        return tree.query(points, distance_upper_bound=near, workers=2)[0].reshape(kind.points.shape[:2]).min(1)

    hung, below = (
        cKDTree(np.vstack([k.points.reshape(-1, 3) for k in draped])),
        cKDTree(np.vstack([p for p, *_ in lids])),
    )
    beside = [(k, (away(hung, k) < near) & (away(below, k) > free)) for k in kinds if vaned(k)]
    beside = [(k, use, only(k, use)) for k, use in beside if use.any()]
    layers.parted(draped + [part for *_, part in beside], lids)
    for kind, use, part in beside:
        kind.points[use] = part.points


def shoulder(field, arm, cover, spots, hanging, kinds, rng):
    """The feathers that hang over the folded elbow and the upper edge of the wing."""
    over, parts = mantle(field, arm, cover)

    def closed(p):
        """Where the coat has to be closed: also over the hollow between the body and the upper edge of the wing."""
        hollow = np.min([part(p) for part in parts], axis=0) > 2.5
        return _hanging(p) | (_hanging(p, -40) & hollow & (p[:, 0] < JOINTS["elbow"][0] + 10))

    return _draped(over, parts, spots, hanging, closed, kinds, rng)


def _draped(over, parts, spots, use, where, kinds, rng):
    """Feathers of the body that hang over what lies beside it, on both sides.

    over is the surface that they lie on, spanned over the parts. use marks them among the spots. where(places) says
    where they have to close the coat together with the kinds that are there already.
    """
    left = spots.root[use & (spots.root[:, 1] > 0)]
    v, f = surface.largest(*surface.extract(over, left.min(0) - 40, left.max(0) + 40, 4.0))
    normal = over.normal(v)
    size, wish = plumage.growth(v)
    flow = feathers.flow(v, f, normal, wish, rounds=6, hold=0.35)
    chosen = where(v) & (normal[:, 1] > 0.1)
    out = []
    for side in (1, -1):
        turn = np.array([1, side, 1])
        here = use & (spots.root[:, 1] * side > 0)
        mine = SimpleNamespace(**{k: a[here] * turn if a.ndim == 2 else a[here] for k, a in vars(spots).items()})
        mine.root = over.project(mine.root, 0.0, rounds=6)
        mine.lift = 0.8 * mine.lift
        # The smaller feathers all around draw growth() down here. These keep the size that they should have.
        mine.length, mine.width = 1.08 * mine.length, 1.08 * mine.width
        near = [only(k, (np.abs(k.root * turn - left.mean(0)) < np.ptp(left, axis=0) / 2 + 90).all(1)) for k in kinds]
        near = [k if side == 1 else flipped(k) for k in near if len(k.root)]
        added = filled(over, v, f, flow, size, near + laid(over, mine, rng), chosen, rng)[len(near) :]
        settle(added, near, over, parts)
        out += [k if side == 1 else flipped(k) for k in added]
    return out


def settle(kinds, near, over, parts, clear=1.0, most=2.0, rounds=4):
    """Bend down the feathers whose ends hang in the air, until they lie on the next ones or on the parts below them.

    Where a surface spans a hollow, the last ones on it would stand off like shingles. near are other feathers there.
    """
    faces = [np.arange(len(k.root))[:, None, None] * k.points.shape[1] + k.faces for k in (*kinds, *near)]
    owner = np.repeat(np.arange(sum(len(f) for f in faces)), np.concatenate([[f.shape[1]] * len(f) for f in faces]))
    starts = np.cumsum([0] + [k.points.shape[0] * k.points.shape[1] for k in (*kinds, *near)])
    faces = np.vstack([(f + n).reshape(-1, 3) for f, n in zip(faces, starts)]).tolist()
    for _ in range(rounds):
        tree = BVHTree.FromPolygons(np.vstack([k.points.reshape(-1, 3) for k in (*kinds, *near)]).tolist(), faces)
        first = 0
        for k in kinds:
            ends = k.along > 0.8
            tip = (k.points * ends[..., None]).sum(1) / ends.sum(1)[:, None]
            inward = -over.normal(tip)
            gap = np.min([part(tip) for part in parts], axis=0)
            for i, (p, way) in enumerate(zip(tip, inward)):
                # The next feather below it, but not the feather itself.
                at, far = p + 0.05 * way, 0.05
                while far < gap[i]:
                    hit = tree.ray_cast(at.tolist(), way.tolist(), gap[i] - far)
                    if hit[0] is None:
                        break
                    far += hit[3] + 0.02
                    if owner[hit[2]] != first + i:
                        gap[i] = far
                    at = p + far * way
            bend = np.where(gap > most, gap - clear, 0.0)
            k.points += (bend[:, None] * k.along**2)[..., None] * inward[:, None]
            first += len(k.root)


def ears(field, rng):
    """The tufts of loose threads over the openings of the ears."""
    size, middle = plumage.SIZES["ear"], HEAD(head.EAR)
    _, along = plumage.growth(middle[None])
    normal = field.normal(middle[None])
    across = np.cross(normal, flat(along, normal))[0]
    n = 26
    far, turn = 8.0 * np.sqrt((np.arange(n) + 0.5) / n), np.arange(n) * np.pi * (3 - 5**0.5)
    ahead = flat(along, normal)[0]
    root = middle + (far * np.cos(turn) - 5.0)[:, None] * ahead + (far * np.sin(turn))[:, None] * across
    out = []
    for side in (1, -1):
        p = field.project(root * (1, side, 1) + rng.normal(0, 0.5, root.shape), 0.3, rounds=6)
        way = np.broadcast_to(along * (1, side, 1), p.shape)
        out.append(lay(field, p, way, size[0], 0.7 * size[2], 0.8, "tuft", rng, sink=0.4, part=4.5))
    return out


def lashes(rng):
    """The bristles on both upper lids. They are closed spikes, because a thin sheet shows no back."""
    length, width, count = number("barbs", "lashes")
    count = int(count)
    middle, away, inward, thick = head.lid(around=720)
    at = np.round(2 * (np.linspace(22, 162, count) + rng.normal(0, 1.0, count))).astype(int)
    look = head.lids()[0]
    out, up = away[at], -inward[at]
    along = np.cross(out, up)
    length = length * np.sin(np.linspace(0.6, np.pi - 0.6, count)) ** 0.5 * rng.uniform(0.85, 1.1, count)
    root = middle[at] + (0.60 * thick[at])[:, None] * out
    # They stand out from the edge of the lid, toward what the eye looks at, and curl up.
    out = out + 0.7 * look
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    way = (0, 0), (0.55, 0.06), (0.95, 0.30)
    line = [root + (length * a)[:, None] * out + (length * b)[:, None] * up for a, b in way]
    turn = np.deg2rad([90, 210, 330])
    around = width / 2 * (np.cos(turn)[:, None] * along[:, None] + np.sin(turn)[:, None] * up[:, None])
    rings = [middle[:, None] + share * around for middle, share in zip(line, (1.0, 0.8))]
    points = np.concatenate([*rings, line[2][:, None]], 1)
    f = np.array([(i, (i + 1) % 3, i + 3) for i in range(3)] + [((i + 1) % 3, (i + 1) % 3 + 3, i + 3) for i in range(3)]
                 + [(3 + i, 3 + (i + 1) % 3, 6) for i in range(3)])  # fmt: skip
    a, b, c = (points[0, f[:, k]] for k in range(3))
    if (np.cross(b - a, c - a) * ((a + b + c) / 3 - points[0].mean(0))).sum() < 0:
        f = f[:, ::-1]
    left = SimpleNamespace(
        points=points,
        faces=f,
        rim=None,
        across=np.zeros(points.shape[:2]),
        along=np.broadcast_to([0, 0, 0, 0.5, 0.5, 0.5, 1.0], points.shape[:2]),
        length=length,
        width=np.full(count, width),
        loose=np.zeros(count),
        root=root,
    )
    return [left, flipped(left)]


def _before_fan(p, fan, margin=0.0):
    """The feathers of the hips that reach over the beginning of the tail's fan, the surface of its first ones."""
    x, y, z = np.asarray(p).T
    ahead, above = x - fan[0, 0, 0] - 62, z - fan[0, 0, 2] - 23
    return (np.abs(y) > 18 + margin) & (np.abs(ahead) < 40 - margin) & (np.abs(above) < 27 - margin)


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
    """The outside of the arm and the wing's larger coverts, melted together for the small ones to lie on. Left side."""
    low, high = np.array([60.0, 50.0, 140.0]), np.array([335.0, 140.0, 455.0])
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    lid = Field(grain=1.2)
    lid.sheet(cover - (0, 6.1, 0), 14.0, blend=2, side=1)
    p = q.reshape(-1, 3)
    d = np.minimum(arm(p), lid(p)).reshape(q.shape[:3])
    out = Field(grain=1.2)
    out.volume(gaussian_filter(d, 4 / spacing) - 0.5, low, spacing, blend=1, side=1)
    return out, low, high


def depth(p):
    """How far behind the front edge of the folded arm places lie, and how far along the hand from the wrist."""
    along, out = (p - HAND.origin) @ HAND.along, (p - HAND.origin) @ HAND.front
    lower = np.interp(FOREARM.share(p), [0, 1], [22, 15.5]) - (p - FOREARM.a) @ FOREARM.front
    hand = np.interp(along, [-4, 20, 56, 92, 112, 140], [15.5, 17.5, 13, 9.5, 8.0, 8.0]) - out
    return np.minimum(lower, hand), along


def arm_coat(arm, cover, press, rng, density=1.1):
    """The small feathers of the forearm and of the back of the hand. The palm is bare. Left side.

    On the outside they are the small coverts of the wing, which grow longer from row to row behind its front edge.
    press pushes those of the inner side in, so that they do not come out through the flight feathers behind the arm.
    """
    field, low, high = wrapped(arm, cover)
    v, f = surface.largest(*surface.extract(field, low + 4, high - 4, 3.0))
    normal = field.normal(v)
    outside = step(normal[:, 1], -0.35, 0.25)
    back, along = depth(v)
    # Everything points almost straight back, on the hand a little down.
    inner = np.interp(plumage.beyond(v), [-10, 25], [188, 204])
    outer = np.where(along < 0, np.interp(FOREARM.share(v), [0, 1], [174, 187]), np.interp(along, [0, 140], [190, 212]))
    heading = np.deg2rad(outside * outer + (1 - outside) * inner)
    wish = np.column_stack([np.cos(heading), np.zeros(len(v)), np.sin(heading)])
    flow = feathers.flow(v, f, normal, wish, rounds=6, hold=0.4)
    taper = np.interp(along, [0, 60, 98, 140], [1.0, 0.80, 0.58, 0.45])
    marginal, slim = number("wing", "coverts")["marginal"]
    slim = slim / marginal
    longer = marginal * np.interp(back, [0, 5, 24], [0.64, 0.74, 1.24]) * taper
    shorter = np.interp(along, [-90, 0, 60, 98, 112], [30, 23, 16, 11, 5]) * np.interp(back, [0, 12], [0.55, 1])
    length = np.maximum(outside * longer + (1 - outside) * shorter, 4.0)
    # The same columns as plumage.growth() gives.
    kind = np.broadcast_to([number("barbs", "wing"), 0.0, 0.0], (len(v), 3))
    size = np.column_stack([length, 0.38 * length, slim * length, 0 * length, kind])

    def room(q):
        reach = surface.nearest(v, q, length)
        return 0.38 * reach, plumage.ROW * slim * reach

    def grown(q, normal, margin=0.0, least=0.5):
        """Where they grow: all around the arm, but on the outside only in front of the roots of the larger coverts."""
        back, along = depth(q)
        last = np.interp(along, [-10, 0, 96, 141], [24, 23, 14, 15]) - margin
        return (arm(q) < 5.0) & (plumage.sleeved(q, normal) > least) & ((normal[:, 1] < 0.1) | (back < last))

    use = grown(v, normal, -8.0, 0.05)
    index = np.full(len(v), -1)
    part = f[use[f].all(1)]
    kept = np.unique(part)
    index[kept] = np.arange(len(kept))
    p, _, _ = pattern.scatter(v[kept], index[part], lambda q: np.sqrt(np.prod(room(q), axis=0) / density), rng)
    root = even(field, field.project(p, 0.0, rounds=3), lambda q: surface.nearest(v, q, flow), room)
    root = root[grown(root, field.normal(root), least=rng.uniform(0.40, 0.80, len(root)))]
    spots = planted(root, surface.nearest(v, root, flow), surface.nearest(v, root, size))
    # Those beside the bare palm are short and slender, so that none hangs over it.
    tip = root + 0.8 * spots.length[:, None] * flat(spots.along, field.normal(root))
    ends = plumage.sleeved(tip, field.normal(tip))
    spots.length *= 0.5 + 0.5 * step(ends, 0.1, 0.8)
    spots.width *= 0.55 + 0.45 * step(ends, 0.0, 0.5)
    out = field.normal(root)[:, 1] > 0.1
    kinds = laid(field, spots, rng, out)
    spots.root = arm.project(root, 0.0, rounds=4)
    kinds += laid(arm, spots, rng, ~out)
    behind, inside = arm.project(v, 0.0, rounds=4), normal[:, 1] < 0.3
    # The feathers part where the wrist points forward. A few that hang down over it close the star that is left.
    down = flat(np.broadcast_to([-0.25, 0.30, -1.0], v.shape), normal)
    front = v[:, 0] > v[:, 0].max() - 16
    flow = np.where(front[:, None], down, flow)
    size[:, 0] *= np.where(front, 0.5, 1.0)
    use = grown(v, normal, 1.0, 0.95)
    kinds = filled(field, v, f, flow, size, kinds, use & (normal[:, 1] > 0.0), rng)
    kinds = filled(arm, behind, f, flow, size, kinds, use & inside, rng)
    for kind in kinds:
        # Not those that reach around the front edge to the outside.
        tip = kind.points[np.arange(len(kind.root)), np.argmax(kind.along, axis=1)]
        within = np.max([field.normal(p)[:, 1] for p in (kind.root, kind.points.mean(1), tip)], axis=0) < 0.1
        lined = only(kind, within)
        press([lined])
        kind.points[within] = lined.points
    return kinds


def vaned(kind):
    """Whether these are feathers with a vane and not tufts of single threads."""
    return 3 * len(kind.faces) > kind.points.shape[1]


def only(kind, chosen):
    """Some of the feathers of a kind."""
    shared = ("faces", "rim")
    return SimpleNamespace(**{k: a if k in shared else a[chosen] for k, a in vars(kind).items()})


def _terms(x, s):
    """What the numbers of smooth() are multiplied with at places across and along a feather."""
    return np.stack([np.ones_like(x), x, s, x * s, x * x, s * s], -1)


def smooth(kind):
    """A smooth surface through the points of each feather: for each of _terms() how far it reaches in x, y and z."""
    basis = _terms(kind.across, kind.along)
    turned = basis.transpose(0, 2, 1)
    return np.linalg.solve(turned @ basis + 1e-9 * np.eye(6), turned @ kind.points)


def fringe(kind, rng):
    """Barbs that stick out one by one over the ends of loose feathers, so that none ends in a hard edge.

    Each barb is one thin triangle that leaves the vane like the barbs in it do and lies down on the coat.
    Returns vertices, triangles, each vertex's feather, and its place across and along that feather.
    """
    single = number("barbs", "single")
    most = single["most"] * kind.loose * np.interp(kind.length, [11, 30], [0.6, 1.0])
    count = np.floor(most + rng.random(len(most))).astype(int)
    of = np.repeat(np.arange(len(count)), count)
    n = len(of)
    x, s = kind.across, kind.along
    # Each barb leaves somewhere between the corner of a clump and its middle.
    clump, share = rng.integers(len(kind.rim) // 3, size=n), rng.uniform(0, 2, n)
    first = 3 * clump + (share > 1)
    a, b, w = kind.rim[first], kind.rim[first + 1], share % 1
    u, t = (0.98 * (c[of, a] * (1 - w) + c[of, b] * w) for c in (x, s))
    wide = np.abs(x)
    start = np.where(wide > 0.9999 * wide.max(1, keepdims=True), s, 0).max(1)[of]  # Where the end begins to narrow.
    turn = np.arctan2(u, np.maximum(t - start, 0) / (1 - start))
    c = smooth(kind)[of]  # It gives the place of the edge and its slopes there.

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


def fringes(kinds, rng):
    """The single barbs of all kinds of feathers as one mesh. The feathers' numbers count through the kinds."""
    out, first, start = [], 0, 0
    for kind in kinds:
        if getattr(kind, "rim", None) is not None and len(kind.root):
            v, f, of, across, along = fringe(kind, rng)
            out.append((v, f + start, of + first, across, along))
            start += len(v)
        first += len(kind.root)
    v, f, owner, across, along = (np.concatenate(part) for part in zip(*out))
    return SimpleNamespace(v=v, f=f, owner=owner, across=across, along=along)
