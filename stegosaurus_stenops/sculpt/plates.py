"""The nineteen plates and the four spikes: thin blades and cones of horn, and the collar of skin at the foot of each.

A plate is a Cone of the kit with a small height: at every height it has a front and a rear edge and a thickness. Its
own frame has x ahead along its foot, y to the left of the animal, on plates of both sides, and z up.
"""

from functools import cache, cached_property

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, maximum_filter
from scipy.spatial import cKDTree

import body
import bones
from adult import SPEC, entries
from sculptkit import horns, mesh, surface
from sculptkit.field import Field
from sculptkit.frames import Frame
from sculptkit.surface import step

#: What horns.line() and horns.collar() of the kit do not take from the entry of a collar in adult.json: this module does.
OWN = ("plates", "over", "rises", "ridge", "sheet", "from", "reach")
#: The mesh of a plate: vertices round it and mm between two rows, for one of the smallest and for the largest, by height.
SIZES, ROUND, ROWS = (120, 600), (32, 44), (5.5, 12.0)
#: Folds beside a plate are laid by walking over its skin in steps of so many mm.
STEP = 3.0


@cache
def _back():
    """The skin of the back without its collars."""
    f = Field(1.0)
    body.add(f)
    return f


def _top(inside, z, one):
    """The height of the skin of the back in each row of places over the foot of a plate. inside tells which lie in it."""
    if inside[:, -1].any() or not inside.any(1).all():
        raise SystemExit(
            f"Plate {one.number} does not stand in the back: its foot lies above or far under the skin there"
        )
    return z[len(z) - 1 - inside[:, ::-1].argmax(1)]


def _skin_ends(one, rises):
    """Where the skin ends on a plate: as high over the back as adult.json says for its two sides and for its two ends.

    The back rises and falls along the foot of a plate. The line is given as horns.line() takes it.
    """
    turn, z = np.arange(8) * np.pi / 4, np.arange(-10, 200, 1.0)
    inside = _back()(one.place(one.cone(np.repeat(z, 8), np.tile(turn, len(z))))).reshape(-1, 8) < 0
    high = _top(inside.T, z, one)
    sides, ends = rises
    high = high + (sides + ends) / 2 - (sides - ends) / 2 * np.cos(2 * turn)
    tilt, saddle = (2 * (high * np.cos(k * turn)).mean() for k in (1, 2))
    return {"edge": high.mean(), "tilt": tilt, "saddle": saddle, "highest": 0}


class Faces:
    """Both faces of the scanned bone of a plate as maps in its frame: how warped the bone is and where it is thick.

    x runs ahead and z up, CELL mm between two places. The middle between the faces goes on smoothly beyond the bone.
    The maps begin UNDER cells below the foot. They are LEAST cells long and high, and larger for a bone that needs it.
    """

    CELL, UNDER, LEAST = 8.0, 8, (76, 96)

    def __init__(self, points, warp, number):
        x, y, z = points.T
        rear, front, high = np.ceil(
            (-x.min() / self.CELL, x.max() / self.CELL + 0.5, z.max() / self.CELL + 0.5)
        ).astype(int)
        need = 2 * max(rear, front), high + self.UNDER
        self.size = tuple(least if least >= cells else cells + 8 for least, cells in zip(self.LEAST, need))
        i, k = np.round(self._cells(x, z)).astype(int)
        if k.min() < 0:
            raise SystemExit(f"The bone of plate {number} reaches {-z.min():.0f} mm below its base in adult.json")
        low, high = np.full(self.size, np.inf), np.full(self.size, -np.inf)
        np.minimum.at(low, (i, k), y)
        np.maximum.at(high, (i, k), y)
        known = np.isfinite(low)
        low, high = np.where(known, low, 0), np.where(known, high, 0)
        # A small plate is no wider than a few cells: there the middle has to follow the bend of the bone more closely.
        small = np.ptp(z) < 260
        self.middle = self._spread((low + high) / 2, known, 2.0 if small else 4.5)
        across, up = np.meshgrid(*(np.arange(n) for n in self.size), indexing="ij")
        across, up = (across - self.size[0] / 2) * self.CELL / 200, (up - self.UNDER) * self.CELL / 600
        self.middle = self.middle + warp[0] * up**2 + warp[1] * across**2 + warp[2] * across * up
        # How far each face of the bone stands out from this middle. Horn is smoother than bone: it lies over the knobs.
        self.stands = [
            gaussian_filter(maximum_filter(np.where(known, far, 0), 3 if small else 5), 1.0 if small else 2.2)
            for far in (high - self.middle, self.middle - low)
        ]

    def _cells(self, x, z):
        return np.asarray(x) / self.CELL + self.size[0] / 2, np.asarray(z) / self.CELL + self.UNDER

    @staticmethod
    def _spread(values, known, soft):
        weight = sum(share * gaussian_filter(known.astype(float), soft * wide) for share, wide in ((1, 1), (1e-3, 4)))
        total = sum(share * gaussian_filter(values * known, soft * wide) for share, wide in ((1, 1), (1e-3, 4)))
        return total / np.maximum(weight, 1e-12)

    def at(self, values, x, z):
        """The value of a map at places of the plate."""
        return map_coordinates(values, self._cells(x, z), order=1, mode="nearest")


