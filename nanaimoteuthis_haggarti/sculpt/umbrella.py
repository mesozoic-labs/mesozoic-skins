"""The skin of the arms and the web, laid out along the arms.

Marching cubes would need millions of cells to catch a web a centimetre thin. Here the rows of the mesh run from the mouth to
the rim and its columns around the bundle, over arms and web alike, so that every valley between two pleats lies along a line of
vertices. web.py says where the skin is.

A bay is the piece from the middle of one arm to the middle of the next. Its outer and its inner side are laid out alike: over
half of the first arm, across the web and over half of the second arm.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

import skeleton
import web
from skeleton import step

#: Columns of a bay: half an arm on the outer side, half an arm on the side with the suckers, and the web.
HALF, ACROSS = (6, 9), 36
ROWS, TIP_ROWS = 62, 18
#: The rows nearest to the mouth all run straight across the bundle, this far in all if they went on so to the rim, in mm.
STRAIGHT = 4900.0
#: Inside, the rows lie close together where the flesh between the arms gives way to folds and wide apart elsewhere in the tube,
#: where nobody looks: their distances from the mouth, and up to where only every second of the rows outside goes on, in mm.
INSIDE, HIDDEN = (200, 320, 440, 560, 680, 790, 880, 950, 1010, 1065, 1120, 1175, 1230, 1290, 1360), 2100.0
#: How much the columns outside crowd together at a valley, from 0 to 1.
CLOSE = 0.55
#: Round the mouth, where flesh fills the space between the arms, the web still gets this share of the columns inside.
LEAST = 0.62
#: Up to the third of these distances from the mouth the flesh gives way to the web, which is a thin sheet from there on, and
#: between the last two its tight pleats open into broad folds, in mm.
SHEET = 500.0, 800.0, 1000.0, 2400.0, 3000.0


def _spread(knots, cells, close=(0, 0)):
    """Places between knots, given for each row, with so many cells between each two. The first knot is left out. close is how
    much the places crowd together at the first knot of a pair and at the second."""
    out = []
    for a, b, n in zip(knots[:-1], knots[1:], cells):
        u = np.linspace(0, 1, n + 1)[1:]
        both, rest = min(close), close[1] - close[0]
        u = u - both * np.sin(2 * np.pi * u) / (2 * np.pi) + rest * np.sin(np.pi * u) / np.pi
        out.append(a[:, None] + (b - a)[:, None] * u)
    return np.concatenate(out, 1)


def _pick(line, index):
    """The points at places between the points of each line."""
    low = np.clip(index.astype(int), 0, line.shape[1] - 2)
    part, i = (index - low)[..., None], np.arange(len(line))[:, None]
    return line[i, low] * (1 - part) + line[i, low + 1] * part


def _filled(points):
    """Points on round lines, moved out a little. Straight pieces between points on the line itself would cut flesh away."""
    bend, way = points[:, :-2] - 2 * points[:, 1:-1] + points[:, 2:], points[:, 2:] - points[:, :-2]
    along = (bend * way).sum(-1, keepdims=True) / np.maximum((way**2).sum(-1, keepdims=True), 1e-9)
    points[:, 1:-1] -= (bend - along * way) / 12
    return points


def _opposite(row, outer, at, inner, low, high, soft=4.0):
    """The places on the inner lines, between low and high, that lie straight below the places at of the outer lines: where the
    two sides of the thin sheet face each other."""
    here, ahead, behind = (np.stack(row.flat(_pick(outer, at + i)), -1) for i in (0, 3, -3))
    way = (ahead - behind) / np.linalg.norm(ahead - behind, axis=-1, keepdims=True)
    down, line = np.stack([way[..., 1], -way[..., 0]], -1), np.stack(row.flat(inner), -1)
    count, out = np.arange(inner.shape[1]), np.empty(at.shape)
    for i in range(len(out)):
        off = line[i] - here[i][:, None]
        aside, deep = (off * way[i][:, None]).sum(-1), (off * down[i][:, None]).sum(-1)
        # The line may pass there once more behind another fold. The first place counts.
        gap = aside**2 + 0.02 * deep**2 + 1e4 * (deep < -3)
        gap[:, (count < low[i]) | (count > high[i])] = np.inf
        share = np.exp((gap.min(1, keepdims=True) - gap) / (2 * soft**2))
        out[i] = (share * count).sum(1) / share.sum(1)
    return gaussian_filter1d(out, 1.5, axis=0, mode="nearest")


def _fold_by_fold(row, outer, knots, at, inner, marks):
    """The places on the inner lines that belong to the places at of the outer lines in tight pleats. Every valley at the outer
    places knots has its other side at the inner places marks and every ridge between two valleys has its own. What lies between
    them is shared out evenly."""
    (_, above), (_, below) = row.flat(outer), row.flat(inner)
    out = np.empty(at.shape)

    def crest(high, a, b):
        """Its highest place, or the middle of a flat top."""
        a, b = int(np.ceil(a)), int(b)
        if b <= a:
            return a
        share = np.exp((high[a : b + 1] - high[a : b + 1].max()) / 6)
        return a + (share * np.arange(b + 1 - a)).sum() / share.sum()

    for i in range(len(out)):
        known, wanted = [], []
        for j in range(len(knots) - 1):
            known += [knots[j][i], crest(above[i], knots[j][i], knots[j + 1][i])]
            wanted += [marks[j][i], crest(below[i], marks[j][i], marks[j + 1][i])]
        out[i] = np.interp(at[i], known + [knots[-1][i]], wanted + [marks[-1][i]])
    return gaussian_filter1d(out, 1.5, axis=0, mode="nearest")


def _in_order(places, low, high, least=0.3):
    """The places of columns between low and high, moved apart where they would meet or pass each other."""
    count = places.shape[1] + 1
    gap = least * (high - low) / count
    out = np.column_stack([low, places, high])
    for j in range(1, count):
        out[:, j] = np.maximum(out[:, j], out[:, j - 1] + gap)
    for j in range(count - 1, 0, -1):
        out[:, j] = np.minimum(out[:, j], out[:, j + 1] - gap)
    return out[:, 1:-1]


def _bay(sector, s):
    """Both sides of a bay at distances s from the mouth, as points on lines from the middle of one arm to the next, and how far
    across the web each of its columns lies."""
    (outer, at), (inner, places) = sector.lines(s)
    last, count = outer.shape[1] - 1, np.arange(outer.shape[1])

    def find(values, line_at):
        return np.array([np.interp(v, a, count) for v, a in zip(values, line_at)])

    # Outside every valley keeps to one column. The others crowd toward the valleys, where the skin turns sharply.
    valleys = np.sort(np.column_stack([place for place, *_ in sector.inner(s)]), axis=1)
    knots = find(np.column_stack([0 * s, valleys, 0 * s + 1]), at).T
    half, cells = HALF[0], [ACROSS // (len(knots) - 1)] * (len(knots) - 1)
    first = np.zeros((len(s), 1))
    across = _spread(knots, cells, (CLOSE, CLOSE))[:, :-1]
    outside = np.hstack([first, _spread([0 * s, knots[0]], [half], (0, CLOSE)), across, knots[-1:].T])
    outside = np.hstack([outside, _spread([knots[-1], 0 * s + last], [half], (CLOSE, 0))])
    t = np.array([np.interp(c, count, a) for c, a in zip(across, at)])
    # Inside, the columns of the web lie right opposite those outside, or the two sides would cut through each other in a sharp
    # fold. Round the mouth, where there is flesh between them, they are even and also cover the sides of the arms.
    web_, sheet = step((s - SHEET[0]) / (SHEET[1] - SHEET[0])), step((s - SHEET[1]) / (SHEET[2] - SHEET[1]))
    one, two = find(np.zeros((len(s), 1)) + (0, 1), places).T
    more = (1 - web_) * np.maximum(LEAST * last - (two - one), 0) / 2
    low, high = one - more, two + more
    even, plain = _spread([low, high], [ACROSS])[:, :-1], find(t, places)
    row, turns = sector.row(s), [one, *plain[:, cells[0] - 1 :: cells[0]].T, two]
    pleats, open_ = (
        _fold_by_fold(row, outer, knots, across, inner, turns),
        _opposite(row, outer, across, inner, one, two),
    )
    facing = pleats + step((s - SHEET[3]) / (SHEET[4] - SHEET[3]))[:, None] * (open_ - pleats)
    below = even + web_[:, None] * (plain - even) + sheet[:, None] * (facing - plain)
    below, half = _in_order(below, low, high), HALF[1]
    inside = np.hstack([first, _spread([0 * s, low], [half]), below, high[:, None]])
    inside = np.hstack([inside, _spread([high, 0 * s + last], [half])])
    return *(_filled(_pick(line, at)) for line, at in ((outer, outside), (inner, inside))), t


def _faces(index, flip):
    """Two triangles for each cell of a grid of vertex numbers."""
    a, b, c, d = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
    f = np.stack([np.stack([a, b, c], -1), np.stack([a, c, d], -1)]).reshape(-1, 3)
    return f[:, ::-1] if flip else f


def _down(columns, s, wanted):
    """Follow each column of values, known at the distances s, to the distances wanted in it."""
    at = np.clip((wanted - s[0]) / (s[1] - s[0]), 0, len(s) - 1.001)
    low = at.astype(int)
    part, c = at - low, np.arange(columns.shape[1])[None]
    part = part[..., None] if columns.ndim == 3 else part
    return columns[low, c] * (1 - part) + columns[low + 1, c] * part


def _tip(arm, ring, stop, q):
    """The free end of an arm: a tube that goes on from the last ring of vertices around it, which end at distances stop."""
    offset = ring - arm.at(stop)
    x, y = (
        (offset * arm.at(stop, side)).sum(1) / arm.at(stop, size) for side, size in (("side", "wide"), ("out", "tall"))
    )
    angle = np.unwrap(np.arctan2(y, x))
    even = np.linspace(angle[0], angle[0] + np.sign(angle[-1] - angle[0]) * 2 * np.pi, len(ring), endpoint=False)
    even += np.mean(angle - even)
    # Where the web has ended the columns gradually share out the whole circle.
    turn = angle + step(q / 0.45) * (even - angle)
    s = stop + q * (arm.length - 6 - stop)
    wide, tall = (arm.at(s, n) / 2 for n in ("wide", "tall"))
    along = (wide * np.cos(turn))[..., None] * arm.at(s, "side") + (tall * np.sin(turn))[..., None] * arm.at(s, "out")
    # The first rows still have the size that the web gives the arm.
    start = np.linalg.norm(offset, axis=1) / np.maximum(np.linalg.norm(along[0], axis=1), 1e-6)
    return arm.at(s) + along * (1 + (start - 1) * (1 - step(q / 0.2)))[..., None], s


def lay(start):
    """Vertices on the skin, triangles, the open edges outside and inside, and for each vertex its arm, its distance out and
    whether it lies on the inner side, the one with the suckers."""
    everyone, sectors = list(skeleton.arms().values()), web.sectors()
    units = len(everyone)
    middles = [0.5 * (sectors[k - 1].ends[1] + sectors[k].ends[0]) for k in range(units)]
    # The rows lie closer together near the head, where the pleats begin, and toward the rim, where the web flares.
    gaps = np.interp(np.linspace(0, 1, ROWS - 1), (0, 0.06, 0.15, 0.6, 1), (0.45, 0.7, 1.15, 1.15, 0.6))
    r = np.append(0, gaps.cumsum())
    r, q = r / r[-1], np.linspace(0, 1, TIP_ROWS + 1)[1:, None]
    first, hidden = ((np.array(x) - start) / STRAIGHT for x in (INSIDE, HIDDEN))
    later = r[r > first[-1] + 0.01]
    rows = r[:, None], np.concatenate([first, later[later < hidden][::2], later[later >= hidden]])[:, None]
    sides, runs, rims, rim_runs = ([], []), ([], []), [], []
    for k, sector in enumerate(sectors):
        s = np.arange(start - 50, max(sector.ends) + 120, 25.0)
        *both, t = _bay(sector, s)
        rim = sector.rim(np.linspace(0, 1, ACROSS + 1)[1:-1])
        for _ in range(6):
            rim = sector.rim(_down(t, s, rim[None])[0])
        for side in (0, 1):
            u = np.linspace(0, 1, HALF[side] + 1)
            one, two = middles[k], middles[(k + 1) % units]
            stop = np.concatenate(
                [one + u * (sector.ends[0] - one), rim, sector.ends[1] + u[:-1] * (two - sector.ends[1])]
            )
            r = rows[side]
            runs[side].append(start + r * (STRAIGHT + step((r - 0.25) / 0.5) * (stop - start - STRAIGHT)))
            sides[side].append(_down(both[side][:, : len(stop)], s, runs[side][-1]))
        across = slice(HALF[0] + 1, HALF[0] + ACROSS), slice(HALF[1] + 1, HALF[1] + ACROSS)
        edge = [0.5 * (sides[0][k][row, across[0]] + sides[1][k][row, across[1]]) for row in (-2, -1)]
        ahead = edge[1] - edge[0]
        rims.append(edge[1] + 6 * ahead / np.linalg.norm(ahead, axis=-1, keepdims=True))
        rim_runs.append(rim)

    # Number everything, then sew it together.
    v, unit, far, within, grids, count = [], [], [], [], [], 0

    def number(points, run, k, inner):
        nonlocal count
        v.append(points.reshape(-1, 3)), far.append(np.ravel(run))
        for all_, value in ((unit, k), (within, inner)):
            all_.append(np.broadcast_to(value, np.shape(run)).ravel())
        count += np.size(run)
        return np.arange(count - np.size(run), count).reshape(np.shape(run))

    for side in (0, 1):
        owner = np.repeat(np.arange(units), 2 * HALF[side] + ACROSS)[None]
        grids.append(number(np.concatenate(sides[side], 1), np.concatenate(runs[side], 1), owner, side == 1))
    f = [_faces(np.column_stack([g, g[:, 0]]), side == 1) for side, g in enumerate(grids)]
    rim_at = [number(rims[k], rim_runs[k], k, True) for k in range(units)]
    for k, arm in enumerate(everyone):
        rim = rim_at[k]
        ring = []
        for side, last in enumerate(g[-1] for g in grids):
            wide, half = 2 * HALF[side] + ACROSS, HALF[side]
            edge = last[k * wide + half + 1 : k * wide + half + ACROSS]
            f.append(_faces(np.stack([edge, rim]), side == 1))
            ring.append(last[np.arange(k * wide - half, k * wide + half + 1)])
            # The corners where the rim meets the arms.
            corners = [(last[k * wide + half], edge[0], rim[0]), (edge[-1], last[k * wide + half + ACROSS], rim[-1])]
            f.append([c[::-1] if side else c for c in corners])
        loop = np.concatenate([ring[0], ring[1][::-1]])
        points, run = _tip(arm, np.vstack(v)[loop], np.concatenate(far)[loop], q)
        below = ((points - arm.at(run)) * arm.at(run, "out")).sum(-1) < 0.15 * arm.at(run, "tall")
        tube = np.vstack([loop, number(points, run, k, below)])
        f.append(_faces(np.column_stack([tube, tube[:, 0]]), False))
        end = arm.at(np.array([arm.length - 5, arm.length]))
        cap = number((end[1] + 0.4 * (end[1] - end[0]))[None], np.array([arm.length]), k, True)[0]
        f.append(np.column_stack([tube[-1], np.roll(tube[-1], -1), np.full(tube.shape[1], cap)]))
        # Between the two sides of the arm the rim of each web ends in one more corner.
        f.append([(ring[0][-1], rim[0], ring[1][-1]), (ring[0][0], ring[1][0], rim_at[k - 1][-1])])
    f = np.vstack([np.asarray(part) for part in f])
    return np.vstack(v), f, grids[0][0], grids[1][0], np.concatenate(unit), np.concatenate(far), np.concatenate(within)


def drawn(start, field, reach=380.0):
    """The finished skin of the arms and the web, with the same things as lay(). It begins on the skin of a field."""
    v, *rest, far, within = lay(start)
    near = np.flatnonzero(far < start + reach)
    share = 1 - step((far[near] - start - 60) / (reach - 60))
    v[near] += share[:, None] * (field.project(v[near], rounds=6) - v[near])
    return v, *rest, far, within
