"""The skin of the arms and the web, laid out along the arms.

Marching cubes would need millions of cells to catch a web a centimeter thin. Here the rows of the mesh run from the mouth to
the rim and its columns around the bundle, over arms and web alike, so that every valley between two pleats lies along a line of
vertices. web.py says where the skin is.

A bay is the piece from the middle of one arm to the middle of the next. Its outer and its inner side are laid out alike: over
half of the first arm, across the web and over half of the second arm. Farther out, where the folds are large and everybody
looks, columns split in two.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

import skeleton
import web
from sculptkit.surface import step

#: Columns of a bay: half an arm on the outer side, half an arm on the side with the suckers, and the web.
HALF, ACROSS = (6, 9), 36
#: At these distances from the mouth, outside and inside, in mm, the columns of the web split in two, except in the two bays that
#: stay narrow.
FINE, NARROW = (2200.0, 3000.0), (2, 4)
#: Between these distances from the mouth the columns leave the valleys and come to share out the length of the rim, in mm.
EVEN = 3000.0, 4100.0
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
#: How the columns of the mesh pass from the flesh round the mouth to the web (the first three) and from the tight pleats to the
#: broad folds (the last two), as distances from the mouth in mm. The shape itself follows FILLED in web.py and pose.web in
#: adult.json.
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
    out = points.copy()
    out[:, 1:-1] -= (bend - along * way) / 12
    return out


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


def _shared(sector, s, line, at, cells):
    """The places that cut the rim into so many pieces, as shares of the free part of the web. The pieces are equal, but for the
    last few beside each arm, which get shorter."""
    t, count = np.linspace(*sector.free, 721), np.arange(line.shape[1])
    row = (sector.rim(t) - s[0]) / (s[1] - s[0])
    low = row.astype(int)
    above, below = (
        _pick(line[i], np.array([[np.interp(x, at[j], count)] for x, j in zip(t, i)]))[:, 0] for i in (low, low + 1)
    )
    rim = above + (row - low)[:, None] * (below - above)
    run = np.append(0, np.linalg.norm(np.diff(rim, axis=0), axis=1).cumsum())
    beside = np.minimum(np.arange(cells), np.arange(cells)[::-1])
    cuts = np.cumsum(1 - 0.7 * np.exp(-beside / 1.5))
    return np.interp(cuts[:-1] / cuts[-1] * run[-1], run, np.linspace(0, 1, len(t)))


def _bay(sector, s, wide):
    """Both sides of a bay at distances s from the mouth, as points on lines from the middle of one arm to the next, and how far
    across the web each of its columns lies. wide is the number of columns across the web."""
    (outer, at), (inner, places) = sector.lines(s)
    last, count = outer.shape[1] - 1, np.arange(outer.shape[1])

    def find(values, line_at):
        return np.array([np.interp(v, a, count) for v, a in zip(values, line_at)])

    # Outside every valley keeps to one column. The others crowd toward the valleys, where the skin turns sharply. Where the sheet
    # is thin, the columns of the web begin where it comes free of the arm.
    valleys = np.sort(np.column_stack([place for place, *_ in sector.inner(s)]), axis=1)
    open_ = step((s - SHEET[3]) / (SHEET[4] - SHEET[3]))
    begin, end = (gaussian_filter1d(x, 3, mode="nearest") for x in web.hanging(outer, at, inner, places))
    begin, end = open_ * begin, 1 - open_ * (1 - end)
    knots = find(np.column_stack([begin, valleys, end]), at).T
    half, cells = HALF[0], [wide // (len(knots) - 1)] * (len(knots) - 1)
    first = np.zeros((len(s), 1))
    across = _spread(knots, cells, (CLOSE, CLOSE))[:, :-1]
    if wide > ACROSS:
        # Toward the rim they share out its length instead, or it would be a polygon. A narrow bay has enough of them.
        even = find(begin[:, None] + (end - begin)[:, None] * _shared(sector, s, outer, at, wide), at)
        across += step((s - EVEN[0]) / (EVEN[1] - EVEN[0]))[:, None] * (even - across)
    outside = np.hstack([first, _spread([0 * s, knots[0]], [half], (0, CLOSE)), across, knots[-1:].T])
    outside = np.hstack([outside, _spread([knots[-1], 0 * s + last], [half], (CLOSE, 0))])
    t = np.array([np.interp(c, count, a) for c, a in zip(across, at)])
    # Inside, the columns of the web lie right opposite those outside, or the two sides would cut through each other in a sharp
    # fold. Round the mouth, where there is flesh between them, they are even and also cover the sides of the arms.
    web_, sheet = step((s - SHEET[0]) / (SHEET[1] - SHEET[0])), step((s - SHEET[1]) / (SHEET[2] - SHEET[1]))
    one, two = find(np.zeros((len(s), 1)) + (0, 1), places).T
    more = (1 - web_) * np.maximum(LEAST * last - (two - one), 0) / 2
    low, high = one - more, two + more
    even, plain = _spread([low, high], [wide])[:, :-1], find(t, places)
    row, turns = sector.row(s), [one, *plain[:, cells[0] - 1 :: cells[0]].T, two]
    facing = _fold_by_fold(row, outer, knots, across, inner, turns)
    facing += open_[:, None] * (_opposite(row, outer, across, inner, one, two) - facing)
    below = even + web_[:, None] * (plain - even) + sheet[:, None] * (facing - plain)
    below, half = _in_order(below, low, high), HALF[1]
    inside = np.hstack([first, _spread([0 * s, low], [half], (0, CLOSE)), below, high[:, None]])
    inside = np.hstack([inside, _spread([high, 0 * s + last], [half], (CLOSE, 0))])
    return _pick(outer, outside), _pick(inner, inside), t


def _crossed(p, rounds=8):
    """For each cell of a grid of points whether it should be cut from its second to its fourth corner, not from the first to the
    third. A ridge that runs aslant over the columns looks like a saw where the cuts do not follow it, so each cell is cut the way
    that turns less against the cells around it."""
    a, b, c, d = p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]

    def normal(x, y, z):
        n = np.cross(y - x, z - x)
        return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)

    def turn(x, y):
        return np.arccos(np.clip((x * y).sum(-1), -1, 1)) ** 2

    one, two, three, four = normal(a, b, c), normal(a, c, d), normal(a, b, d), normal(b, c, d)
    # For both ways the triangles that lie above, to the right, below and to the left in the cell.
    ways = [np.stack([one, one, two, two]), np.stack([three, four, four, three])]
    own, out = (turn(one, two), turn(three, four)), np.zeros(a.shape[:2], bool)
    first = np.indices(out.shape).sum(0) % 2 == 0
    for i in range(rounds):
        now = np.pad(np.where(out[None, ..., None], ways[1], ways[0]), ((0, 0), (1, 1), (1, 1), (0, 0)))
        beside = np.stack([now[2, :-2, 1:-1], now[3, 1:-1, 2:], now[0, 2:, 1:-1], now[1, 1:-1, :-2]])
        cost = [mine + turn(way, beside).sum(0) for mine, way in zip(own, ways)]
        out = np.where(first == (i % 2 == 0), cost[1] < cost[0] - 1e-6, out)
    return out


def _faces(index, flip, points=None):
    """Two triangles for each cell of a grid of vertex numbers. With the points given, the cells are cut the way that suits
    them."""
    a, b, c, d = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
    f = np.stack([a, b, c, a, c, d], -1)
    if points is not None:
        f = np.where(_crossed(points[index])[..., None], np.stack([a, b, d, b, c, d], -1), f)
    f = f.reshape(-1, 3)
    return f[:, ::-1] if flip else f


def _split(few, many, own, flip):
    """Triangles between a row of vertices and the next one, which has more of them: number i goes on as number own[i]."""
    a, b, c, d = few[:-1], few[1:], many[own[1:]], many[own[:-1]]
    middle = many[own[:-1] + 1]
    f = np.vstack(
        [np.column_stack([a, b, middle]), np.column_stack([a, middle, d]), np.column_stack([b, c, middle])[c != middle]]
    )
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


def _begun(half, wide):
    """Which columns of a bay begin at the mouth and not where columns split."""
    return np.concatenate(
        [np.arange(half), half + np.arange(ACROSS) * (wide // ACROSS), half + wide + np.arange(half + 1)]
    )


def _closed(index):
    return np.concatenate([index, index[..., :1]], -1)


def _places(half, wide):
    """How far across its bay each column lies: 0 to 1 over half of the first arm, on to 2 over the web and to 3 over the arm on
    the other side."""
    return np.concatenate([np.arange(half) / half, 1 + np.arange(wide) / wide, 2 + np.arange(half + 1) / half])


def lay(start):
    """Vertices on the skin, triangles, the open edges outside and inside, and for each vertex its arm, its distance out, whether
    it lies on the inner side, the one with the suckers, and how far across its bay it lies, as _places() counts."""
    everyone, sectors = list(skeleton.arms().values()), web.sectors()
    units, ends = len(everyone), np.array([sector.rim(np.array([0, 1])) for sector in sectors])
    middles = [0.5 * (ends[k - 1, 1] + ends[k, 0]) for k in range(units)]
    # The rows lie closer together near the head, where the pleats begin, and toward the rim, where the web flares.
    gaps = np.interp(np.linspace(0, 1, ROWS - 1), (0, 0.06, 0.15, 0.6, 1), (0.45, 0.7, 1.15, 1.15, 0.6))
    r = np.append(0, gaps.cumsum())
    r, q = r / r[-1], np.linspace(0, 1, TIP_ROWS + 1)[1:, None]
    first, hidden = ((np.array(x) - start) / STRAIGHT for x in (INSIDE, HIDDEN))
    later = r[r > first[-1] + 0.01]
    rows = r[:, None], np.concatenate([first, later[later < hidden][::2], later[later >= hidden]])[:, None]
    split = [np.searchsorted(r[:, 0], (fine - start) / STRAIGHT) for r, fine in zip(rows, FINE)]
    wide = [ACROSS * (1 if k in NARROW else 2) for k in range(units)]
    begun = [[_begun(half, w) for w in wide] for half in HALF]
    sides, runs, rims, rim_runs = ([[], []], [[], []]), ([[], []], [[], []]), [], []
    for k, sector in enumerate(sectors):
        s = np.arange(start - 50, ends[k].max() + 120, 25.0)
        *both, t = _bay(sector, s, wide[k])
        rim = sector.rim(np.linspace(0, 1, wide[k] + 1)[1:-1])
        for _ in range(6):
            rim = sector.rim(_down(t, s, rim[None])[0])
        edge = []
        for side in (0, 1):
            u, r = np.linspace(0, 1, HALF[side] + 1), rows[side]
            one, two = middles[k], middles[(k + 1) % units]
            stop = np.concatenate([one + u * (ends[k, 0] - one), rim, ends[k, 1] + u * (two - ends[k, 1])])
            run = start + r * (STRAIGHT + step((r - 0.25) / 0.5) * (stop - start - STRAIGHT))
            parts = (begun[side][k], slice(None, split[side])), (np.arange(len(stop)), slice(split[side], None))
            for i, (columns, some) in enumerate(parts):
                runs[side][i].append(run[some][:, columns[:-1]])
                sides[side][i].append(_down(_filled(both[side][:, columns])[:, :-1], s, runs[side][i][-1]))
            edge.append(sides[side][1][-1][-2:, HALF[side] + 1 : HALF[side] + wide[k]])
        # The rim is round: its middle lies straight out from the last row, less and less so where it runs out beside an arm.
        edge = 0.5 * (edge[0] + edge[1])
        along = np.gradient(gaussian_filter1d(edge[1], 1, axis=0, mode="nearest"), axis=0)
        along /= np.linalg.norm(along, axis=1, keepdims=True)
        ahead = edge[1] - edge[0]
        ahead -= (ahead * along).sum(1, keepdims=True) * along
        room = np.linalg.norm(edge[1] - edge[1][[0, -1], None], axis=2).min(0)
        ahead *= (1 + 5 * step(room / 60))[:, None] / np.linalg.norm(ahead, axis=1, keepdims=True)
        rims.append(edge[1] + ahead)
        rim_runs.append(rim)

    # Number everything, then sew it together.
    v, unit, far, within, across, count = [], [], [], [], [], 0

    def number(points, run, k, inner, place=0.0):
        nonlocal count
        v.append(points.reshape(-1, 3)), far.append(np.ravel(run))
        for all_, value in ((unit, k), (within, inner), (across, place)):
            all_.append(np.broadcast_to(value, np.shape(run)).ravel())
        count += np.size(run)
        return np.arange(count - np.size(run), count).reshape(np.shape(run))

    grids = [
        [
            number(
                np.concatenate(p, 1),
                np.concatenate(n, 1),
                np.repeat(np.arange(units), [x.shape[1] for x in p])[None],
                side == 1,
                np.concatenate([_places(HALF[side], w)[c][:-1] for w, c in zip(wide, columns)])[None],
            )
            for p, n, columns in zip(sides[side], runs[side], (begun[side], [slice(None)] * units))
        ]
        for side in (0, 1)
    ]
    f, points = [], np.vstack(v)
    for side, (few, many) in enumerate(grids):
        begin = np.cumsum([0] + [2 * HALF[side] + w for w in wide])
        own = np.concatenate([b + columns[:-1] for b, columns in zip(begin, begun[side])] + [begin[-1:]])
        f += [_faces(_closed(g), side == 1, points) for g in (few, many)]
        f.append(_split(_closed(few[-1]), _closed(many[0]), own, side == 1))
    rim_at = [number(rims[k], rim_runs[k], k, True, 1 + np.arange(1, wide[k]) / wide[k]) for k in range(units)]
    for k, arm in enumerate(everyone):
        rim, ring = rim_at[k], []
        for side, last in enumerate(many[-1] for _, many in grids):
            half = HALF[side]
            here = sum(2 * half + w for w in wide[:k])
            edge = last[here + half + 1 : here + half + wide[k]]
            f.append(_faces(np.stack([edge, rim]), side == 1))
            ring.append(last[np.arange(here - half, here + half + 1)])
            # The corners where the rim meets the arms.
            corners = [(last[here + half], edge[0], rim[0]), (edge[-1], last[here + half + wide[k]], rim[-1])]
            f.append([c[::-1] if side else c for c in corners])
        loop = np.concatenate([ring[0], ring[1][::-1]])
        points, run = _tip(arm, np.vstack(v)[loop], np.concatenate(far)[loop], q)
        below = ((points - arm.at(run)) * arm.at(run, "out")).sum(-1) < 0.15 * arm.at(run, "tall")
        tube = np.vstack([loop, number(points, run, k, below)])
        f.append(_faces(_closed(tube), False))
        end = arm.at(np.array([arm.length - 5, arm.length]))
        cap = number((end[1] + 0.4 * (end[1] - end[0]))[None], np.array([arm.length]), k, True)[0]
        f.append(np.column_stack([tube[-1], np.roll(tube[-1], -1), np.full(tube.shape[1], cap)]))
        # Between the two sides of the arm the rim of each web ends in one more corner.
        f.append([(ring[0][-1], rim[0], ring[1][-1]), (ring[0][0], ring[1][0], rim_at[k - 1][-1])])
    f = np.vstack([np.asarray(part) for part in f])
    first = [few[0] for few, _ in grids]
    return np.vstack(v), f, *first, *(np.concatenate(x) for x in (unit, far, within, across))


def drawn(start, field, reach=380.0):
    """The finished skin of the arms and the web, with the same things as lay(). It begins on the skin of a field."""
    v, *rest, far, within, across = lay(start)
    near = np.flatnonzero(far < start + reach)
    share = 1 - step((far[near] - start - 60) / (reach - 60))
    v[near] += share[:, None] * (field.project(v[near], rounds=6) - v[near])
    return v, *rest, far, within, across