class Meshed(horns.Cone):
    """A plate as its mesh is laid.

    Vertices at even angles would lie far apart on its faces and crowd at its edges. Rows at even heights would cut off
    the corners of a broad top. So distances along it follow its outline where that runs more level than steep.
    """

    def __init__(self, cone):
        self.heights = cone.at
        level = (np.abs(np.diff(cone.center[:, 0] + way * cone.long)) for way in (1, -1))
        along = cone.at[0] + np.cumsum(np.maximum(np.diff(cone.at), 0.8 * np.maximum(*level)))
        super().__init__(np.append(cone.at[0], along), cone.center, cone.long, cone.high, cone.ahead, cone.up)

    def __call__(self, at, turn, out=0.0):
        return super().__call__(at, turn + 0.22 * np.sin(2 * turn), out)


class Grown(horns.Cone):
    """The cone of a plate, grown to the surface of its finished horn at the foot. The skin lies on this one.

    APART is mm between two heights at which the horn is felt, TURNS the number of directions there.
    """

    APART, TURNS = 6.0, 72

    def __init__(self, one):
        vars(self).update(vars(one.cone))
        self.first, out = one.c["edge"] - 90, np.arange(-12, 25, 1.0)
        level, turn = (
            np.arange(self.first, one.c["edge"] + 26, self.APART),
            np.arange(self.TURNS) * 2 * np.pi / self.TURNS,
        )
        places = one.cone(level[:, None, None], turn[None, :, None], out[None, None])
        inside = mesh.Solid(*one.mesh())(one.place(places.reshape(-1, 3))).reshape(places.shape[:3]) < 0
        far = np.where(inside.any(2), out[len(out) - 1 - inside[..., ::-1].argmax(2)] + 0.5, 0.0)
        far = gaussian_filter(far, (1, 1.5), mode=("nearest", "wrap"))
        self.far = np.concatenate([far, far[:, :1]], 1)

    def __call__(self, at, turn, out=0.0):
        at, turn, out = np.broadcast_arrays(np.asarray(at, float), turn, out)
        row = np.clip((at - self.first) / self.APART, 0, len(self.far) - 1)
        place = np.stack([row.ravel(), (turn / (2 * np.pi) * self.TURNS % self.TURNS).ravel()])
        return super().__call__(at, turn, out + map_coordinates(self.far, place, order=1).reshape(at.shape))


