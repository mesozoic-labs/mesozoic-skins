"""The flight feathers of the folded wings and of the tail, and the coverts in layers on them."""

from types import SimpleNamespace

import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, maximum_filter, maximum_filter1d
from scipy.spatial import cKDTree

from adult import ANGLES, FOREARM, HAND, JOINTS, SPINE, number, way
from body import rows
from coat import outline
from sculptkit.surface import step


class Fan:
    """The side of the folded wing as a height map: how far out it lies for every place in side view."""

    def __init__(self, body, arm, clear=3.0, spacing=4.0):
        self.low, self.spacing = np.array([-120.0, 40.0]), spacing
        x, z = np.arange(-120, 330, spacing), np.arange(40, 470, spacing)
        self.shape = (len(x), len(z))
        q = np.stack(np.meshgrid(x, z, indexing="ij"), -1).reshape(-1, 2)
        skin, sleeve = self._edge(body, q), self._edge(arm, q)
        # Clear of the body the wing leans in, so that its tip rests beside the leg.
        away = np.hypot(*(q - JOINTS["wrist"][[0, 2]]).T).reshape(self.shape)
        rest = JOINT_Y - 1.0 - 0.075 * np.maximum(away - 80, 0)
        under = np.maximum(np.where(np.isfinite(skin), skin + clear, rest), rest)
        for blur in (9, 6, 4):
            under = np.maximum(under, gaussian_filter(under, blur, mode="nearest"))
        self.quills = gaussian_filter(under, 3, mode="nearest") + 1.0
        over = np.maximum(self.quills + 2.4, np.where(np.isfinite(sleeve), sleeve + 0.8, 0))
        for blur in (5, 3):
            over = np.maximum(over, gaussian_filter(over, blur, mode="nearest"))
        self.coverts = gaussian_filter(over, 1.5, mode="nearest") + 0.6

    def _edge(self, field, q):
        """The outermost place of a field at each point of the side view, or nothing."""
        y = np.arange(0, 150, 3.0)
        p = np.stack([np.repeat(q[:, 0], len(y)), np.tile(y, len(q)), np.repeat(q[:, 1], len(y))], -1)
        d = field(p).reshape(len(q), len(y))
        inside = d < 0
        last = len(y) - 1 - np.argmax(inside[:, ::-1], 1)
        k = np.minimum(last, len(y) - 2)
        a, b = d[np.arange(len(q)), k], d[np.arange(len(q)), k + 1]
        out = y[k] + 3.0 * a / np.where(np.abs(a - b) < 1e-9, 1, a - b)
        return np.where(inside.any(1), out, np.nan).reshape(self.shape)

    def __call__(self, layer, x, z):
        """How far out the layer lies at places in side view, and its outward normal there."""
        grid = getattr(self, layer)
        at = np.stack([(np.asarray(x) - self.low[0]) / self.spacing, (np.asarray(z) - self.low[1]) / self.spacing])

        def sample(shift=(0, 0)):
            return map_coordinates(
                grid, at + np.array(shift, float).reshape(2, *[1] * (at.ndim - 1)), order=1, mode="nearest"
            )

        y = sample()
        gx = (sample((1, 0)) - sample((-1, 0))) / (2 * self.spacing)
        gz = (sample((0, 1)) - sample((0, -1))) / (2 * self.spacing)
        n = np.stack([-gx, np.ones_like(gx), -gz], -1)
        return y, n / np.linalg.norm(n, axis=-1, keepdims=True)


JOINT_Y = float(FOREARM(0.6)[1])


