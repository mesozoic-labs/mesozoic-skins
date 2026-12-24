"""What kind of skin covers each place of the hide: how large its scales are, how high they stand, how wide its grooves.

adult.json lists the regions with their numbers. Here each gets a soft patch of its own, laid over the ones before it.
The patches follow from the lines of the animal, never from the mesh, so they move along when the form changes.
"""

from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

import body
import face
import horn
from sculptkit import surface
from sculptkit.field import Field
from sculptkit.pattern import noise
from sculptkit.surface import step
from spec import SPEC, head_frame, joint

TABLE = SPEC["skin"]["regions"]
NAMES = list(TABLE)
#: What each region gives: name of the value, and how it is mixed where two regions meet. Lengths mix by their ratio.
LENGTHS = ("size", "dome", "plate", "groove", "large", "apart")
SHARES = {"domes": 0.0, "dense": 0.0, "long": 1.0}  # With what counts where a region gives none.
#: The regions of the face, without the jaw.
FACE = (
    "cheek and cheek horn base", "snout behind the beak", "edge of the skin at the beak", "hollow of the nose",
    "upper rim of the eye socket", "round the nostril", "eyelids", "round the ear", "foot of the horns",
)  # fmt: skip


#: The direction in which the upper side of the frill looks on the left, in the skull frame.
OVER = np.array((0.5, 0.5, 0.7)) / np.linalg.norm((0.5, 0.5, 0.7))


def _window(x, low, rise, fall, high):
    """0 outside low and high, 1 between rise and fall."""
    return step(x, low, rise) * (1 - step(x, fall, high))


def _profile():
    """The lowest and the highest line of neck, trunk and tail from the side: x, z below, z above."""
    neck = body.NECK[body.NECK[:, 0] > 2000]
    neck = np.column_stack([neck[:, 0], neck[:, 1] - neck[:, 4], neck[:, 1] + neck[:, 3]])
    return np.vstack([body.TRUNK[body.TRUNK[:, 0] < 1900][:, [0, 2, 3]], neck])


class Places:
    """Where points of the skin lie on the animal. Both sides count as the left one."""

    def __init__(self, points, normals):
        side, self.there = np.where(points[:, 1] < 0, -1.0, 1.0), points
        self.p, self.n = points * np.column_stack([1 + 0 * side, side, 1 + 0 * side]), normals.copy()
        self.n[:, 1] *= side
        self.x, self.y, self.z = self.p.T
        x, low, high = _profile().T
        low, high = np.interp(self.x, x, low), np.interp(self.x, x, high)
        #: 0 at the belly, 1 at the ridge of the back.
        self.height = (self.z - low) / (high - low)
        trunk = Field(20.0)
        body.add(trunk)
        #: How far outside neck, trunk and tail in mm: on the limbs and the head.
        self.free = trunk(points)
        frame = head_frame()
        self.head = frame.back(self.p)
        #: Distance in mm to the edge of the skin round the nearest horn.
        self.horn = cKDTree(np.vstack([horn.foot(name) for name in horn.CONES])).query(self.head, workers=2)[0]
        #: Above 0 on the upper side of the frill, below 0 on its under side.
        self.over = self.n @ frame.turn(OVER)


def _limbs(q):
    """How much a place belongs to the hind leg and to the arm, free of the trunk."""
    below = 1 - step(q.height, -0.06, 0.02)
    leg, arm = (np.maximum(step(q.free, *wide), below) * (1 - step(q.z, 1900, 2150)) for wide in ((15, 130), (5, 230)))
    return leg * (1 - step(q.x, 700, 900)), arm * _window(q.x, 900, 1100, 2150, 2300)


def _thigh(q):
    """The outside of the thigh between its front and its rear edge."""
    grid = np.array(SPEC["thigh_muscles"]["grid"], float)
    z, front, rear = grid[:, :, 2].mean(1)[::-1], grid[::-1, 0, 0], grid[::-1, -1, 0]
    share = (q.x - np.interp(q.z, z, rear)) / (np.interp(q.z, z, front) - np.interp(q.z, z, rear))
    return _window(share, -0.12, 0.14, 0.86, 1.12) * _window(q.z, 900, 1100, 1780, 2140) * step(q.n[:, 1], -0.25, 0.15)


