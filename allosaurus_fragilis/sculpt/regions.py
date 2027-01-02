"""What kind of skin covers each place of the hide: how large its scales are, how high they stand, how wide its grooves.

adult.json lists the regions with their numbers. Here each gets a soft patch of its own, laid over the ones before it.
patches.py of the kit mixes the numbers from them. Which way the wrinkles run there is in ways.py.
"""

from functools import cache

import numpy as np

import body
import face
import mouth
from adult import SPEC, head_frame, joint
from sculptkit import patches, surface
from sculptkit.field import Field
from sculptkit.patches import window
from sculptkit.surface import step

TABLE = SPEC["skin"]["regions"]
NAMES = list(TABLE)
#: What each region gives: the lengths in mm, and the other numbers with what counts where a region gives none.
LENGTHS = ("size", "plate", "dome", "groove", "large", "apart")
SHARES = {"domes": 0.0, "dense": 0.0, "long": 1.0}
#: The regions of the head, of the hind leg and of the arm.
HEAD = (
    "side of the snout", "upper lip", "lower lip", "top of the nose", "nasal rim", "crest in front of the eye", "brow",
    "skin before the eye", "eyelids", "cheek and temple", "side of the lower jaw", "chin", "top and back of the head",
    "ear patch",
)  # fmt: skip
HIND = (
    "outer side of the thigh", "inner side of the thigh", "knee", "front and outside of the shin", "calf", "ankle",
    "front of the metatarsus", "outer and rear edge of the metatarsus", "inner and rear face of the metatarsus",
    "top of the toes", "sides of the toes", "soles",
)  # fmt: skip
FORE = ("upper arm", "elbow", "forearm", "back of the hand and fingers", "palm and under side of the fingers")
FAR = 1e3
#: The head and the first hand's breadth of the neck lie ahead of this x of the head.
HEAD_FROM = -170.0
#: Where the back begins, as the evidence counts it: the front of its first vertebra, in mm.
FIRST_BACK = 1495.0


@cache
def stations():
    """x, belly and back of neck, trunk and tail from the tail tip forward."""
    return np.array(SPEC["stations"]["rows"], float)[:, [0, 2, 1]].T


def from_line(p, line):
    """Distance in mm from places to a line, in a plane or in space."""
    line = np.asarray(line, float)
    return surface.from_segments(p, line[:-1], line[1:])[0].min(1)


