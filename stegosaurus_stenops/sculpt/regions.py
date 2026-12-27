"""What kind of skin covers each place of the hide: how large its scales are, how high they stand, how wide its grooves.

adult.json lists the regions with their numbers. Here each gets a soft patch of its own, laid over the ones before it.
patches.py of the kit mixes the numbers from them.
"""

from functools import cache

import numpy as np
from scipy.spatial import cKDTree

import animal
import beak
import body
import face
import feet
import plates
from adult import SPEC, head_frame
from sculptkit import limbs, patches, surface
from sculptkit.field import Field
from sculptkit.patches import window
from sculptkit.surface import step

TABLE = SPEC["skin"]["regions"]
NAMES = list(TABLE)
#: What each region gives: the lengths in mm, and the other numbers with what counts where a region gives none.
LENGTHS = ("size", "plate", "dome", "groove", "large", "apart")
SHARES = {"domes": 0.0, "dense": 0.0, "long": 1.0}
#: Regions of the hind leg, of the arm and of the head.
HIND = ("thigh", "knee", "shin and calf", "ankle and top of the hind foot", "sole and edge of the hind foot")
FORE = ("upper arm", "elbow", "forearm", "wrist and back of the hand", "sole and edge of the fore foot")
HEAD = (
    "snout behind the beak", "edge of the mouth", "cheek and side of the lower jaw", "brow", "top and rear of the head",
    "eyelids", "seam behind the horn beak", "ear patch",
)  # fmt: skip
FAR = 1e3


@cache
def _collars():
    """Places on the edge of the skin of each plate and spike, and how many mm the skin of its collar reaches from there:
    over its folds, or on a small plate not quite as far. Whoever moves the last fold of a collar in adult.json has to
    change the number here too."""
    places, reach = [], []
    for one, _, sides in plates.every():
        line = plates.skin_line(one, 120)
        for side in sides:
            places.append(line * (1, side, 1))
            reach.append(np.full(len(line), {"large": 34.0, "tail": 30.0, "spikes": 30.0}.get(one.kind, 17.0)))
    return cKDTree(np.vstack(places)), np.concatenate(reach)


def ruff(q):
    """How much a place belongs to the collar of a plate or spike: 1 beside the horn, 0 where its skin runs out."""
    return 1 - step(q.collar / q.reach, 0.75, 1.15)


@cache
def _hooves():
    """Places on the edge of the skin on each hoof of the left feet."""
    made = []
    for part in feet.PARTS:
        for own, digit in feet.digits(part).values():
            made.append(own(animal.finely(limbs.skin_edge(feet.flesh(digit)))))
    return cKDTree(np.vstack(made))


def _from_line(p, line):
    """Distance in mm from places in a plane to a line there."""
    line = np.asarray(line, float)
    return surface.from_segments(p, line[:-1], line[1:])[0].min(1)


def _round_eye(head):
    """Distance in mm to the edge of the lids, less than 0 between them, for places in front of the left eye."""
    place, ahead, up, out = face.dome()
    away = head - place(0, 0, 0) + SPEC["eye"]["diameter"] / 2 * out
    a, b, deep = away @ ahead, away @ up, away @ out
    near, made = np.flatnonzero((deep > -8) & (np.hypot(a, b) < 90)), np.full(len(head), FAR)
    turn = np.concatenate([np.linspace(1, -1, 60), np.linspace(-1, 1, 60)])
    line = np.column_stack([np.concatenate(k) for k in zip(face.lid(turn[:60], 1), face.lid(turn[60:], -1))])
    p = np.column_stack([a[near], b[near]])
    low, high = (
        np.interp(p[:, 0], *face.lid(np.linspace(-1, 1, 60), -1)),
        np.interp(p[:, 0], *face.lid(np.linspace(-1, 1, 60), 1)),
    )
    inside = (np.abs(p[:, 0]) < SPEC["eye"]["opening"][0] / 2) & (p[:, 1] > low) & (p[:, 1] < high)
    made[near] = _from_line(p, line) * np.where(inside, -1, 1)
    return made