def _web(q, name, more=0):
    """The loose skin of a web: before the thigh, or behind the arm."""
    web = SPEC["folds"][name]
    grid = np.vstack([*web["grid"], *web.get("edges", {}).values()]).astype(float)
    low, high = grid.min(0) - more, grid.max(0) + more
    return (
        _window(q.x, low[0] - 60, low[0] + 90, high[0] - 90, high[0] + 90)
        * _window(q.z, low[2] - 90, low[2] + 20, high[2] - 130, high[2] + 60)
        * step(q.y, 330, 470)
    )


def _near(points, place, inside, outside):
    return 1 - step(np.linalg.norm(points - np.asarray(place, float), axis=1), inside, outside)


def eye_ring(q):
    """Distance in mm from the line of sight, for places in front of the eye."""
    out = face.EYE_AXIS / np.linalg.norm(face.EYE_AXIS)
    away = q.head - face.EYE
    along = away @ out
    return np.where(along > -20, np.linalg.norm(away - along[:, None] * out, axis=1), 1e3)


def patches(q):
    """The soft patch of each region, in the order in which they are laid over each other."""
    hind, arm = _limbs(q)
    x, y, z, height, n = q.x, q.y, q.z, q.height, q.n
    hx, hz = q.head[:, 0], q.head[:, 2]
    down = step(-n[:, 2], 0.45, 0.8)
    knee, crook = joint("knee"), np.array((1560.0, 480, 880))
    cloak = -930 - 0.36 * np.clip(560 - hz, -200, 500)  # The front border of the frill, from the horn to the ear.
    on_head = step(hx, -1180, -1000)
    ring, rim = eye_ring(q), _from_rim(q)
    upper, under = _frill(q, rim)
    vent, side = SPEC["folds"]["vent"], q.head[:, [0, 2]]
    behind = np.hypot(x - np.clip(x, vent["to"], vent["from"]), y)  # How far from the slit, seen from below.
    beak = np.minimum(*(surface.from_segments(side, line[:-1], line[1:])[0].min(1) for line in horn.SEAMS))
    hollow = (side - (-445, 252)) @ np.array([[0.95, 0.31], [-0.31, 0.95]]) / (165, 80)
    return {
        "back and upper flank": np.ones(len(x)),
        "middle line of the back": 1 - step(y, 45, 130),
        "lower flank": 1 - step(height, 0.20, 0.46),
        "belly": step(-n[:, 2], 0.30, 0.78) * (1 - step(height, 0.12, 0.30)),
        "neck top and shoulder": step(x, 1150, 1550) * step(height, 0.22, 0.45),
        "neck side": step(x, 1760, 2120) * (1 - step(height, 0.60, 0.86)),
        "hip": _window(x, -930, -680, -60, 240) * step(height, 0.55, 0.80),
        "rump and tail root": _window(x, -1480, -1180, -560, -260)
        * step(height, 0.10, 0.34)
        * (1 - step(height, 0.62, 0.85) * step(x, -900, -650)),
        "middle of the tail": 1 - step(x, -1430, -1090),
        "end of the tail": 1 - step(x, -2360, -2040),
        "under side of the tail": down * (1 - step(x, -900, -640)),
        "round the vent": (1 - step(behind, 70, 260)) * step(-n[:, 2], 0.05, 0.4),
        "outer thigh": _thigh(q),
        "web before thigh and groin": np.maximum(
            _web(q, "knee_web"), hind * step(-n[:, 1], 0.0, 0.45) * step(z, 720, 900) * (1 - step(z, 1500, 1800))
        ),
        "shin": hind * (1 - step(z, 800, 1010)),
        "knee": _near(np.column_stack([x, z]), knee[[0, 2]] + (70, -50), 150, 320) * step(q.free, 10, 90),
        "ankle": hind * (1 - step(z, 370, 580)),
        "top of the foot and toes": hind * (1 - step(z, 170, 430)),
        "upper arm": arm * (1 - step(z, 1180, 1430)),
        "forearm": arm * (1 - step(z, 740, 900)),
        "armpit and inside of the elbow": np.maximum(
            _near(q.p, crook, 90, 360), arm * step(-n[:, 1], -0.05, 0.4) * _window(z, 740, 860, 1250, 1450)
        ),
        "web behind the arm": _web(q, "arm_web", 40) * (1 - step(q.free, 60, 130)),
        "back of the hand": arm * (1 - step(z, 190, 450)),
        "sole": (1 - step(z, 4, 16)) * step(-n[:, 2], 0.5, 0.85),
        "throat and lower jaw": step(x, 2360, 2800) * (1 - step(height, 0.24, 0.70)),
        "cheek and cheek horn base": on_head * step(hz, -10, 45),
        "snout behind the beak": step(hx, -520, -400) * step(hz, -40, 30),
        "upper rim of the eye socket": on_head * step(hz + 0.35 * (hx + 800), 330, 440) * (1 - step(hx, -560, -430)),
        "edge of the skin at the beak": on_head * (1 - step(beak + 10 * noise(q.there, 45, 2, 74), 12, 46)),
        "hollow of the nose": on_head
        * (1 - step(np.linalg.norm(hollow, axis=1), 0.62, 1.12))
        * step(n[:, 1], 0.1, 0.5),
        "round the nostril": _near(side, face.NOSTRIL[[0, 2]], 62, 120),
        "eyelids": 1 - step(ring, 62, 100),
        "round the ear": _near(side, np.array(SPEC["ear"]["place"])[[0, 2]], 20, 74) * step(y, 180, 260),
        "foot of the horns": on_head * (1 - step(q.horn, 14, 62)),
        "frill, under side": step(-hx, 1060, 1150) * under,
        "frill, upper surface": step(cloak - hx, -90, 90) * upper,
        "frill edge": (1 - step(rim, 34, 80)) * step(-hx, 1060, 1150),
    }