@njit(cache=True)
def _spread(p, f, along):
    """The cells of a map that triangles cover, and those a little beyond their edges: two numbers for each cell, the
    height of the triangle there, and the place along the feather."""
    low, high = np.empty((len(f), 2), np.int64), np.empty((len(f), 2), np.int64)
    for t in range(len(f)):
        for k in range(2):
            low[t, k] = int(np.floor(min(p[f[t, 0], k], p[f[t, 1], k], p[f[t, 2], k]))) - 1
            high[t, k] = int(np.ceil(max(p[f[t, 0], k], p[f[t, 1], k], p[f[t, 2], k]))) + 2
    room = ((high - low)[:, 0] * (high - low)[:, 1]).sum()
    at, height, place, n = np.empty((room, 2), np.int64), np.empty(room), np.empty(room), 0
    for t in range(len(f)):
        a, b, c = p[f[t, 0]], p[f[t, 1]], p[f[t, 2]]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        long = [np.hypot(d[0], d[1]) for d in (b - c, c - a, a - b)]
        if abs(area) < 0.3 * max(long):
            continue  # The thin edge of a closed feather. The faces beside it cover the same cells.
        more = [0.8 * d / abs(area) for d in long]
        for i in range(low[t, 0], high[t, 0]):
            for j in range(low[t, 1], high[t, 1]):
                u = ((b[0] - i) * (c[1] - j) - (b[1] - j) * (c[0] - i)) / area
                v = ((c[0] - i) * (a[1] - j) - (c[1] - j) * (a[0] - i)) / area
                w = 1 - u - v
                if u < -more[0] or v < -more[1] or w < -more[2]:
                    continue
                u, v, w = max(u, 0.0), max(v, 0.0), max(w, 0.0)
                u, v, w = u / (u + v + w), v / (u + v + w), w / (u + v + w)
                at[n, 0], at[n, 1] = i, j
                height[n] = u * a[2] + v * b[2] + w * c[2]
                place[n] = u * along[f[t, 0]] + v * along[f[t, 1]] + w * along[f[t, 2]]
                n += 1
    return at[:n, 0], at[:n, 1], height[:n], place[:n]


class Pile:
    """A height map of feathers that are laid on each other. Points are two places on the map and the height over it."""

    def __init__(self, low, high, cell=0.7):
        self.low, self.cell = np.array([*low, 0.0]), np.array([cell, cell, 1.0])
        self.height = np.full(np.ceil((np.asarray(high) - low) / cell).astype(int) + 1, -np.inf)

    def spread(self, p, f, along=None):
        """The cells under a feather, with its height and the place along it in each."""
        along = np.zeros(len(p)) if along is None else np.clip(along, 0, 1)
        i, j, z, s = _spread((p - self.low) / self.cell, np.ascontiguousarray(f), along)
        return (i, j), z, s

    def add(self, p, f):
        at, z, _ = self.spread(p, f)
        np.maximum.at(self.height, at, z)

    def lift(self, p, f, room=0.15):
        """How much a stiff feather has to rise so that it lies on the pile, with some room between them."""
        at, z, _ = self.spread(p, f)
        return max((self.height[at] + room - z).max(), 0.0)

    def cover(self, reach=6.0, soft=5.0):
        """A smooth surface that lies on the whole pile, as a function of places on the map."""
        empty = ~np.isfinite(self.height)
        near = distance_transform_edt(empty, return_distances=False, return_indices=True)
        cell = self.cell[0]
        over = maximum_filter(self.height[tuple(near)], int(2 * reach / cell) + 1)
        over = gaussian_filter(over, soft / cell)
        return lambda p: map_coordinates(over, ((p - self.low) / self.cell)[:, :2].T, order=1, mode="nearest")


def _shaft(root, heading, length, bend, points=36):
    """A shaft in side view that turns through bend degrees from its root to its tip."""
    s = np.linspace(0, 1, points)
    a = np.deg2rad(heading + bend * (s - 0.35))
    step_ = length / (points - 1) * np.column_stack([np.cos(a), np.sin(a)])
    return np.asarray(root, float) + np.vstack([[0, 0], np.cumsum((step_[1:] + step_[:-1]) / 2, axis=0)])


#: Rows of a straight flight feather, as shares of its length. They crowd where the outline turns, at root and tip.
ROWS = np.array([0, 0.04, 0.10, 0.19, 0.32, 0.47, 0.62, 0.75, 0.85, 0.92, 0.965, 0.99, 1.0])