def into(p, outline):
    """Distance in mm from places in a plane to a closed outline, less than 0 inside it."""
    line = np.vstack([outline, outline[:1]]).astype(float)
    (x0, y0), (x1, y1), (x, y) = line[:-1].T, line[1:].T, p.T[:, :, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        crossed = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return from_line(p, line) * np.where(crossed.sum(1) % 2, -1, 1)


@cache
def eye():
    return face.Eye(SPEC["eye"])


def _round_eye(head):
    """Distance in mm to the edge of the lids, less than 0 between them, for places in front of the left eye."""
    one = eye()
    away = head - one.center
    a, b, deep = away @ one.ahead, away @ one.up, away @ one.out
    near, made = np.flatnonzero((deep > 0) & (np.hypot(a, b) < 120)), np.full(len(head), FAR)
    turn = np.linspace(1, -1, 80)
    line = np.vstack([np.column_stack(one.lid(turn, 1)), np.column_stack(one.lid(turn[::-1], -1))[1:-1]])
    made[near] = into(np.column_stack([a[near], b[near]]), line)
    return made


class Places:
    """Where points of the skin lie on the animal. Both sides count as the left one.

    Along the body: neck runs from 0 at the skull to 1 at the first vertebra of the back, trunk from 0 at the shoulder
    to 1 at the hips and tail from there to 1 at its tip. height is 0 at the belly and 1 on the back.
    """

    def __init__(self, points, normals):
        self.side, self.there = np.where(points[:, 1] < 0, -1.0, 1.0), points
        mirror = np.column_stack([1 + 0 * self.side, self.side, 1 + 0 * self.side])
        self.p, self.n = points * mirror, normals * mirror
        self.x, self.y, self.z = self.p.T
        x, low, high = stations()
        self.back = np.interp(self.x, x, high)
        self.height = (self.z - np.interp(self.x, x, low)) / (self.back - np.interp(self.x, x, low))
        skull, shoulder = joint("skull")[0], joint("shoulder")[0]
        self.neck = (skull - self.x) / (skull - FIRST_BACK)
        self.trunk, self.tail = 1 - self.x / shoulder, self.x / x[0]
        #: How far outside neck, trunk and tail in mm: on the limbs.
        trunk = Field(20.0)
        body.add(trunk)
        self.free = trunk(points)
        frame = head_frame()
        self.head, self.facing = frame.back(self.p), self.n @ frame.rows.T
        near = np.flatnonzero(self.head[:, 0] > HEAD_FROM)
        #: Distances in mm to the edge of the lids, to the line of the mouth, less than 0 below it, and to the ear.
        self.lid, self.lip, self.ear = (np.full(len(points), FAR) for _ in range(3))
        local = self.head[near]
        self.lid[near] = _round_eye(local)
        line = mouth.lip()
        away, at = surface.from_segments(local, line[:-1], line[1:])
        which = away.argmin(1)
        level = line[which, 2] + at[np.arange(len(near)), which] * (line[which + 1, 2] - line[which, 2])
        self.lip[near] = away.min(1) * np.where(local[:, 2] < level, -1, 1)
        c = SPEC["ear"]
        gap = (local - np.array(c["center"], float)) * (1 / (c["width"] / 2), 0, 1 / (c["height"] / 2))
        #: How many times as far from the middle of the ear as its edge.
        self.ear[near] = np.where(local[:, 1] > 60, np.hypot(gap[:, 0], gap[:, 2]), FAR)

    def beside(self, line):
        """Distance in mm from a line in the side view of the head."""
        return self._on_head(lambda p: from_line(p, line))

    def within(self, outline):
        """Distance in mm from an outline in the side view of the head, less than 0 inside it."""
        return self._on_head(lambda p: into(p, outline))

    def _on_head(self, far):
        near, made = np.flatnonzero(self.head[:, 0] > HEAD_FROM), np.full(len(self.p), FAR)
        made[near] = far(self.head[near][:, [0, 2]])
        return made


def along(q, start, end):
    """Where places lie along a limb: 0 at one joint and 1 at the next one."""
    a, b = joint(start), joint(end)
    return (q.p - a) @ (b - a) / ((b - a) @ (b - a))


def limbs(q):
    """How much a place belongs to the hind leg and to the arm, free of the trunk."""
    below = 1 - step(q.height, -0.05, 0.04)
    leg = np.maximum(step(q.free, 14, 70), below) * (1 - step(q.z, 1500, 1640)) * window(q.x, -420, -330, 470, 560)
    arm = np.maximum(step(q.free, 14, 60), below) * (1 - step(q.z, 1400, 1520)) * window(q.x, 900, 980, 1420, 1500)
    return leg, arm


def _on_head(q):
    """The patches of the head, in the frame of the head."""
    c = SPEC["skin"]["face"]
    (hx, _, hz), down, up = q.head.T, step(-q.facing[:, 2], 0.35, 0.75), step(q.facing[:, 2], 0.45, 0.8)
    front = step(hx, -75, -15)
    jaw = np.array(c["jaw"], float)[::-1]
    low = np.where(hx > jaw[-1, 0], 1 - step(q.lip, -6, 6), 1 - step(hz - np.interp(hx, *jaw.T), -12, 10))
    roof = np.array(SPEC["colors"]["head"]["mask"], float)[::-1]
    top = step(hz - np.interp(hx, *roof.T), -6, 20)
    return {
        "cheek and temple": front,
        "side of the snout": step(hx, 235, 285),
        "top and back of the head": front * np.maximum(top, up * step(hz, 200, 250)),
        "top of the nose": step(hx, 285, 325) * np.maximum(up, step(hz - np.interp(hx, *roof.T), 2, 16)),
        "side of the lower jaw": front * low,
        "chin": step(hx, 540, 580) * low,
        "nasal rim": 1 - step(q.beside(np.array(SPEC["nose_rims"]["line"], float)[:, [0, 2]]), 7, 12),
        "skin before the eye": 1 - step(q.within(c["before_the_eye"]), -10, 9),
        "crest in front of the eye": 1 - step(q.within(c["strip"]), -2, 4),
        "brow": 1 - step(q.within(c["brow"]), -3, 5),
        "upper lip": step(q.lip, 0, 0.01) * (1 - step(q.lip, 9, 12)),
        "lower lip": step(-q.lip, 0, 0.01) * (1 - step(-q.lip, 8.5, 11)),
        "eyelids": 1 - step(q.lid, 11, 18),
        "ear patch": 1 - step(q.ear, 2.0, 3.4),
    }, down


def _made(q):
    """The soft patch of each region, in the order in which they are laid over each other.

    The mm of the limbs belong to this animal in this pose. Whoever moves a joint moves them along.
    """
    leg, arm = limbs(q)
    t, a, n, h, (x, y, z) = q.trunk, q.tail, q.neck, q.height, q.p.T
    down, up, inside = step(-q.n[:, 2], 0.35, 0.8), step(q.n[:, 2], 0.3, 0.7), step(-q.n[:, 1], 0.0, 0.45)
    neck, tail = step(x, 1400, 1540), step(a, 0.05, 0.11)
    thigh, shank, foot = along(q, "hip", "knee"), along(q, "knee", "ankle"), along(q, "ankle", "toes")
    fore, upper = along(q, "elbow", "wrist"), along(q, "shoulder", "elbow")
    shin = leg * step(shank, 0.02, 0.14)
    metatarsus, hand = leg * step(foot, 0.10, 0.26), arm * step(fore, 0.92, 1.06)
    elbow = 1 - step(np.linalg.norm(q.p - joint("elbow") - (-34, 4, -6), axis=1), 40, 62)
    knee = np.abs(shank) * np.linalg.norm(joint("ankle") - joint("knee"))
    toes = leg * (1 - step(z, 120, 150))
    slit = np.array([[-0.10 * 4929 - 50, 0], [-0.10 * 4929 + 50, 0]])
    face_, below = _on_head(q)
    throat = (1 - step(n, 0.24, 0.36)) * np.where(n > 0, 1 - step(h, 0.08, 0.17), below) * step(-q.n[:, 2], 0.1, 0.5)
    return {
        "upper flank": np.ones(len(x)),
        "side of the chest": window(t, -0.02, 0.10, 0.52, 0.66) * window(h, 0.22, 0.33, 0.57, 0.67),
        "lower flank": window(t, 0.48, 0.62, 0.90, 1.02) * (1 - step(h, 0.56, 0.68)),
        "belly": (t < 1.0) * np.maximum(1 - step(h, 0.14, 0.25), down * (1 - step(h, 0.2, 0.34))),
        "shoulder and shoulder blade": window(t, -0.20, -0.11, 0.11, 0.22) * step(h, 0.38, 0.52),
        "front of the chest": step(-t, -0.08, 0.02) * (1 - step(h, 0.34, 0.46)),
        "hip and rump": step(t, 0.84, 0.96) * step(h, 0.38, 0.52),
        "side of the tail base": tail,
        "side of the tail, middle": step(a, 0.21, 0.29),
        "side of the tail, end": step(a, 0.60, 0.70),
        "side of the neck": neck,
        "nape": neck * step(h, 0.80, 0.90),
        "ridge of the back": window(t, -0.16, -0.08, 9, 10) * (1 - step(y, 45, 85)) * step(h, 0.9, 0.96) * (1 - tail),
        "ridge of the tail": tail * step(h, 0.88, 0.95),
        "under side of the tail": step(a, 0.10, 0.14)
        * (1 - step(h, np.interp(a, (0.12, 1), (0.08, 0.42)), np.interp(a, (0.12, 1), (0.16, 0.56)))),
        "vent": (1 - step(from_line(q.p[:, :2], slit), 30, 55)) * (1 - step(h, 0.1, 0.2)) * (leg < 0.3),
        "under side of the neck": window(n, 0.20, 0.28, 0.82, 0.90) * (1 - step(h, 0.16, 0.26)) * (1 - step(y, 48, 62)),
        "armpit": (1 - step(np.linalg.norm(q.p - joint("shoulder") - (-90, 0, -60), axis=1), 130, 190))
        * np.maximum(1 - step(q.free, 10, 50), arm * inside)
        * (1 - step(z, 1380, 1460)),
        "groin and web before the thigh": np.maximum(
            window(x, 290, 340, 400, 470) * window(z, 880, 960, 1380, 1500), leg * inside * step(z, 1180, 1300)
        ),
        "outer side of the thigh": leg * (1 - inside * step(z, 1180, 1300)),
        "inner side of the thigh": leg * inside * (1 - step(thigh, 0.95, 1.1)),
        "calf": shin,
        "front and outside of the shin": shin * np.maximum(step(q.n[:, 0], 0.0, 0.5), step(q.n[:, 1], 0.1, 0.6)),
        "knee": leg * (1 - step(knee, 70, 110)) * step(q.n @ (0.8, 0.45, 0.2), 0.0, 0.5),
        "inner and rear face of the metatarsus": metatarsus,
        "outer and rear edge of the metatarsus": metatarsus * step(q.n @ (-0.6, 0.8, 0), 0.45, 0.8),
        "front of the metatarsus": metatarsus * step(q.n @ (0.9, 0.1, 0.3), 0.45, 0.8),
        "ankle": leg * window((z - joint("ankle")[2]), -90, -60, 80, 120) * step(q.n @ (0.8, 0.6, 0), -0.3, 0.3),
        "sides of the toes": toes,
        "top of the toes": toes * up,
        "soles": leg * (1 - step(z, 10, 26)) * down,
        "upper arm": arm * (1 - 0.8 * inside * (1 - step(upper, 0.3, 0.5))),
        "forearm": arm * step(fore, -0.06, 0.10) * (q.p @ (0.3, 0, -1) > -1240),
        "elbow": arm * elbow,
        "back of the hand and fingers": hand,
        "palm and under side of the fingers": hand * step(-q.n[:, 1], 0.25, 0.6),
        **face_,
        "throat between the jaws": throat,
    }


def shares(q):
    """How much of each region every place has: one column per entry of NAMES, each row adding up to 1."""
    return patches.shares(_made(q), NAMES)


def of(share, *wanted):
    """How much of some regions together every place has."""
    return sum(share[:, NAMES.index(name)] for name in wanted)


def values(share):
    """The numbers of the regions, mixed by how much of each a place has. ways.py and rows.py add the direction in which
    long scales lie and the rows they keep to."""
    return patches.mixed(share, list(TABLE.values()), LENGTHS, SHARES)