class Plate:
    """One plate: its cone, its frame, the numbers of the skin round its foot, and its mesh.

    The cone bends and twists from row to row as the bone does. The rest of its warp follows in the finished mesh.
    """

    def __init__(self, row):
        self.row, self.number = row, row["number"]
        ahead, up = np.array(row["ahead"], float), np.array(row["up"], float)
        if np.abs(np.array((ahead @ ahead, up @ up, ahead @ up)) - (1, 1, 0)).max() > 1e-3:
            raise SystemExit(f"ahead and up of plate {self.number} in adult.json need the length 1 and a right angle")
        rises = np.array(row["outline"], float)[:, 1]
        if not (rises.min() <= 0.01 * rises.max() and rises.max() > 0 and min(row["thickness"]) > 0):
            raise SystemExit(
                f"Plate {self.number} in adult.json needs an outline that rises from 0, and thicknesses above 0"
            )
        out = np.cross(up, ahead)
        self.side = 1 if row["base"][1] > 0 else -1
        self.place = Frame(np.array(row["base"], float), [ahead, out, up])
        self.kind = next((name for name, c in entries("collars").items() if self.number in c.get("plates", ())), None)
        name = next((name for name in bones.standing() if name.startswith(f"plate_{self.number:02d}")), None)
        if self.kind is None or name is None:
            raise SystemExit(f"Plate {self.number} needs a row in collars of adult.json and a bone in bones.npz")
        c = SPEC["collars"][self.kind]
        self.c = {k: v for k, v in c.items() if k not in OWN} | {"seed": self.number}
        self.bone = self.place.back(bones.points(*bones.standing()[name], 5.0))
        self.faces = Faces(self.bone, SPEC["blade"]["warp"].get(str(self.number), [0, 0, 0]), self.number)
        self.cone = self._cone()
        self.c |= _skin_ends(self, c["rises"])

    def _cone(self, count=60):
        """The outline as front and rear edge at many heights, thin at the top as it is in front and behind."""
        p, c = np.array(self.row["outline"], float), SPEC["blade"]
        top = p[:, 1].max()
        share = np.concatenate(
            [np.linspace(0.01, 0.9, count - 18), 0.9 + 0.095 * np.sin(np.linspace(0, np.pi / 2, 19))[1:]]
        )
        at, a, b, ends = share * top, p, np.roll(p, -1, 0), []
        for height in at:
            hit = (a[:, 1] > height) != (b[:, 1] > height)
            x = a[hit, 0] + (height - a[hit, 1]) / (b[hit, 1] - a[hit, 1]) * (b[hit, 0] - a[hit, 0])
            ends.append((x.min(), x.max()))
        rear, front = np.array(ends).T
        down = c["thins_over"][0 if top > 200 else 1]
        half = np.interp(share, (0, 0.5, 1), self.row["thickness"]) / 2
        half *= np.sqrt(np.clip(1 - (1 - np.clip((top - at) / down, 0, 1)) ** 2, 0.01, 1))
        middle, long = (front + rear) / 2, (front - rear) / 2
        across = np.linspace(-0.8, 0.8, 9)
        bent = self.faces.at(self.faces.middle, middle[:, None] + across * long[:, None], np.repeat(at[:, None], 9, 1))
        off, slope = bent.mean(1), (bent * across).sum(1) / (across**2).sum() / long
        off, slope = (gaussian_filter1d(q, 3, mode="nearest") for q in (off, slope))
        turn = np.arctan(slope)
        ahead = np.column_stack([np.cos(turn), np.sin(turn), 0 * turn])
        return horns.Cone(
            at,
            np.column_stack([middle, off, at]),
            long,
            half,
            ahead,
            np.column_stack([-ahead[:, 1], ahead[:, 0], 0 * turn]),
        )

    def _lived(self, v):
        """The blade as it has grown and worn: warped like its bone, swollen where that is thick, uneven at its edge."""
        c, cone, faces = SPEC["blade"], self.cone, self.faces
        x, y, z = v.T
        middle, ahead, long, half = (cone.there(name, z) for name in ("center", "ahead", "long", "high"))
        along = (x - middle[:, 0]) * ahead[:, 0] + (y - middle[:, 1]) * ahead[:, 1]
        flat = middle[:, 1] + along * ahead[:, 1]
        near = np.clip(np.abs(along) / long, 0, 1)  # 1 at the front and the rear edge.
        free, thin = step(z, self.c["edge"] - 5, self.c["edge"] + 60), step(1 - near, 0, 0.06)
        thin = thin * (1 - step(z, cone.at[-1] - 30, cone.at[-1] - 5))
        outer = np.clip((y - flat) / np.maximum(half, 1e-6), -1, 1)
        warped = faces.at(faces.middle, x, z)
        for sign, stands in zip((1, -1), faces.stands):
            lack = np.clip(
                faces.at(stands, x, z) + c["cover"] - half * np.sqrt(np.clip(1 - near**2, 0.05, 1)), 0, c["swells"]
            )
            y = y + sign * np.clip(sign * outer, 0, 1) * lack * thin
        y = y + (warped - flat) * step(z, self.c["edge"] - 40, self.c["edge"] + 60)
        # Wear runs along the edge: slow waves, and a few nicks that differ in front, behind and at the tip.
        rng, top = np.random.default_rng(300 + self.number), cone.at[-1]
        way = np.where(along > 0, z, 2 * top - z) / 1000
        worn = sum(size * np.sin(2 * np.pi * (way / wave + rng.uniform())) for wave, size in c["waves"])
        for _ in range(rng.integers(*c["nicks"]["count"], endpoint=True)):
            at, wide, deep = (
                rng.uniform(0.25, 1.75) * top / 1000,
                *(rng.uniform(*c["nicks"][k]) for k in ("wide", "deep")),
            )
            worn = worn + deep * np.exp(-(((way - at) / (wide / 1000)) ** 2))
        size = min(1.0, top / 350)
        edge = np.maximum(near**14, step(z, top - 45 * size, top))
        inward = -worn * size * free * edge
        inside = np.column_stack([along * near**14 / np.maximum(long, 1), 0.9 * step(z, top - 45 * size, top)])
        inside /= np.maximum(np.linalg.norm(inside, axis=1, keepdims=True), 1e-6)
        return np.column_stack([x + inward * inside[:, 0], y, z + inward * inside[:, 1]])

    def _over_knobs(self, v, f, cover=1.0, near=24.0):
        """Where a knob of the bone would still come out of the horn, the horn swells over it, broad and soft.

        Deeper than 25 mm under the edge of the skin the collar covers the bone.
        """
        p, cone = self.bone, self.cone
        away = p - cone.there("center", p[:, 2])
        along, out = ((away * cone.there(name, p[:, 2])).sum(1) for name in ("ahead", "up"))
        turn = np.arctan2(out / cone.there("high", p[:, 2]), along / cone.there("long", p[:, 2]))
        p = p[p[:, 2] > horns.line(self.c, turn) - 25]
        for _ in range(8):
            solid = mesh.Solid(v, f)
            far = solid(p) + cover
            p = p[far > -cover]  # The horn only grows. What is well covered stays covered.
            q, far = p[far[far > -cover] > 0], far[far > 0]
            if not len(q):
                break
            way = np.stack([solid(q + e) - solid(q - e) for e in np.eye(3)], 1)
            way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
            count = min(24, len(q))
            off, which = cKDTree(q).query(v, k=count, distance_upper_bound=2 * near)
            off, which = off.reshape(len(v), count), np.minimum(which.reshape(len(v), count), len(q) - 1)
            # Only the face on which the knob stands moves, or the other one would come to lie bare.
            same = np.clip((way[which] * surface.normals(v, f)[:, None]).sum(2), 0, 1)
            # The tip lies far beyond the bone, and the root deep in the skin. Both stay as they are.
            free = np.clip(np.minimum(cone.at[-1] - v[:, 2] - 3, v[:, 2] - v[:, 2].min()) / 20, 0, 1)
            push = far[which] * np.exp(-((off / near) ** 2)) * same * free[:, None]
            toward = (push[..., None] * way[which]).sum(1)
            v = v + push.max(1)[:, None] * toward / np.maximum(np.linalg.norm(toward, axis=1, keepdims=True), 1e-6)
        return v

    @cached_property
    def skin(self):
        """The surface on which the collar lies."""
        return Grown(self)

    def mesh(self):
        """The horn as a closed mesh. No knob of the bone comes out of it."""
        return self._sheath

    @cached_property
    def _sheath(self):
        blade, top, edge = Meshed(self.cone), self.cone.at[-1], horns.lowest(self.c)
        seen, root = np.interp((edge, edge - SPEC["blade"]["hidden"]), blade.heights, blade.at)
        around, apart = (np.interp(top, SIZES, size) for size in (ROUND, ROWS))
        v, f = horns.sheath(blade, self.place, seen, seen - root, 4 * round(around / 4), apart=(apart, 16), below=16)
        return self.place(self._over_knobs(self._lived(self.place.back(v)), f)), f