def _rows(run, way, slack=0.12):
    """The rows of a flight feather that bends: so close that no straight piece leaves the shaft by more than slack.

    run is how far along the shaft places lie, and way its direction there.
    """
    bend = np.linalg.norm(np.gradient(way, run, axis=0), axis=1)
    s = np.linspace(0, 1, 241)
    straight = np.interp(s, (ROWS[1:] + ROWS[:-1]) / 2, 1 / np.diff(ROWS))
    many = np.maximum(straight, np.interp(s, run / run[-1], run[-1] * np.sqrt(bend / (8 * slack))))
    count = np.concatenate([[0], np.cumsum((many[1:] + many[:-1]) / 2 / 240)])
    return np.interp(np.linspace(0, count[-1], int(np.ceil(count[-1])) + 1), count, s)


def quill(line, up, width, lean, blunt=(0.30, 0.42), thickness=1.1, camber=0.02, most=None):
    """One closed flight feather with a round tip: its upper and its under side, joined at the edges.

    lean is the share of the width on the leading side. blunt says over which share of the length the leading and the
    trailing vane round off toward the tip. camber is how far the vane curves down toward its edges, as a share of the
    width. With much more of it the steeper edges of close neighbors would cut through each other. most is the greatest
    width that the trailing vane may have at each place along the line.
    """
    line, up = np.asarray(line, float), np.broadcast_to(np.asarray(up, float), np.shape(line))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    way_ = np.gradient(line, run, axis=0)
    s = _rows(run, way_)
    k = len(s)
    p, n, t = (np.column_stack([np.interp(s * run[-1], run, a[:, i]) for i in range(3)]) for a in (line, up, way_))
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = n - (n * t).sum(1, keepdims=True) * t
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    lead = np.cross(t, n)
    ahead, behind = (
        step(s, 0.02, 0.20) * np.maximum(1 - np.clip((s - 1 + r) / r, 0, 1) ** 2.3, 0) ** 0.56 for r in blunt
    )
    ahead, behind = lean * width * ahead + 0.4, (1 - lean) * width * behind + 0.4
    if most is not None:
        behind = np.minimum(behind, np.maximum(np.interp(s * run[-1], run, most), 0.4))
    v, uv = [], []
    for face, sign in ((0, 1), (1, -1)):
        for x in (-1.0, -0.5, 0.0, 0.5, 1.0):
            wide = ahead if x > 0 else behind
            half = 0.5 * thickness * (1.0 if x == 0 else 0.25) * (1 - 0.75 * s) * (abs(x) < 1) + 0.02
            v.append(
                p
                + lead * (x * wide)[:, None]
                + n * (-camber * width * (x * wide / width) ** 2 * 4 + sign * half)[:, None]
            )
            uv.append(np.column_stack([np.full(k, 0.25 + 0.24 * x + 0.5 * face), s]))
    index, f = np.arange(10 * k).reshape(-1, 10), []
    for start, turned in ((0, False), (5, True)):
        g = index[:, start : start + 5]
        a, b, c, d = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
        two = np.vstack([np.column_stack([a, d, c]), np.column_stack([a, c, b])])
        f.append(two[:, ::-1] if turned else two)
    for low, high, turned in ((0, 5, False), (4, 9, True)):
        a, b, c, d = index[:-1, low], index[1:, low], index[1:, high], index[:-1, high]
        two = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, d])])
        f.append(two[:, ::-1] if turned else two)
    for g, turned in ((index[0], True), (index[-1], False)):
        two = np.array([[g[i], g[i + 1], g[i + 6]] for i in range(4)] + [[g[i], g[i + 6], g[i + 5]] for i in range(4)])
        f.append(two[:, ::-1] if turned else two)
    return np.stack(v, 1).reshape(-1, 3), np.vstack(f), np.stack(uv, 1).reshape(-1, 2)


def remiges():
    """Root in side view, heading, length, width and leading share of every flight feather, from the elbow outward."""
    longest = number("wing", "longest_primary")
    lower, hand = ANGLES["lower"], ANGLES["hand"]
    out = []
    for share, width, base, angle in number("wing", "secondaries")[::-1]:
        t = 1 - base / number("arm", "ulna")
        root = FOREARM(t, -9.0)
        out.append(("s", root[[0, 2]], lower - angle, share * longest, width, 1 / 2.2))
    for share, width, ratio, base, angle in number("wing", "primaries"):
        root = HAND([base, -7.5 + 0.03 * base, 0])
        out.append(("p", root[[0, 2]], hand - angle, share * longest, width, 1 / (1 + ratio)))
    return out


