"""The mouth: where the lips part, the palate, the gums, the tongue and the way down the throat.

How a mouth opens and closes is in jaws.py of the kit. It wants the roof and the floor of the hollow as heights over the
plane of the mouth. Both are worked out here from two distances, that to the row of teeth and that to the line of the
lips, because everything in this mouth stands beside them: the gums, the lips, the pocket behind the lower lip that
takes the tips of the upper teeth, and the tongue between the rows. All numbers are in the frame of the head.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import body
import teeth
from adult import SPEC, head_frame
from sculptkit.field import Field
from sculptkit.jaws import Mouth, Opened
from sculptkit.surface import step

#: Outside this box the jaw moves nothing, whether the mouth is open or closed. Its mm are those of the head.
BOX = (-140, -182, -520), (690, 182, 180)
#: Half the width in mm of the slit between the closed lips, and how round their edges are.
SLIT, ROUND = 0.35, 3.0
#: The mesh is laid with the mouth open by so many degrees, however far the jaw opens in the end.
LAID = 30
#: Mm between two places of the maps of roof and floor. With 2 mm the ridges of the palate would be smoothed away.
FINE = 1.0


def _through(rows, column=1):
    """A smooth line through rows of an x and values, level beyond both ends."""
    rows = np.array(rows, float)
    rows = rows[np.argsort(rows[:, 0])]
    line = PchipInterpolator(rows[:, 0], rows[:, column])
    return lambda x: line(np.clip(x, rows[0, 0], rows[-1, 0]))


@cache
def lip():
    """The line where the lips meet: x, y and z from the front end to the corner of the mouth. It lies just under the
    skin of the core."""
    rows = np.array(SPEC["mouth"]["line"], float)
    f, skull = Field(1.0), head_frame()
    body.add(f)
    front = skull.back(f.edge(skull((rows[0, 0] - 60, 0, rows[0, 1])), skull.turn((1, 0, 0)), reach=90))[0]
    x = np.linspace(front - 1.5, rows[-1, 0], 80)
    z = _through(rows)(x)
    skin = skull.back(f.trace(skull(np.column_stack([x, 0 * x, z])), (0, 1, 0), reach=300))
    return np.column_stack([x, skin[:, 1] - 0.5, z])


class _Row:
    """A row of teeth as a line from the midline in front to behind the last tooth."""

    def __init__(self, name):
        rows, behind = teeth.row(name), np.array(SPEC["mouth"]["behind_the_teeth"][name], float)
        # x, y, height of the bone, half the thickness of a tooth, and the number of the tooth.
        line = np.column_stack([rows[:, :3], rows[:, 4] / 2, np.arange(len(rows))])
        behind = np.column_stack([behind, len(rows) + np.arange(len(behind))])
        front = [line[0, 0] + 1, 0, line[0, 2], line[0, 3], -0.5]
        line = np.vstack([front, line, behind])
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1))])
        self.line = PchipInterpolator(way, line)(np.arange(0, way[-1], 1.0))
        self.count, self.tree = len(rows), cKDTree(self.line[:, :2])
        along = np.gradient(self.line[:, :2], axis=0)
        self.out = np.column_stack([along[:, 1], -along[:, 0]]) / np.linalg.norm(along, axis=1, keepdims=True)

    def beside(self, places):
        """How far places lie outside the row, below 0 inside it, and bone, half thickness and number of its teeth."""
        near = self.tree.query(places)[1]
        away = ((places - self.line[near, :2]) * self.out[near]).sum(1)
        return away, *self.line[near, 2:].T

    def scallops(self, number):
        """The edge of the gum: -1 in the middle of a tooth and 1 between two. It ends behind the last tooth."""
        return -np.cos(2 * np.pi * number) * (1 - step(number, self.count - 0.8, self.count))


def beside_the_teeth(name, places):
    """How many mm places in x and y lie outside the faces of the upper or the lower teeth, less than 0 between them."""
    away, _, half, _ = _Row(name).beside(places)
    return np.abs(away) - half


def tongue_reaches(x):
    """Half the width of the tongue at each x, and 0 ahead of its tip."""
    sections = SPEC["mouth"]["tongue"]["sections"]
    return _through(sections)(x) * (x < sections[0][0])


def _higher(a, b, soft):
    """The higher one of two surfaces, with a rounded corner where they meet."""
    return np.maximum(a, b) + np.maximum(soft - np.abs(a - b), 0) ** 2 / (4 * soft)


def _palate(x, y, inward, gum):
    """The roof of the mouth between the gums. inward is the distance to the gum."""
    c = SPEC["mouth"]["palate"]
    share = inward / np.maximum(inward + y, 1e-6)
    vault = np.sin(np.pi / 2 * np.clip(share, 0, 1) ** 0.7) * step(inward, 0, c["wall"])
    z = gum + (_through(c["height"])(x) - gum) * vault
    ridge = c["ridges"]
    rear, front = ridge["where"]
    waves = np.sin(2 * np.pi * (x + ridge["bow"] * y**2) / ridge["apart"])
    # Each ridge is a rounded edge with a wider hollow behind it.
    z -= (
        ridge["height"]
        * waves
        * np.abs(waves) ** 0.3
        * step(x, rear, rear + 15)
        * (1 - step(x, front - 12, front))
        * step(inward, 3, 9)
    )
    # The two inner nostrils are long slits beside the midline.
    slit = c["inner_nostrils"]
    rear, front = slit["where"]
    long = step(x, rear, rear + 40) * (1 - step(x, front - 25, front))
    away = y - np.interp(x, (rear, front), slit["beside_the_midline"])
    return z + slit["deep"] * long * np.exp(-((away / slit["half_width"]) ** 2))


def _tongue(x, y):
    """The top of the tongue, and the floor of the mouth beside it."""
    c = SPEC["mouth"]["tongue"]
    half, top, low = (_through(c["sections"], k)(x) for k in (1, 2, 3))
    share = np.clip(1 - np.clip(y / np.maximum(half, 0.5), 0, 1) ** 3.0, 0, 1) ** 0.6
    groove = c["groove"] * np.exp(-((y / 5.0) ** 2)) * step(x, 60, 250) * (1 - step(x, 540, 575))
    return np.where(y < half, low + (top - low) * share - groove, low), low


def heights():
    """Roof and floor on a grid of x and y: the axes and both heights."""
    c, line = SPEC["mouth"], lip()
    upper, lower = _Row("upper"), _Row("lower")
    x = np.arange(c["gullet_to"], line[0, 0] - 0.5, 1.5)
    y = np.arange(0, line[:, 1].max(), 1.0)
    p = np.stack(np.meshgrid(x, y, indexing="ij"), -1).reshape(-1, 2)
    edge = np.vstack([[line[0, 0] + 0.5, 0], line[:, :2]])
    fine = np.array(
        [np.interp(np.linspace(0, len(edge) - 1, 1500), np.arange(len(edge)), edge[:, k]) for k in (0, 1)]
    ).T
    from_lip, near = cKDTree(fine).query(p)
    seam = _through(line[:, ::2])(fine[near, 0])
    from_lip = np.where(p[:, 0] > line[-1, 0], from_lip, 99.0)  # Behind the corner there are no lips.
    # The roof: palate, gums, and the inner face of the upper lip that hangs beside the teeth.
    out, bone, half, number = upper.beside(p)
    gum = bone - c["gums"]["upper"] - c["gums"]["scallop"] / 2 * upper.scallops(number)
    roof = np.where(out < -half, _palate(*p.T, -half - out, gum), gum)
    wall = c["upper_lip"]
    hangs = seam + (bone + 8 - seam) * step(from_lip, wall["edge"], wall["root"])
    roof = -_higher(-roof, -np.where(out > -half, hangs, 1e3), 3.0)
    # The floor: tongue, gums, the pocket for the tips of the upper teeth, and the inner face of the lower lip.
    out, bone, half, number = lower.beside(p)
    tongue, bed = _tongue(*p.T)
    gum = bone + c["gums"]["lower"] + c["gums"]["scallop"] / 2 * lower.scallops(number)
    pocket = np.minimum(_through(c["pocket"])(p[:, 0]), gum - 2)
    rests = np.where(out < 0, bed, pocket)
    slope = np.where(out < 0, 1 - step(-half - out, 0, c["gums"]["inner_slope"]), 1 - step(out - half, 0, 6))
    floor = _higher(tongue, rests + (gum - rests) * slope, 4.0)
    wall = c["lower_lip"]
    stands = pocket + (seam - pocket) * (1 - step(from_lip, wall["edge"], wall["root"]))
    floor = _higher(floor, np.where((out > 0) & (from_lip < 40), stands, -1e3), 3.0)
    return x, y, roof.reshape(len(x), len(y)), floor.reshape(len(x), len(y))


def _bands(x, y):
    """Ribs in the skin of the cheek that is stretched between the jaws. They stand across the line on which the hollow
    ends, and roof and floor share them, so that they lie in each other when the mouth is shut."""
    c = SPEC["mouth"]["bands"]
    rim = np.array([lip()[-1, :2], *SPEC["mouth"]["rim"]], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))])
    at = np.arange(0, way[-1], 1.0)
    away, near = cKDTree(np.column_stack([np.interp(at, way, rim[:, k]) for k in (0, 1)])).query([*zip(x, y)])
    at = at[near]
    waves = np.sin(2 * np.pi * at / c["apart"] + 1.4 * np.sin(at / 17) + 0.02 * away * np.sin(at / 9))
    return c["height"] * waves * np.sin(np.pi * np.clip(away / c["reach"], 0, 1)) * step(-at, -c["to"], 20 - c["to"])


def _sections():
    """Roof and floor as rows for Mouth: an x and pairs of y and height, from the midline outward."""
    x, y, *maps = heights()
    line, rim = lip(), np.array([lip()[-1, :2], *SPEC["mouth"]["rim"]], float)
    lips = x > line[-1, 0]
    ends = np.where(lips, _through(line[:, :2])(x), np.interp(x, rim[::-1, 0], rim[::-1, 1]))
    # Where the hollow ends: between the lips, and behind them in the middle of the cheek.
    seam = np.where(lips, _through(line[:, ::2])(x), _through(SPEC["mouth"]["cheek"])(x))
    # Round the corner of the mouth roof and floor lie on each other over a wider stretch, or a hole would show there.
    # Down the throat they part right from the edge, and the way ends as a round hole.
    near = step(x, 130, 230)
    behind = np.clip((line[-1, 0] + 40 - x) / 30, 0, 1) * near
    places = np.stack(np.meshgrid(x, y, indexing="ij"), -1)
    bands = _bands(*places.reshape(-1, 2).T).reshape(len(x), len(y)) * (places[..., 0] < line[-1, 0] - 4)
    made = []
    for height in maps:
        rows = []
        for i, end in enumerate(ends):
            away = end - y[y < max(end - 2.5, 0.5)]
            free = step(away, near[i] * (3.5 + 3 * behind[i]), 4 + 18 * behind[i])
            z = seam[i] + free * (height[i, : len(away)] - seam[i]) + bands[i, : len(away)]
            rows.append([float(x[i]), np.column_stack([end - away, z]).tolist()])
        made.append(rows)
    return made


class Rounded(Mouth):
    """A mouth whose corner opens to a round bay. With the kit's own rule the lips part evenly from the corner on, and
    the bay is a wedge with a sharp end."""

    def _parted(self, inside, x):
        parted, fades = super()._parted(inside, x)
        return parted ** self.c["corner_round"] * fades ** (1 - self.c["corner_round"]), fades


@cache
def mouth():
    c = SPEC["mouth"]
    roof, floor = _sections()
    more = {"roof": roof, "floor": floor, "lower_lip_from": lip()[0, 0]}
    (rear, *_), (front, wide, _) = BOX
    maps = {
        "start": (rear - 6.0, 0.0),
        "spacing": (FINE, FINE),
        "count": (int((front - rear) / FINE) + 14, int(wide / FINE) + 6),
    }
    return Rounded(c | more, lip(), (0, 0, 0), slit=SLIT, **maps)


def opened(field, angle=LAID):
    """The field of the animal with its mouth wide open. The mesh is laid on it."""
    return Opened(field, mouth(), head_frame(), angle, BOX, ROUND)


def laid(points, jaw, back=False):
    """Where places of the animal at rest lie with the mouth as wide open as the mesh is laid. jaw tells how much each
    goes with the lower jaw. With back it is the other way round.

    The skin at the corner of the closed mouth lies folded in. Whatever is laid on it, scales or images, is laid on the
    open mouth, or it would be stretched to four times its length there as soon as the animal bites.
    """
    frame = head_frame()
    q = frame.back(points)
    far, by = q[:, 0] + 1j * q[:, 2], 1 - jaw + jaw * np.exp(-1j * np.deg2rad(LAID))
    far = far / by if back else far * by
    return frame(np.column_stack([far.real, q[:, 1], far.imag]))


def spacing(points):
    """Edge length in mm of the triangles that line the mouth: small on the ridges of the palate."""
    x, y, z = head_frame().back(points).T
    where = SPEC["mouth"]["palate"]["ridges"]["where"]
    # The gums keep the ridges within 48 mm of the midline, and 62 mm is the lowest place of the roof between them.
    ridges = (x > where[0] - 8) & (x < where[1] + 7) & (np.abs(y) < 48) & (z > 62)
    return np.where(ridges, 2.6, 5.5)


def rim(points, moved):
    """How many mm the hide runs in over the edges of the lips before the lining of the mouth begins."""
    return np.full(len(points), 3.0)