@cache
def plates():
    return {row["number"]: Plate(row) for row in SPEC["plates"]["rows"]}


class Spike:
    """One of the two left spikes. The right ones are mirrored."""

    def __init__(self, row, number):
        self.row, self.number, self.side = row, number, 0
        d, whole, leaves = np.array(row["direction"], float), row["length"], row["in_the_skin"]
        if abs(np.linalg.norm(d) - 1) > 1e-3:
            raise SystemExit(f"The direction of the {row['name']} spike in adult.json needs the length 1")
        if not (whole > leaves and min(*row["front_to_back"], *row["side_to_side"]) > 0):
            raise SystemExit(
                f"The {row['name']} spike in adult.json has to be longer than in_the_skin and wider than 0"
            )
        at = [leaves + share * (whole - leaves) for share in row["at"]]
        wide, high = np.array(row["front_to_back"], float), np.array(row["side_to_side"], float)
        mean = np.sqrt(wide * high)  # horns.bent() takes the middle of both widths, not the larger one.
        self.cone = horns.bent(
            row["base"],
            [(0, np.degrees(np.arctan2(d[2], d[0])))],
            [(0, np.degrees(np.arcsin(d[1])))],
            [(-10, 1.05 * mean[:2].max()), *zip(at, mean), (whole, 8)],
            [(0, high[0] / wide[0]), *zip(at, high / wide), (whole, 1.0)],
        )
        along, ahead, up = np.array(row["bow"], float).T  # The bone is no straight cone. Its horn follows it.
        for name, off in (("ahead", ahead), ("up", up)):
            self.cone.center += np.interp(self.cone.at, along, off)[:, None] * getattr(self.cone, name)
        self.place, self.skin, c = Frame((0, 0, 0)), self.cone, SPEC["collars"]["spikes"]
        self.kind = "spikes"
        self.c = {k: v for k, v in c.items() if k not in OWN}
        self.c |= {"edge": leaves + c["over"], "seed": 40 + number}

    def mesh(self):
        keel = self.row.get("keel")
        v, f = horns.sheath(
            self.cone, self.place, horns.lowest(self.c), 30, 34 if keel else 28, apart=(5, 16), below=16
        )
        return (self._keeled(v, *keel) if keel else v), f

    def _keeled(self, v, high, wide, until):
        """The front edge drawn out to a blunt keel, so many mm high and wide. It ends at a share of the free length.

        ahead of the cone points to the rear edge, so the front lies half a turn from it. The columns of vertices move
        together there: the keel is narrower than they stand apart on a plain horn.
        """
        at, ahead, up, _ = self.cone.find(v)
        long, tall = (self.cone.there(name, at) for name in ("long", "high"))
        free = (at - self.c["edge"]) / (self.cone.at[-1] - self.c["edge"])
        turn = np.arctan2(up / tall, ahead / long)
        on = np.hypot(up / tall, ahead / long) > 0.5  # Not the middle of the root.
        turn = turn + 0.62 * np.interp(free, (until, 1.5 * until), (1, 0)) * np.sin(turn)
        rise = (
            high
            * np.interp(free, (0, 0.06, 0.65 * until, until), (0, 1, 1, 0))
            * np.exp(-((tall * np.sin(turn) / wide) ** 2))
        )
        place = self.cone(at, turn) - (rise * (np.cos(turn) < 0))[:, None] * self.cone.there("ahead", at)
        return np.where((on & (free < 1.5 * until))[:, None], place, v)