def wing(fan, rng):
    """The left wing: flight feathers as closed blades, coverts on them as single sheets, and the surface they form."""
    blades, sheets, cover = [], {"greater": [], "median": [], "lesser": []}, []
    quills = remiges()
    coverts, layers = number("wing", "coverts"), number("wing", "layers")
    tilt, lower = np.tan(np.deg2rad(layers["roll"])), layers["primaries_lower"]

    def sheet(row, root, heading, length, width, over, lined=False, below=0.0, bend=-7.0, sink=1.6):
        """One covert. A lined one has a second face below, for places where the wing is seen from inside.

        over is its height on the surface of the coverts. Toward its tip it goes down by as much as below says.
        """
        x, s, f = outline("closed")
        line = _shaft(root, heading, length, bend)
        at = np.clip(s, 0, 1) * (len(line) - 1)
        i = np.minimum(at.astype(int), len(line) - 2)
        place = line[i] + (at - i)[:, None] * (line[i + 1] - line[i])
        ahead = line[i + 1] - line[i]
        ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
        down = np.column_stack([-ahead[:, 1], ahead[:, 0]])  # Across the feather, toward its leading edge.
        place = place + down * (x * width / 2)[:, None]
        y, _ = fan("coverts", place[:, 0], place[:, 1])
        y = y + over * (0.35 + 0.65 * s) - below * step(s, 0.05, 0.6) - sink * (s < 0.01)
        y = y + tilt * 0.8 * x * width / 2 - 0.018 * width * x**2
        sheets[row].append((np.column_stack([place[:, 0], y, place[:, 1]]), f, x, s, length, width, lined))

    for i, (kind, root, heading, length, width, lean) in enumerate(quills):
        length = length * rng.uniform(0.97, 1.03)
        # The secondaries lie so close in the folded wing that they may differ less, or they would cross.
        wild = 1.0 if kind == "p" else 0.4
        line = _shaft(root, heading + wild * rng.uniform(-1, 1), length, -9.0)
        y, n = fan("quills", line[:, 0], line[:, 1])
        path = np.column_stack([line[:, 0], y - lower * (kind == "p"), line[:, 1]])
        ahead = np.gradient(path, axis=0)
        ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
        lead = np.cross(ahead, n)
        up = n - tilt * lead
        blades.append(
            quill(path, up, width * rng.uniform(0.97, 1.03), lean, blunt=(0.24, 0.44) if kind == "p" else (0.17, 0.24))
        )
        cover.append(line[: 3 * len(line) // 4 : 3])  # As far as the greater coverts reach.
        name = "secondary" if kind == "s" else "primary"
        for row, over in (("greater", 0.2), ("median", 0.8)):
            share, wide, number_ = coverts[f"{row}_{name}"]
            for k in range(int(np.ceil(number_ - 0.2))):
                if rng.random() < number_ / np.ceil(number_ - 0.2):
                    shift = (k + 0.5 * (kind == "p")) * 5.0 + rng.normal(0, 0.4)
                    # Nothing stands out in front of the last primary.
                    shift = min(shift, 12.0 * (len(quills) - 2 - i) + 3.0)
                    slide = FOREARM.axis if kind == "s" else HAND.along
                    sheet(
                        row,
                        root + 3 * way(heading + 180)[[0, 2]] + shift * slide[[0, 2]] * 0.5,
                        heading + wild * rng.normal(0, 0.6),
                        share * length * rng.uniform(0.95, 1.05),
                        wide,
                        over,
                        lined=i > len(quills) - 6,
                        below=0.9 * lower * (kind == "p"),
                    )
    # One row of lesser coverts over their roots. The smaller ones in front of them belong to the coat of the arm.
    length, width = coverts["lesser"]
    for limb, reach in ((FOREARM, FOREARM.length), (None, 118.0)):
        # The feathers of the shoulder cover the elbow.
        for along in np.arange((0.20 if limb else 0.02) * reach, reach, 0.5 * width) + rng.normal(0, 0.6):
            # They are smallest at the wrist.
            small = np.interp(along if limb is None else reach - along, [0, 34], [0.62, 1.0])
            if limb is None:
                root = HAND([along, np.interp(along, [0, 118], [-5.5, -2.5]), 0])
                heading = ANGLES["hand"] - np.interp(along, [0, 118], [30, 14])
            else:
                root = limb(along / reach, -5.5)
                heading = ANGLES["lower"] - np.interp(along / reach, [0, 1], [150, 136])
            sheet(
                "lesser",
                root[[0, 2]],
                heading + rng.normal(0, 3),
                small * length * rng.uniform(0.92, 1.08),
                small * width * rng.uniform(0.95, 1.1),
                1.0,
                lined=limb is None and along > 60,
                below=0.9 * lower * step(along, 20, 60) * (limb is None),
            )
    blades, sheets, top = _piled(blades, sheets)
    x, z = np.moveaxis(np.array(cover), -1, 0)
    y = top(np.column_stack([x.ravel(), z.ravel(), 0 * x.ravel()])).reshape(x.shape)
    return blades, sheets, np.stack([x, y, z], -1)


def _piled(blades, sheets, lining=0.25, room=(0.2, 0.08), stretches=40):
    """Lay the feathers of a wing on each other, so that none passes through its neighbor where one sees it.

    Of the flight feathers the outermost lies lowest, and so in each row of coverts, which lie on them row by row. Each
    bends out only where it shows and lies too deep. room is how much then lies between two flight feathers or two
    coverts, and lining how far below a covert the second face lies that some have. Also returns the smooth surface over
    all of them.
    """
    pile, out = Pile((-160, 30), (345, 485)), np.array([0.0, 1.0, 0.0])
    order = [(v, f, uv[:, 1], room[0]) for v, f, uv in blades[::-1]]
    order += [(p, f, s, room[1] + lining * lined) for row in sheets.values() for p, f, _, s, *_, lined in row[::-1]]
    cells = [pile.spread(p[:, [0, 2, 1]], f, s) for p, f, s, _ in order]
    last = np.full(pile.height.shape, -1)
    for n, (at, _, _) in enumerate(cells):
        last[at] = n
    middle, laid = (np.arange(stretches) + 0.5) / stretches, []
    for n, ((p, _, along, least), (at, z, s)) in enumerate(zip(order, cells)):
        most, shows = np.zeros(stretches), last[at] == n
        part = np.minimum((s * stretches).astype(int), stretches - 1)
        np.maximum.at(most, part[shows], (pile.height[at] + least - z)[shows])
        most = gaussian_filter(maximum_filter1d(most, 7, mode="nearest"), 1.5, mode="nearest")
        np.maximum.at(pile.height, at, z + np.interp(s, middle, most))
        laid.append(p + np.interp(along, middle, most)[:, None] * out)
    flight = [(v, f, uv) for v, (_, f, uv) in zip(laid[len(blades) - 1 :: -1], blades)]
    coverts, rows_ = [], [c for row in sheets.values() for c in row[::-1]]
    for p, (_, f, x, s, length, width, lined) in zip(laid[len(blades) :], rows_):
        for low, faces in ((0.0, f), (lining, f[:, ::-1]))[: 1 + lined]:
            coverts.append((p - low * out, faces, x, s, length, width))
    return flight, coverts, pile.cover(2.0, 4.0)


def pressed(kinds, fan, left, right, soft=2.5):
    """Push the body's feathers in under the folded wings, so that none sticks through their flight feathers.

    Their heights are squeezed together below a limit, which rises with the distance from the wing. So they keep their
    order and their shape. left and right are the flight feathers of both wings, laid out as those of a left one.
    """
    lower = number("wing", "layers")["primaries_lower"]
    for side, blades in ((1, left), (-1, right)):
        under = cKDTree(np.vstack([b[0] for b in blades])[:, [0, 2]])
        deep = np.concatenate([np.full(len(b[0]), 2.2 + lower * (q[0] == "p")) for b, q in zip(blades, remiges())])
        for k in kinds:
            p = k.points.reshape(-1, 3)
            near = np.flatnonzero(
                (side * p[:, 1] > 30) & (p[:, 0] > -100) & (p[:, 0] < 300) & (p[:, 2] > 110) & (p[:, 2] < 440)
            )
            gap, blade = under.query(p[near][:, [0, 2]], distance_upper_bound=22.0)
            near, gap, blade = (a[np.isfinite(gap)] for a in (near, gap, blade))
            base = fan("quills", p[near, 0], p[near, 2])[0] - deep[blade] + 0.35 * np.maximum(gap - 4.0, 0) - soft
            above = np.maximum(side * p[near, 1] - base, 0)
            p[near, 1] -= side * (above - soft * (1 - np.exp(-above / soft)))
            k.points = p.reshape(k.points.shape)
    return kinds


def tail(body, rng, roll=8.0):
    """The feathers of the tail, one row on each side, their coverts, the surface of the first ones on the left, and how
    high the coverts reach above and below.

    They are laid down one after another, from the tip of the tail forward, and each is lifted just enough to lie on
    what is there already. So each feather lies on the one behind it, and at the tip the left ones lie on the right
    ones. The coverts lie on a smooth surface over all of them, and others on one below.
    """
    x, _, _, half = rows("tail")
    span = SPINE.tail_base - SPINE.tail_tip
    pairs, first, coverts = (number("tail_feathers", name) for name in ("pairs", "first_pairs", "coverts"))
    above, below = (Pile((SPINE(SPINE.tail_tip)[0] - 230, -130), (SPINE(SPINE.tail_base)[0], 130)) for _ in range(2))
    blades, places, before = [], [], np.random.default_rng(3)
    for i in reversed(range(len(pairs))):
        share, length, width, angle = pairs[i]
        u = SPINE.tail_base - share * span
        back, skin = -way(SPINE.angle(u)), np.interp(SPINE(u)[0], x, half)
        # Its root sits in the flesh, but its length counts from the skin.
        place, deep = SPINE(u, 1.0) + (0, 0.8 * skin, 0), 0.2 * skin / np.sin(np.deg2rad(1.05 * angle))
        tilt = np.tan(np.deg2rad(np.interp(share, [0.85, 1], [roll, 2.0])))
        lean = np.interp(share, [0, 0.88, 1], [1 / 3, 1 / 3, 0.5])
        # The first pairs stand off the tail more stiffly than those behind them.
        bent = np.interp(i, [0, 3], [0.20, 0.45])

        def shaft(length, turn, points=30, place=place, angle=angle, back=back, bent=bent):
            """A shaft that turns back toward its tip, and the way to its leading side."""
            a = np.deg2rad(angle * (1.10 - bent * np.linspace(0, 1, points)) + turn)
            ahead = np.cos(a)[:, None] * back + np.sin(a)[:, None] * np.array([0, 1.0, 0])
            path = np.vstack([[0, 0, 0], np.cumsum((ahead[1:] + ahead[:-1]) / 2, axis=0)])
            path = place + path * length / (points - 1)
            lead = np.cross(ahead, [0, 0, 1.0])
            return path, lead / np.linalg.norm(lead, axis=1, keepdims=True)

        for side in (-1, 1):
            turn, own = rng.normal(0, 0.6), rng.uniform(0.97, 1.03)
            line = shaft(length + deep, turn)[0]
            inside = (length + deep) * np.argmax(np.append(body(line) > 0, True)) / len(line)
            shown = first["shown"] + np.dot(first["more_for_each"], (i, i * i))
            path, lead = shaft(min(length * own + deep, inside + shown), turn)
            # Only the vanes of the last pair reach over the middle.
            most = path[:, 1] / lead[:, 1] + 99 * (i == len(pairs) - 1)
            v, f, uv = quill(
                path, [0, 0, 1.0] + tilt * lead, width * rng.uniform(0.97, 1.03), lean, (0.26, 0.40), 0.9, 0.012, most
            )
            v, f = _sagged(v) * (1, side, 1), f[:, ::side]
            v[:, 2] += above.lift(v, f)
            above.add(v, f), below.add(v * (1, 1, -1), f)
            blades.append((side, (v, f, uv)))
            # Between the first pairs stand more coverts, and before them two shorter and flatter ones, so that the rows
            # grow out of the coat and do not begin with an edge.
            for shift in (0,) if i >= first["pairs"] else (15.0, 0) if i else (15.0, 0, -13.0, -26.0):
                early, between = max(-shift, 0) / 26, max(shift, 0) / 15
                chance = rng if not early else before
                for row, (reach, wide, *over) in coverts.items():
                    reach = (1 - 0.35 * early - 0.08 * between) * reach
                    path, lead = shaft(
                        deep + reach * chance.uniform(0.93, 1.07), turn - 13 * early + chance.normal(0, 1.0)
                    )
                    places.append((side, row, path + shift * back, lead, reach, wide * width, over))
    covers, sheets_ = {1: above.cover(), -1: below.cover()}, []
    for side, row, path, lead, reach, width, over in places:
        low = -1 if row == "lower" else 1
        q, t, f = outline("closed")
        at = np.clip(t, 0, 1) * (len(path) - 1)
        k = np.minimum(at.astype(int), len(path) - 2)
        mid = path[k] + (at - k)[:, None] * (path[k + 1] - path[k])
        # Behind the end of the small coat they meet in the middle, where the left ones lie on the right ones.
        out = np.maximum(q * width / 2, (0.3 if side < 0 else -6.0) - mid[:, 1] / lead[k, 1])
        p = (mid + out[:, None] * lead[k]) * (1, side, 1)
        # Its tip lies on the next one behind it, and so does its inner side.
        rise = np.interp(t, [0, 1], over) - 0.07 * out - 0.012 * width * q**2
        rise += 0.5 * (side > 0) * step(-(mid + out[:, None] * lead[k])[:, 1], -4, 0)
        p[:, 2] = low * (covers[low](p) + np.maximum(rise, 0.1))
        sheets_.append((p, f[:, :: side * low], q, t, reach, width))
        (above if low > 0 else below).add(p * (1, 1, low), sheets_[-1][1])
    start = [(p[::5], lead[::5], width) for side, row, p, lead, _, width, _ in places if side > 0 and row == "long"]
    path, lead, width = start[-1]
    start = np.array([path + 0.5 * width * lead] + [path for path, *_ in start[-1:-9:-1]])
    start[..., 2] = (covers[1](start.reshape(-1, 3)) - covers[-1](start.reshape(-1, 3))).reshape(start.shape[:2]) / 2
    # From the root of the tail back, as the pairs are listed.
    lid = {1: above.cover(1.5, 1.5), -1: below.cover(1.5, 1.5)}
    return [[b for s, b in blades[::-1] if s == side] for side in (1, -1)], sheets_, start, lid


def _sagged(p):
    """The rows of the tail's feathers sag a little to both sides."""
    return p - np.array([0, 0, 5.0]) * ((np.maximum(np.abs(p[:, 1:2]) - 8.0, 0) / 42.0) ** 2)


def mirrored(pieces):
    """Feathers of the left side as they lie on the right: closed blades, or sheets with what is known of them."""
    return [(p * (1, -1, 1), f[:, ::-1], *rest) for p, f, *rest in pieces]


def sheets(singles):
    """Coverts grouped by shape as coat.lay() returns its feathers."""
    out = {}
    for p, f, across, along, length, width in singles:
        kind = out.setdefault(
            (len(p), tuple(f[0])),
            SimpleNamespace(points=[], faces=f, across=[], along=[], length=[], width=[], root=[]),
        )
        for name, value in (("points", p), ("across", across), ("along", along), ("length", length), ("width", width)):
            getattr(kind, name).append(value)
        kind.root.append(p[along < 0.01].mean(0))
    for kind in out.values():
        for name in ("points", "across", "along", "length", "width", "root"):
            setattr(kind, name, np.array(getattr(kind, name)))
    return list(out.values())


def joined(blades):
    """Closed blades as one mesh: vertices, faces, UVs, and each vertex's feather."""
    start = np.cumsum([0] + [len(v) for v, _, _ in blades])
    return (
        np.vstack([v for v, _, _ in blades]),
        np.vstack([f + k for (_, f, _), k in zip(blades, start)]),
        np.vstack([uv for *_, uv in blades]),
        np.repeat(np.arange(len(blades)), np.diff(start)),
    )