class Places:
    """Where points of the skin lie on the animal. Both sides count as the left one."""

    def __init__(self, points, normals):
        side, self.there = np.where(points[:, 1] < 0, -1.0, 1.0), points
        mirror = np.column_stack([1 + 0 * side, side, 1 + 0 * side])
        self.p, self.n = points * mirror, normals * mirror
        self.x, self.y, self.z = self.p.T
        x, low, high = np.array(SPEC["stations"]["rows"], float)[:, :3].T
        low, high = np.interp(self.x, x, low), np.interp(self.x, x, high)
        #: 0 at the belly, 1 at the ridge of the back.
        self.height = (self.z - low) / (high - low)
        trunk = Field(20.0)
        body.add(trunk)
        #: How far outside neck, trunk and tail in mm: on the limbs and the head.
        self.free = trunk(points)
        self.head = head_frame().back(self.p)
        tree, reach = _collars()
        self.collar, which = tree.query(points, workers=2)
        #: How far the collar of that plate or spike reaches.
        self.reach = reach[which]
        self.hoof = _hooves().query(self.p, workers=2)[0]
        near = np.flatnonzero(self.head[:, 0] > -450)  # The head and the first hand's breadth of the neck.
        #: Distances in mm to the edge of the lids and, in side view, to the line of the mouth and to the horn.
        self.lid, self.lip, self.horn = (np.full(len(points), FAR) for _ in range(3))
        self.lid[near] = _round_eye(self.head[near])
        flat = self.head[near][:, [0, 2]]
        self.lip[near] = _from_line(flat, np.array(SPEC["mouth"]["lip"], float)[:, [0, 2]])
        self.horn[near] = np.minimum(*(beak.beside(name, *flat.T) for name in beak.BOX))


def _limbs(q):
    """How much a place belongs to the hind leg and to the arm, free of the trunk."""
    below = 1 - step(q.height, -0.05, 0.04)
    leg = np.maximum(step(q.free, 14, 70), below) * (1 - step(q.z, 1330, 1470)) * window(q.x, -460, -330, 400, 520)
    arm = np.maximum(step(q.free, 14, 80), below) * (1 - step(q.z, 980, 1120)) * window(q.x, 960, 1060, 1500, 1640)
    return leg, arm


def _oval(q, place, size, soft):
    """1 inside an oval in the side view of the head, 0 outside a soft edge round it."""
    far = np.hypot((q.head[:, 0] - place[0]) / size[0], (q.head[:, 2] - place[2]) / size[1])
    return 1 - step(far, 1, 1 + soft)