@cache
def spikes():
    return [Spike(row, i) for i, row in enumerate(SPEC["spikes"]["rows"])]


def every():
    """Each plate and spike, the numbers of its collar, and the sides on which it stands: the spikes are pairs."""
    for one in (*plates().values(), *spikes()):
        yield one, SPEC["collars"][one.kind], (1, -1) if one.side == 0 else (1,)


def _ridge(f, one, c):
    """The thick skin in which a plate stands: a low soft ridge that runs on before and behind it and sinks in there.

    Without it the collar would rise from the back like a peg at both ends of the plate.
    """
    beyond, wide, high, blend = c["ridge"]
    edge = one.c["edge"]
    front, rear = (one.cone.there("center", edge)[0] + way * one.cone.there("long", edge) for way in (1, -1))
    x = np.concatenate([rear + beyond * np.array([-1, -0.5, 0]), np.linspace(rear, front, 7)[1:-1]])
    x = np.concatenate([x, front + beyond * np.array([0, 0.5, 1])])
    z = np.arange(-160, 240, 2.0)
    places = np.stack([np.repeat(x, len(z)), np.zeros(len(x) * len(z)), np.tile(z, len(x))], 1)
    top = _top(_back()(one.place(places)).reshape(len(x), -1) < 0, z, one)
    # Highest at both ends, where the collar would stand up like the end of a bar.
    ends = np.array((-14, 0.35 * high[1], high[1], 0.6 * high[1], high[0]))
    rise = np.full(len(x), high[0], float)
    rise[:5], rise[-5:] = ends, ends[::-1]
    rise -= blend / 4  # So much higher does the blend make two surfaces that meet.
    line = np.column_stack([x, 0 * x, gaussian_filter1d(top, 0.8, mode="nearest") + rise - wide])
    one.place.on(f).tube(line, wide, blend=blend, side=1)