def _skull():
    import head

    return head.skull()


def _from_skull(places):
    """Distance in mm to the bone of the skull, also outside the box in which it is stored."""
    import bones

    bone, places = _skull(), places * np.where(places[:, 1:2] < 0, (1, -1, 1), 1)
    low = bone["origin"]
    inside = np.clip(places, low, low + (np.array(bone["distance"].shape) - 1) * bone["spacing"])
    return bones.at(bone, inside) + np.linalg.norm(places - inside, axis=1)


def _frill(q, rim):
    """The upper and the under side of the frill: 1 where skin lies right on its bone, and less and less where the flesh
    of the neck lies between. rim is the distance to the edge of the frill.

    The bone tells the two apart, because the side of the neck below the frill looks up and outward as well. The neck
    lies close under the bone. Its scales begin not far behind the edge, or the animal would wear a smooth collar.
    """
    near = q.x > 1900
    p, upper, under = q.head[near], np.zeros(len(q.x)), np.zeros(len(q.x))
    away = _from_skull(p)
    above = step(_from_skull(p + 40 * OVER) - _from_skull(p - 40 * OVER), -30, 30)
    above *= step(q.over[near], -0.2, 0.2) * (1 - step(away, 30, 90))
    bare = 1 - step(away, 12, 230)
    close = 1 - step(rim[near] + 60 * noise(q.there[near], 170, 2, 73), 80, 340)
    upper[near], under[near] = bare * above, bare * (1 - above) * close
    return upper, under


def _from_rim(q):
    """Distance in mm to the edge of the bony frill."""
    import head

    line = head.rim(_skull())
    return surface.from_segments(q.head, line[:-1], line[1:])[0].min(1)


def shares(q):
    """How much of each region every place has: one column per entry of NAMES, each row adding up to 1."""
    made = patches(q)
    if set(made) != set(NAMES):
        raise ValueError(f"Regions without a patch or a row in adult.json: {set(made) ^ set(NAMES)}")
    out = np.zeros((len(q.x), len(NAMES)), np.float32)
    for name, patch in made.items():
        out *= (1 - patch)[:, None]
        out[:, NAMES.index(name)] += patch
    return out


def _way(q):
    """The direction in which long scales run: along the jaw, along the tail, and up the legs."""
    tail = body.TRUNK[body.TRUNK[:, 0] < -600]
    slope = np.interp(q.x, tail[:, 0], np.gradient(tail[:, 2:4].mean(1), tail[:, 0]))
    way = np.zeros((len(q.x), 3))
    way[:, 2] = 1
    behind, before = q.x < -900, q.x > 2350
    way[behind] = np.stack([np.ones(behind.sum()), 0 * slope[behind], slope[behind]], 1)
    way[before] = head_frame().turn(np.array((1.0, 0, 0)))
    return way / np.linalg.norm(way, axis=1, keepdims=True)


