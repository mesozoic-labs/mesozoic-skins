"""The flight feathers of the folded wings and of the tail, and the coverts in layers on them."""

from types import SimpleNamespace

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

import plumage
from adult import ANGLES, FOREARM, HAND, JOINTS, SPINE, number, way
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


def _shaft(root, heading, length, bend, points=12):
    """A shaft in side view that turns through bend degrees from its root to its tip."""
    s = np.linspace(0, 1, points)
    a = np.deg2rad(heading + bend * (s - 0.35))
    step_ = length / (points - 1) * np.column_stack([np.cos(a), np.sin(a)])
    return np.asarray(root, float) + np.vstack([[0, 0], np.cumsum((step_[1:] + step_[:-1]) / 2, axis=0)])


#: Rows of a flight feather, as shares of its length. They crowd toward the root and the tip, where the outline turns.
ROWS = np.array([0, 0.04, 0.10, 0.19, 0.32, 0.47, 0.62, 0.75, 0.85, 0.92, 0.965, 0.99, 1.0])


def quill(line, up, width, lean, blunt=(0.30, 0.42), thickness=1.1, camber=0.02):
    """One closed flight feather, laid out like the kit's feathers.blade() but with a rounder tip.

    lean is the share of the width on the leading side. blunt says over which share of the length the leading and the
    trailing vane round off toward the tip. camber is how far the vane curves down toward its edges, as a share of the width.
    With much more of it the steeper edges of close neighbors would cut through each other.
    """
    line, up = np.asarray(line, float), np.broadcast_to(np.asarray(up, float), np.shape(line))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    s, k = ROWS, len(ROWS)
    p, n = (np.column_stack([np.interp(s * run[-1], run, a[:, i]) for i in range(3)]) for a in (line, up))
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = n - (n * t).sum(1, keepdims=True) * t
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    lead = np.cross(t, n)
    ahead, behind = (
        step(s, 0.02, 0.20) * np.maximum(1 - np.clip((s - 1 + r) / r, 0, 1) ** 2.3, 0) ** 0.56 for r in blunt
    )
    v, uv = [], []
    for face, sign in ((0, 1), (1, -1)):
        for x in (-1.0, -0.5, 0.0, 0.5, 1.0):
            wide = width * (lean * ahead if x > 0 else (1 - lean) * behind) + 0.4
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
    """Root in side view, heading, length, width and leading share of every flight feather, from the elbow to the finger."""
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
    """The left wing: flight feathers as closed blades, the coverts on them as single sheets, and the surface they form."""
    blades, sheets, cover = [], [], []
    quills = remiges()
    coverts, layers = number("wing", "coverts"), number("wing", "layers")
    tilt, lower = np.tan(np.deg2rad(layers["roll"])), layers["primaries_lower"]

    def sheet(root, heading, length, width, over, lined=False, below=0.0, bend=-7.0, sink=1.6):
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
        for low, faces in ((0.0, f), (0.25, f[:, ::-1]))[: 1 + lined]:
            sheets.append((np.column_stack([place[:, 0], y - low, place[:, 1]]), faces, x, s, length, width))

    for i, (kind, root, heading, length, width, lean) in enumerate(quills):
        length = length * rng.uniform(0.985, 1.015)
        line = _shaft(root, heading + rng.normal(0, 0.5), length, -9.0)
        y, n = fan("quills", line[:, 0], line[:, 1])
        path = np.column_stack([line[:, 0], y - lower * (kind == "p"), line[:, 1]])
        ahead = np.gradient(path, axis=0)
        ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
        lead = np.cross(ahead, n)
        up = n - tilt * lead
        blades.append(
            quill(path, up, width * rng.uniform(0.97, 1.03), lean, blunt=(0.24, 0.44) if kind == "p" else (0.17, 0.24))
        )
        near = line[: len(line) // 2]
        cover.append(np.column_stack([near[:, 0], fan("coverts", near[:, 0], near[:, 1])[0], near[:, 1]]))
        name = "secondary" if kind == "s" else "primary"
        for row, over in (("greater", 0.4), ("median", 1.5)):
            share, wide, number_ = coverts[f"{row}_{name}"]
            for k in range(int(np.ceil(number_ - 0.2))):
                if rng.random() < number_ / np.ceil(number_ - 0.2):
                    shift = (k + 0.5 * (kind == "p")) * 5.0 + rng.normal(0, 0.4)
                    # Nothing stands out in front of the last primary.
                    shift = min(shift, 12.0 * (len(quills) - 2 - i) + 3.0)
                    slide = FOREARM.axis if kind == "s" else HAND.along
                    sheet(
                        root + 3 * way(heading + 180)[[0, 2]] + shift * slide[[0, 2]] * 0.5,
                        heading + rng.normal(0, 0.6),
                        share * length * rng.uniform(0.95, 1.05),
                        wide,
                        over,
                        lined=i > len(quills) - 6,
                        below=0.9 * lower * (kind == "p"),
                    )
    # One row of lesser coverts over their roots. The smaller ones in front of them belong to the coat of the arm.
    length, width = coverts["lesser"]
    for limb, reach in ((FOREARM, FOREARM.length), (None, 118.0)):
        for along in np.arange(0.02 * reach, reach, 0.5 * width) + rng.normal(0, 0.6):
            # They are smallest at the wrist.
            small = np.interp(along if limb is None else reach - along, [0, 34], [0.62, 1.0])
            if limb is None:
                root = HAND([along, np.interp(along, [0, 118], [-5.5, -2.5]), 0])
                heading = ANGLES["hand"] - np.interp(along, [0, 118], [30, 14])
            else:
                root = limb(along / reach, -5.5)
                heading = ANGLES["lower"] - np.interp(along / reach, [0, 1], [150, 136])
            sheet(
                root[[0, 2]],
                heading + rng.normal(0, 3),
                small * length * rng.uniform(0.92, 1.08),
                small * width * rng.uniform(0.95, 1.1),
                2.2,
                lined=limb is None and along > 60,
                below=0.9 * lower * step(along, 20, 60) * (limb is None),
            )
    return blades, sheets, np.array(cover)


def pressed(kinds, fan, blades, soft=2.5):
    """Push the body's feathers in under the folded wing, so that none sticks through its flight feathers.

    Their heights are squeezed together below a limit, which rises with the distance from the wing. So they keep their
    order and their shape.
    """
    under = cKDTree(np.vstack([b[0] for b in blades])[:, [0, 2]])
    lower = number("wing", "layers")["primaries_lower"]
    deep = np.concatenate([np.full(len(b[0]), 2.2 + lower * (q[0] == "p")) for b, q in zip(blades, remiges())])
    for k in kinds:
        p = k.points.reshape(-1, 3)
        near = np.flatnonzero(
            (np.abs(p[:, 1]) > 30) & (p[:, 0] > -100) & (p[:, 0] < 300) & (p[:, 2] > 110) & (p[:, 2] < 440)
        )
        gap, blade = under.query(p[near][:, [0, 2]], distance_upper_bound=22.0)
        near, gap, blade = (a[np.isfinite(gap)] for a in (near, gap, blade))
        base = fan("quills", p[near, 0], p[near, 2])[0] - deep[blade] + 0.35 * np.maximum(gap - 4.0, 0) - soft
        above = np.maximum(np.abs(p[near, 1]) - base, 0)
        p[near, 1] -= np.sign(p[near, 1]) * (above - soft * (1 - np.exp(-above / soft)))
        k.points = p.reshape(k.points.shape)
    return kinds


def tail(body, rng, roll=8.0):
    """The left row of the tail's feathers, each lying on the one behind it, and the coverts above and below their roots.

    The row begins under the coat of the tail's root: only the tip of the first feather shows, and more of each one after it.
    """
    blades, sheets = [], []
    x, top, low, half = plumage.rows("tail")
    span = SPINE.tail_base - SPINE.tail_tip
    tilt = np.tan(np.deg2rad(roll))
    first = number("tail_feathers", "first_pairs")
    for i, (share, length, width, angle) in enumerate(number("tail_feathers", "pairs")):
        u = SPINE.tail_base - share * span
        place = SPINE(u, 1.0)
        out = 0.55 * np.interp(place[0], x, half)
        s = np.linspace(0, 1, 12)
        angle = angle * np.interp(i, [0, first["pairs"] - 1], [first["angle_share"], 1])
        a = np.deg2rad(angle * (1.10 - 0.35 * s) + rng.normal(0, 0.6))
        back = -way(SPINE.angle(u))
        ahead = np.cos(a)[:, None] * back + np.sin(a)[:, None] * np.array([0, 1.0, 0])
        way_ = np.vstack([[0, 0, 0], np.cumsum((ahead[1:] + ahead[:-1]) / 2, axis=0)]) / 11
        # How much of it lies inside the coat, and how much may show.
        far = np.linspace(0, 1, 60)[:, None] * np.array([way_[-1]]) * length
        inside = length * np.argmax(np.append(body(place + (0, out, 0) + far) > 0, True)) / 60
        shown = first["tip_beyond_coat"] + first["more_for_each"] * i
        length = min(length, inside + shown) * rng.uniform(0.97, 1.03)
        # The last pair runs almost straight back, so its roll cannot bring it under the one before.
        path = place + (0, out, -1.5 * (share == 1)) + way_ * length
        up = np.broadcast_to([0, 0, 1.0], path.shape)
        lead = np.cross(ahead, up)
        lead /= np.linalg.norm(lead, axis=1, keepdims=True)
        up = up + tilt * lead
        lean = np.interp(share, [0, 0.88, 1], [1 / 3, 1 / 3, 0.5])
        blades.append(quill(path, up, width * rng.uniform(0.97, 1.03), lean, blunt=(0.26, 0.40)))
        # Coverts lie on the blade's own surface, one kind above it and one below.
        for part, wide, over in ((0.52, 0.95, 1.3), (0.30, 0.85, 2.4), (0.44, 0.95, -1.3)):
            q, t, f = outline("closed")
            reach = part * length * rng.uniform(0.94, 1.06)
            if reach < inside + 4:
                continue  # The coat covers this place.
            at = np.clip(t, 0, 1) * reach / length * 11
            k = np.minimum(at.astype(int), 10)
            mid = path[k] + (at - k)[:, None] * (path[k + 1] - path[k])
            shift = (q * wide * width / 2)[:, None]
            height = over * (0.5 + 0.5 * t) - np.sign(over) * 0.02 * width * q**2
            p = mid + shift * lead[k] + height[:, None] * up[k]
            sheets.append((p, f if over > 0 else f[:, ::-1], q, t, reach, wide * width))
    # The rows sag a little to both sides. All feathers follow one surface, so each still lies on the next one.
    for p, *_ in blades + sheets:
        p[:, 2] -= 5.0 * (np.maximum(p[:, 1] - 8.0, 0) / 42.0) ** 2
    return blades, sheets


def sheets(singles):
    """Coverts of both sides, grouped by shape as coat.lay() returns its feathers."""
    out = {}
    for p, f, across, along, length, width in singles:
        for side in (1, -1):
            key = (len(p), side, tuple(f[0]))
            kind = out.setdefault(
                key, SimpleNamespace(points=[], faces=f[:, ::side], across=[], along=[], length=[], width=[], root=[])
            )
            kind.points.append(p * (1, side, 1))
            kind.root.append(p[along < 0.01].mean(0) * (1, side, 1))
            for name, value in (("across", across), ("along", along), ("length", length), ("width", width)):
                getattr(kind, name).append(value)
    for kind in out.values():
        for name in ("points", "across", "along", "length", "width", "root"):
            setattr(kind, name, np.array(getattr(kind, name)))
    return list(out.values())


def both(blades):
    """Closed blades of the left side and their mirror images, as one mesh: vertices, faces, UVs, and each vertex's feather."""
    v, f, uv, owner, start = [], [], [], [], 0
    for side in (1, -1):
        for bv, bf, buv in blades:
            v.append(bv * (1, side, 1)), f.append((bf if side == 1 else bf[:, ::-1]) + start), uv.append(buv)
            owner.append(np.full(len(bv), len(owner)))
            start += len(bv)
    return np.vstack(v), np.vstack(f), np.vstack(uv), np.concatenate(owner)