def skin_line(one, count=160):
    """So many places on the line where the skin ends on a plate or on a left spike."""
    turn = np.linspace(0, 2 * np.pi, count)
    return one.place(one.skin(horns.line(one.c, turn), turn))


def _folds(f, one):
    """Skin bunches up round the foot of a plate, in a few folds that fade and break up.

    horns.wrinkles() of the kit looks for the skin beside the horn. Here it soon leaves the horn and runs out into the
    back, so each fold lies at its distance from the edge of the skin as measured over the skin. It fades before it
    comes to the foot of the next plate, or it would climb that one and end there in a knot.
    """
    h, c, cone, rng = one.place.on(f), one.c, one.skin, np.random.default_rng(600 + one.number)
    long, high = (cone.there(name, c["edge"]) for name in ("long", "high"))
    fan = np.arctan(np.tan(np.deg2rad(np.arange(-75, 76, 15))) * high / long)  # Even steps round the two narrow ends.
    turn = np.concatenate([fan % (2 * np.pi), fan + np.pi, np.linspace(0, 2 * np.pi, 41)])
    turn = np.unique(turn.round(4))
    edge = horns.line(c, turn) - 3
    foot, inner = cone(edge, turn), cone(edge, turn, -0.7 * high)
    away = (foot - inner) / np.linalg.norm(foot - inner, axis=1, keepdims=True)
    walked = [h.trace(inner, away, reach=60)]
    for _ in range(int(1.3 * max((back for back, *_ in c["wrinkles"]), default=0) / STEP) + 1):
        normal = h.normal(walked[-1])
        way = away - (0, 0, 0.6)
        way = way - (way * normal).sum(1, keepdims=True) * normal
        way = way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
        walked.append(h.trace(walked[-1] + STEP * way, normal, reach=12))
    walked = np.array(walked)
    others = cKDTree(np.vstack([skin_line(other) for other in plates().values() if other is not one]))
    for back, width, depth in c["wrinkles"]:
        at = np.clip((back - 3 + horns.uneven(rng, turn, (2, 3, 5), 0.12 * back)) / STEP, 0, len(walked) - 1.001)
        low, share = at.astype(int), (at % 1)[:, None]
        which = np.arange(len(turn))
        points = (1 - share) * walked[low, which] + share * walked[low + 1, which]
        fade = np.clip(0.7 + horns.uneven(rng, turn, (1, 2, 3), 0.4), 0, 1.2)
        fade = fade * (1 - step(np.abs(np.cos(turn)), 0.72, 0.97))  # None round the narrow ends: all lines meet there.
        fade = fade * step(others.query(one.place(points))[0], 12, 34)
        h.crease(points, width, depth * fade, 1, sharp=0.25)


def add_collars(f):
    """First the skin round all of them, then its wrinkles, which a coarse preview could not show."""
    for one, c, _ in every():
        if "ridge" in c:
            _ridge(f, one, c)
    for one, c, sides in every():
        horns.collar(one.place.on(f), one.skin, one.c, sides, sheet=c["sheet"])
    if f.grain > 3:
        return
    for one, c, sides in every():
        if one.side:
            _folds(f, one)
        else:
            horns.wrinkles(one.place.on(f), one.skin, one.c, sides, inside=c["from"], reach=c["reach"])


def edges():
    """Places on the line where the skin ends on each plate and each spike. It needs small triangles."""
    return np.vstack([skin_line(one) * (1, side, 1) for one, _, sides in every() for side in sides])