def values(share, q):
    """The numbers of the regions, mixed by how much of each a place has."""
    made = SimpleNamespace(way=_way(q))
    for name in LENGTHS:
        setattr(
            made, name, np.exp(share @ np.log([max(TABLE[r].get(name, 0) or TABLE[r]["size"], 0.05) for r in NAMES]))
        )
    for name, usual in SHARES.items():
        setattr(made, name, share @ np.array([TABLE[r].get(name, usual) for r in NAMES]))
    # The cones of large scales on the ridge of the back would look like a row of spikes against the sky.
    made.dense = made.dense * (1 - (1 - step(q.y, 60, 140)) * step(q.x, -1980, -1820) * step(q.height, 0.5, 0.6))
    made.rows = _rows(share, q, made)
    return made


def _counted(at, place, wide, own):
    """The usual distance of rows at each place along a part, and how many rows lie before it."""
    near = [wide[own & (np.abs(place - a) < 1.5 * (at[1] - at[0]))] for a in at]
    known = [k for k, some in enumerate(near) if len(some) > 5]
    if not known:  # That part is not on this mesh.
        return np.ones(len(place)), np.zeros(len(place))
    usual = np.interp(at, at[known], [np.median(near[k]) for k in known])
    many = np.concatenate([[0], np.cumsum(np.diff(at) * 2 / (usual[1:] + usual[:-1]))])
    return np.interp(place, at, usual), np.interp(place, at, many)


def _arc(turn, half, high):
    """The way round an ellipse from its top to an angle, nearly."""
    return (half + high) / 2 * turn + (half - high) / 4 * np.sin(2 * turn)


def _rows(share, q, made):
    """The rows of scales: lengthwise on the sides of the tail, across on its under side, and round the ankles.

    Gives for each place how strictly its scales keep to them, from 0 to 1, the direction from row to row along the
    skin, their distance in mm, and how many rows lie before it: a whole number in the middle of a row.
    """
    c, count = SPEC["skin"]["order"], len(q.x)
    side = np.where(q.there[:, 1] < 0, -1.0, 1.0)
    out = SimpleNamespace(
        strict=np.zeros(count), across=np.zeros((count, 3)), wide=np.ones(count), count=np.zeros(count)
    )
    square = made.size * np.sqrt(np.pi / 4)  # The side of a square scale of the same area.

    normal = q.n * np.column_stack([1 + 0 * side, side, 1 + 0 * side])

    def add(strict, across, wide, many):
        across = across - (across * normal).sum(1, keepdims=True) * normal
        length = np.linalg.norm(across, axis=1)
        use = strict > out.strict
        out.strict[use], out.count[use] = strict[use], many[use]
        out.across[use] = across[use] / np.maximum(length[use], 1e-6)[:, None]
        out.wide[use] = wide[use] / np.clip(length[use], 0.6, 1)

    tail = 1 - step(q.x, *c["tail"])
    under = step(share[:, NAMES.index("under side of the tail")], 0.35, 0.65)
    x, half, low, high, middle = body.TRUNK[:, :5].T
    half, low, high, middle = (np.interp(q.x, x, row) for row in (half, low, high, middle))
    up, down = high - middle, middle - low
    turn = np.arctan2(q.y / half, (q.z - middle) / np.where(q.z > middle, up, down))
    arc = _arc(turn, half, up)
    lower = turn > np.pi / 2
    arc[lower] = (_arc(np.pi / 2, half, up) - _arc(np.pi / 2, half, down) + _arc(turn, half, down))[lower]
    at = np.arange(-3080.0, -700, 40)
    wide, _ = _counted(at, q.x, square / np.sqrt(made.long), (tail > 0) & (under < 0.5))
    wave = 0.35 * noise(q.there, 320, 2, 76)  # No row is quite straight.
    down_side = np.column_stack([0 * turn, side * np.cos(turn), -np.sin(turn)])
    add(c["strict"] * tail * (1 - under), down_side, wide, arc / wide + wave)
    wide, many = _counted(at, q.x, square * np.sqrt(made.long), under > 0.5)
    add(c["strict"] * tail * under, np.tile((1.0, 0, 0), (count, 1)), wide, many + wave)
    leg = _limbs(q)[0]
    ankle = leg * step(q.z, *c["ankle"][:2]) * (1 - step(q.z, *c["ankle"][2:]))
    wide, many = _counted(np.arange(60.0, 900, 30), q.z, square * np.sqrt(made.long), leg > 0.5)
    add(c["strict"] * ankle, np.tile((0, 0, 1.0), (count, 1)), wide, many + wave)
    return out
