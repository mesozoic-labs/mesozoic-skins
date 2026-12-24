"""Claws: the horn sheaths over the last bones of the toes and fingers, each a curved cone of its own."""

from functools import lru_cache

import numpy as np

from adult import FINGERS, HAND, TOES, along, number

#: Which joints carry each claw, and how blunt its tip is worn: its height there as a share of the base.
NAMES = {"toe_1": ("toe", 1, 0.07), "sickle": ("toe", 2, 0.035), "toe_3": ("toe", 3, 0.13), "toe_4": ("toe", 4, 0.13),
         "finger_1": ("finger", 1, 0.035), "finger_2": ("finger", 2, 0.035),
         "finger_3": ("finger", 3, 0.04)}  # fmt: skip


class Claw:
    """A claw that follows a circle along its upper edge. Places on it are a share of its length from base to tip."""

    def __init__(self, base, tip, up, length, arc, height, width, blunt=0.05):
        chord = along(base, tip)
        up = np.asarray(up, float) - (np.asarray(up, float) @ chord) * chord
        up /= np.linalg.norm(up)
        half = np.deg2rad(arc) / 2
        self.along = np.cos(half) * chord + np.sin(half) * up  # The way it leaves the toe.
        self.up = np.cos(half) * up - np.sin(half) * chord
        self.side = np.cross(self.up, self.along)
        self.radius, self.arc = length / (2 * half), 2 * half
        self.height, self.width, self.blunt = height, width, blunt
        self.top = np.asarray(base, float) + 0.42 * height * self.up

    def ridge(self, t):
        """The upper edge, the way the claw runs there and its upward side."""
        a = np.asarray(t, float) * self.arc
        c, s = np.cos(a)[..., None], np.sin(a)[..., None]
        middle = self.top - self.radius * self.up
        up = c * self.up + s * self.along
        return middle + self.radius * up, c * self.along - s * self.up, up

    def size(self, t):
        """Height and width at a share of the length. The end is a small round point."""
        t = np.asarray(t, float)
        taper = np.clip(1 - np.clip(t, 0, 1), 0, 1)
        high = self.height * (self.blunt + (1 - self.blunt) * taper**0.86)
        wide = self.width * (1.25 * self.blunt + (1 - 1.25 * self.blunt) * taper**0.72)
        return high, wide

    def middle(self, t):
        top, _, up = self.ridge(t)
        return top - self.size(t)[0][..., None] * 0.5 * up

    def mesh(self, rows=22, around=22):
        """The horn as a closed mesh, with u around it and v from base to tip."""
        t = np.concatenate([[-0.06], np.linspace(0, 1, rows) ** 0.92])
        top, _, up = self.ridge(t)
        high, wide = self.size(t)
        turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
        level, out = np.cos(turn), np.sin(turn)
        # Thick above, drawn to a narrow keel below, with a groove along each side.
        shape = out * (1 - 0.30 * (1 - level) / 2) * (1 - 0.10 * np.exp(-(((level - 0.12) / 0.22) ** 2)))
        p = (top[:, None] - up[:, None] * (high[:, None] * (1 - level) / 2)[..., None]
             + self.side * (wide[:, None] / 2 * shape)[..., None])  # fmt: skip
        end = self.ridge(1.0)
        tip = end[0] - 0.5 * high[-1] * end[2] + 0.45 * high[-1] * end[1]
        start = self.middle(t[:1])[0]
        v = np.vstack([p.reshape(-1, 3), tip, start])
        n, k = len(t), around
        a = np.arange(n * k).reshape(n, k)
        b = np.roll(a, -1, 1)
        f = np.vstack([np.stack([a[:-1], a[1:], b[1:]], -1).reshape(-1, 3),
                       np.stack([a[:-1], b[1:], b[:-1]], -1).reshape(-1, 3),
                       np.stack([a[-1], np.full(k, n * k), b[-1]], -1),
                       np.stack([b[0], np.full(k, n * k + 1), a[0]], -1)])  # fmt: skip
        uv = np.stack(np.broadcast_arrays(turn / (2 * np.pi), np.clip(t, 0, 1)[:, None]), -1).reshape(-1, 2)
        uv = np.vstack([uv, [0.5, 1], [0.5, 0]])
        if _volume(v, f) < 0:
            f = f[:, ::-1]
        return v, f, uv