def _made(q):
    """The soft patch of each region, in the order in which they are laid over each other.

    The mm of the trunk and of the legs belong to this animal in this pose. Whoever moves a joint moves them along.
    """
    hind, arm = _limbs(q)
    x, z, height, n = q.x, q.z, q.height, q.n
    hx, hz = q.head[:, 0], q.head[:, 2]
    down = step(-n[:, 2], 0.35, 0.8)
    tail, neck, front = 1 - step(x, -430, -280), step(x, 1590, 1750), step(hx, -345, -290)
    inside = step(-n[:, 1], 0.0, 0.45)
    # The upper border of the throat: along the lower edge of the jaw, and behind it down across the neck.
    jaw = np.interp(hx, (-520, -384, -329, -200, -66), (-160, -70, -58, -43, -25))
    ear, drum = SPEC["ear"]["place"], 0.8 * np.array(SPEC["ear"]["size"], float)
    return {
        "upper flank": np.ones(len(x)),
        "lower flank": 1 - step(height, 0.40, 0.56),
        "belly": down * (1 - step(height, 0.10, 0.26)),
        "shoulder": window(x, 1010, 1170, 9000, 9999) * step(height, 0.28, 0.44),
        "chest and foot of the neck in front": step(x, 1330, 1500) * (1 - step(height, 0.22, 0.42)),
        "side of the neck": neck,
        "under side of the neck": neck * (1 - step(height, 0.12, 0.28)),
        "top of the neck": neck * step(height, 0.82, 0.94),
        "hip and rump": window(x, -9999, -9000, 330, 490) * step(height, 0.44, 0.58),
        "tail root, side": tail,
        "middle of the tail": 1 - step(x, -1090, -910),
        "under side of the tail and vent": (1 - step(x, -340, -190)) * (1 - step(height, 0.16, 0.34)),
        "end of the tail": 1 - step(x, -2140, -1960),
        "back beside the plates": window(x, -430, -280, 1570, 1750) * step(height, 0.80, 0.91),
        "groin and web before the thigh": np.maximum(
            window(x, 270, 320, 410, 480) * window(z, 760, 850, 1330, 1440) * (1 - step(height, 0.52, 0.62)),
            hind * inside * step(z, 660, 820),
        ),
        "behind the arm and armpit": np.maximum(
            window(x, 890, 990, 1100, 1190) * window(z, 640, 720, 980, 1130) * (1 - step(q.free, 40, 120)),
            arm * inside * window(z, 540, 660, 900, 1000),
        ),
        "thigh": hind * (1 - inside * step(z, 660, 820)),
        "knee": hind * (1 - step(z, 770, 860)),
        "shin and calf": hind * (1 - step(z, 570, 660)),
        "ankle and top of the hind foot": hind * (1 - step(z, 270, 350)),
        "upper arm": arm * (1 - 0.8 * inside * step(z, 540, 660)),
        "elbow": arm * (1 - step(z, 610, 690)),
        "forearm": arm * (1 - step(z, 440, 510)),
        "wrist and back of the hand": arm * (1 - step(z, 180, 250)),
        "band above the hooves": 1 - step(q.hoof, 20, 34),
        "sole and edge of the hind foot": hind * (1 - step(z, 3, 12)) * step(-n[:, 2], 0.3, 0.7),
        "sole and edge of the fore foot": arm * (1 - step(z, 3, 12)) * step(-n[:, 2], 0.3, 0.7),
        "cheek and side of the lower jaw": front,
        "throat under the lower jaw": window(hx, -530, -460, -74, -52) * (1 - step(hz - jaw, -36, 22)),
        "top and rear of the head": step(hx, -400, -345) * step(hz + 0.10 * (hx + 200), 28, 46),
        "snout behind the beak": step(hx, -214, -186) * step(hz, -34, -24),
        "brow": _oval(q, (-234, 0, 57), (46, 20), 0.5) * step(q.y, 20, 32),
        "edge of the mouth": (1 - step(q.lip, 6, 12)) * step(-hx, 60, 78) * step(q.y, 8, 16),
        "seam behind the horn beak": front * (1 - step(q.horn, 4, 9)),
        "eyelids": 1 - step(q.lid, 7, 13),
        "ear patch": _oval(q, ear, drum, 0.5) * step(q.y, 30, 45),
        "collar at the foot of a plate": step(x, -2330, -2290) * ruff(q),
        "collar at the foot of a spike": (1 - step(x, -2330, -2290)) * ruff(q),
    }  # fmt: skip


def shares(q):
    """How much of each region every place has: one column per entry of NAMES, each row adding up to 1."""
    return patches.shares(_made(q), NAMES)


def of(share, *wanted):
    """How much of some regions together every place has."""
    return sum(share[:, NAMES.index(name)] for name in wanted)


def _way(q):
    """The direction in which long scales run: along the body, up the legs, along the skull."""
    x, low, high = np.array(SPEC["stations"]["rows"], float)[:, :3].T
    slope = np.interp(q.x, x, np.gradient((low + high) / 2, x))
    way = np.column_stack([1 + 0 * slope, 0 * slope, slope])
    leg = np.maximum(*_limbs(q)) > 0.5
    way[leg] = (0.0, 0.0, 1.0)
    way[q.head[:, 0] > -345] = head_frame().turn(np.array((1.0, 0, 0)))
    return way / np.linalg.norm(way, axis=1, keepdims=True)


def values(share, q):
    """The numbers of the regions, mixed by how much of each a place has."""
    made = patches.mixed(share, list(TABLE.values()), LENGTHS, SHARES)
    made.way, made.rows = _way(q), None
    return made