def rim(name, around=40):
    """Where the skin ends on a claw: places around it, the way out from the horn there, and the way along it.

    On the toes the edge leans: above it is drawn back like the skin over a nail, below it reaches farther forward.
    """
    c = claw(name)
    tilt = 2 if name.startswith("finger") else 22
    turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
    level, out = np.cos(turn), np.sin(turn)
    t = ROOT[name] - np.tan(np.deg2rad(tilt)) * c.size(ROOT[name])[0] / 2 * level / (c.radius * c.arc)
    top, way, up = c.ridge(t)
    high, wide = c.size(t)
    places = (
        top - up * (high * (1 - level) / 2)[:, None] + c.side * (wide / 2 * out * (1 - 0.30 * (1 - level) / 2))[:, None]
    )
    away = (level / high)[:, None] * up + (out / wide)[:, None] * c.side
    return places, away / np.linalg.norm(away, axis=1, keepdims=True), way


def ring(places, away, way, thick, sides=7, flat=0.85):
    """A closed rounded cord through places on a surface: the rolled edge of the skin."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    thick = np.broadcast_to(thick, len(places))[:, None, None]
    v = places[:, None] + thick * (
        flat * np.cos(a)[None, :, None] * away[:, None] + np.sin(a)[None, :, None] * way[:, None]
    )
    v, n = v.reshape(-1, 3), len(places)
    i = np.arange(n * sides).reshape(n, sides)
    b, d = np.roll(i, -1, 0), np.roll(i, -1, 1)
    e = np.roll(b, -1, 1)
    f = np.vstack([np.stack([i, b, e], -1).reshape(-1, 3), np.stack([i, e, d], -1).reshape(-1, 3)])
    return v, f if _volume(v, f) > 0 else f[:, ::-1]


def cuticle(name):
    """The rolled edge of skin that lies on a claw where it leaves the toe or finger."""
    places, away, way = rim(name)
    if name.startswith("finger"):  # A thin fold that lies half sunk, thickest over the back of the claw.
        thick = 0.7 * (1 + 0.35 * np.cos(np.linspace(0, 2 * np.pi, len(places), endpoint=False)))
        return ring(places - 0.1 * thick[:, None] * away, away, way, thick)
    thick = 1.7 if name == "sickle" else 1.2
    return ring(places + 0.2 * thick * away, away, way, thick)


def _volume(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return (np.cross(a, b) * c).sum() / 6


@lru_cache
def claw(name):
    """One of the left side's claws by name."""
    limb, digit, blunt = NAMES[name]
    length, arc, height, width = number("claws", name)
    ahead = 0.0
    if limb == "toe":
        places, up = TOES[digit], np.array([0.0, 0.0, 1.0])
        ahead = {"sickle": 5.0, "toe_1": 0.0}.get(name, 3.5)  # The horn slides out beyond the bone as it grows.
    else:
        # The palm side of a finger is the inner side of its claw's curve.
        places, up = HAND(FINGERS[digit]), -HAND.palm
    slide = ahead * along(places[-2], places[-1])
    return Claw(places[-2] + slide, places[-1] + slide, up, length, arc, height, width, blunt)


#: How far up each claw the skin reaches, as a share of the claw's length.
ROOT = {name: 0.135 if name == "sickle" else 3.6 / number("claws", name)[0] if name.startswith("finger") else 0.16
        for name in NAMES}  # fmt: skip


def cuff(f, name, skin=1.5, blend=5):
    """The skin around the base of a claw, for a field. Its edge lies under the cuticle."""
    c, reach = claw(name), ROOT[name]
    mm = 1 / (c.radius * c.arc)
    grow = skin * np.array([1, 1, 0.85, 0.55, -1.2])  # At the end it dives under the horn.
    t = np.array([-0.10, 0.0, reach * 0.65, reach, reach + 1.6 * skin * mm])
    high, wide = c.size(np.maximum(t, 0))
    f.tube(c.middle(t), high / 2 + grow, blend=blend, flat=wide / 2 + grow, flat_axis=c.side)
    # Below, the skin reaches farther along the claw.
    t[2:] += 0.2 * high[3] * mm
    top, _, up = c.ridge(t)
    f.tube(
        top - up * (0.66 * high)[:, None], 0.34 * high + grow, blend=blend, flat=0.36 * wide + grow, flat_axis=c.side
    )
    # Nothing of the pad stands beyond the edge.
    places, _, _ = rim(name)
    middle = places.mean(0)
    front = np.cross(places[0] - middle, c.side)
    front *= np.sign(front @ c.along) / np.linalg.norm(front)
    high, wide = c.size(reach)
    f.sweep(
        [middle + 0.9 * front, middle + 14 * front],
        [[wide / 2 + 4, high / 2 + 4, high / 2 + 4, 2.0]] * 2,
        blend=2.5,
        sideways=c.side,
        cut=True,
    )


def extras():
    """Every claw of both sides: name, vertices, faces and UVs."""
    out = []
    for name in NAMES:
        v, f, uv = claw(name).mesh()
        out += [(f"l_{name}", v, f, uv), (f"r_{name}", v * (1, -1, 1), f[:, ::-1], uv)]
    return out
