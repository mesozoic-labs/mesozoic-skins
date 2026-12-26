"""The head: the scanned skull and lower jaw under skin, with the soft parts that bone does not keep.

Everything here is in the skull frame, in millimeters of the real skull: see about.skull_frame in adult.json. y runs to
the animal's left. A Frame of the kit turns, scales and places it.
"""

from functools import cache

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d

import bones
import face
import horn
from sculptkit.field import Field
from sculptkit.frames import Frame, angles
from sculptkit.surface import step
from spec import SPEC

#: How far the skin swells along the edge of the horny beak, in mm: above and below.
ROLL = 7.0, 3.0


def _over_skull(x, y, z):
    """Thickness of the skin and of what lies under it, in mm, over every part of the skull."""
    layer = 9.0 + 0 * x + 0 * y + 0 * z
    layer = layer + 10 * np.exp(-(((x + 490) / 150) ** 2)) * step(z, 300, 410)  # Bridge of the nose.
    # The halves of the skull are joined over a wide seam. That lowers its ridge, which stands higher in the scan.
    ridge = (14 + 6 * step(-x, 1050, 1200) - 6 * step(-x, 1400, 1550)) * np.exp(-((y / 80) ** 2))
    layer = layer + ridge * step(-x, 640, 760) * step(z, 300, 420)
    return layer - 6 * step(-x, 1080, 1400)  # The frill is thin skin over bone.


def _over_jaw(x, y, z):
    return 9.0 + 0 * x + 0 * y + 0 * z


def _blurred(x, y, z):
    """Seams, pits and vessel grooves of the bone do not show through skin. Only round the beak it lies close to the bone."""
    return 1 - 0.65 * step(x, -200, -120) + 0 * y + 0 * z


def scan(stored=None):
    """The scanned skull, or this version of it, with its cheek horns swung in and without the cores of its brow horns."""
    c = SPEC["cheek_horn"]
    stored = bones.swung(stored or bones.load("skull"), c["swing_in"], c["swing_down"])
    cone = horn.CONES["brow_horn"]()
    foot = np.array(SPEC["brow_horn"]["base"], float)
    ahead = np.array([np.interp(60, cone.at, cone.center[:, k]) for k in range(3)]) - foot
    ahead /= np.linalg.norm(ahead)
    return bones.cut(stored, foot - 15 * ahead, ahead, lambda x, y, z: (z > 500) & (x > -1010) & (y > 50))


@cache
def skull():
    """The skull as the skin lies on it: smoothed, with an even frill, and without the ends of its cheek horns."""
    # The forehead is broad and has no edge in the middle.
    narrow, broad = bones.load("skull"), bones.load("skull", seam=110)
    share = step(-bones.points(narrow)[0], 620, 800)
    stored = scan(narrow | {"distance": narrow["distance"] * (1 - share) + broad["distance"] * share})
    end = (0, SPEC["cheek_horn"]["bone_to"], 0)
    stored = bones.cut(stored, end, (0, 1, 0), lambda x, y, z: (z > -80) & (z < 95) & (x > -985) & (x < -850))
    return _even_frill(bones.softened(stored, _blurred), stored)


def _even_frill(stored, scan):
    c = SPEC["frill"]

    def share(across, up):
        return step(up + c["slant"] * across, *c["from"])

    limits = (c[name] for name in ("blur", "edge_blur", "thinnest", "thickest", "over", "cover", "tent"))
    return bones.evened(stored, scan, c["view"], c["center"], *limits, share)


def jaw():
    """The lower jaw, its rear ends drawn in with the cheek horns."""
    less = SPEC["mouth"]["jaw_narrower"]
    return bones.bent(bones.load("jaw"), lambda x, y, z: (x, y / (1 - less * step(-x, 640, 900)), z))


def add(h):
    """Sculpt the head on a field laid in the skull frame."""
    # The muscles of the neck end at the rear face of the skull and do not swell through the frill.
    h.volume(bones.in_front(bones.load("skull"), -14, 330), 8.0, blend=24, cut=True)
    bone = skull()
    _forms(h, bone)
    _edge_bones(h, bone)
    h.volume(_flesh(), 6.0, blend=18)
    for name in horn.CONES:
        horn.wrinkles(h, name)
    face.eye(h)
    face.nostril(h)
    face.mouth(h)


def _forms(h, bone):
    """Skin on the bones, the soft parts that bridge their gaps, and the swellings round horns and eyes."""
    # The skin ends in a soft roll on the edge of the horny beak: further inside its outline there is only horn.
    skin = bones.ending(bones.covered(bone, _over_skull), horn.UPPER, ROLL[0])
    h.volume(skin, 6.0, blend=46)  # It turns softly from the frill to the neck.
    _nose(h)
    beak = bones.covered(bones.prism(horn.UPPER, (-270, -12, -180), (90, 200, 330)), lambda *_: -8.0)
    h.volume(beak, 6.0, blend=8, cut=True)
    lower = bones.softened(jaw(), lambda x, y, z: 0.8 + 0 * (x + y + z))
    thinner = 1 - 0.8 * step(-bones.points(lower)[2], 90, 140)  # Under the chin skin and horn run on in one line.
    h.volume(bones.ending(bones.covered(lower, _over_jaw), horn.LOWER, ROLL[1] * thinner), 6.0, blend=24)
    _cheek(h)
    _throat(h)
    h.volume(_above_the_beak(lower), 6.0, blend=16, cut=True)
    horn.hem(h)
    for center, radii, height in SPEC["skull"]["fuller"]:
        h.bump(center, radii, height)
    for name in horn.CONES:
        horn.collar(h, name)
    face.cushion(h)


def _above_the_beak(jaw):
    """All places too high over the lower beak: toward its horn the skin of the lower lip and of the chin thins out."""
    horned = horn.beak_shell("jaw", horn.LOWER)
    solid = bones.softened(jaw | {"distance": np.minimum(jaw["distance"], horned["distance"])}, lambda *_: 0.8)
    outward = np.minimum.accumulate(solid["distance"][:, ::-1], axis=1)[:, ::-1]  # Not inside the mouth.
    (x, _, z), behind = bones.points(solid), bones.from_outline(solid, horn.LOWER)
    lip = np.interp(x, face.LIP[::-1, 0], face.LIP[::-1, 2])
    # The lip grows thick again soon, the chin slowly. Farther back nothing is cut.
    steep = 0.75 - 0.3 * step(z, -170, -125) + 0.7 * step(z, -50, 5)
    layer = 4.5 + steep * np.maximum(behind - 8, 0) + 2 * np.maximum(behind - 60, 0) - 10 * (1 - step(behind, -12, -2))
    top = lip - 10 * (1 - step(behind, -24, -12))
    return solid | {"distance": np.maximum(layer - outward, z - top).astype(np.float32)}


@cache
def _flesh():
    """Muscle, fat and thick skin: they fill the small pits between the bones of the face, and most of the wide troughs.

    Two balls roll over the skin on the bones. What the small one cannot reach is filled wholly or nearly so, what the
    large one cannot reach by its share, less over the nose than on the cheek. Lids, lips, nose ridge and brow keep their
    form. Inside the head everything is filled. mouth.py hollows out the mouth again.
    """
    c, f = SPEC["flesh"], Field(3.0)
    _forms(Frame((0, 0, 0)).on(f), skull())
    stored = bones.sampled(f, (-1180, 0, -260), (40, 420, 720), 7.0)
    x, y, z = np.broadcast_arrays(*bones.points(stored))
    eye = np.linalg.norm(np.stack([x, y, z], -1) - face.EYE, axis=-1)
    lip = np.interp(x, face.LIP[::-1, 0], face.LIP[::-1, 2])
    where = step(-x, 150, 200) * (1 - step(-x, 1030, 1110)) * step(y, 35, 80) * step(eye, *c["eye"])
    where *= step(z - lip, 20, 50) * (1 - step(z, 540, 620))
    d, cheek = stored["distance"], step(-x, *c["cheek"])
    fill = np.maximum.reduce(
        [(low + (high - low) * cheek) * (d - bones.closed(stored, reach)) for reach, low, high in c["balls"]]
    )
    reach, share = c["rim"]["ball"]
    near = 1 - step(np.linalg.norm(np.stack([x, y, z], -1) - c["rim"]["center"], axis=-1), *c["rim"]["fades"])
    fill = np.maximum(fill, share * near * (d - bones.closed(stored, reach)))
    fill = gaussian_filter(np.maximum(fill, 0), 1.0) * where
    fill -= 9 * (1 - step(fill, 0, 11))  # Where there is nothing to fill it stays below the skin.
    return bones.ending(stored | {"distance": np.minimum(d - fill, _inside(stored)).astype(np.float32)}, horn.UPPER)


def _inside(stored):
    """Everything inside the head: whatever has skin farther out on its side, a little below that skin, and the tongue."""
    c, (x, y, z) = SPEC["mouth"]["filled"], bones.points(stored)
    outward = np.minimum.accumulate(stored["distance"][:, ::-1], axis=1)[:, ::-1] + 12
    top, bottom = (np.interp(x, *np.array(c[name], float).T) for name in ("top", "bottom"))
    (back, _, low), (front, wide, high) = c["tongue"]
    tongue = np.maximum.reduce(np.broadcast_arrays(back - x, x - front, y - wide, low - z, z - high))
    return np.minimum(np.maximum.reduce(np.broadcast_arrays(outward, z - top, bottom - z, c["back"] - x)), tongue)


def _nose(h):
    """Soft walls close the huge bony nostril. The fleshy one opens low at its front."""
    x = (
        -205,
        -250,
        -300,
        -350,
        -400,
        -450,
        -505,
        -560,
        -610,
    )  # The last two lie on and in the bone behind the opening.
    outer = {
        375: (36, 44, 58, 76, 92, 104, 116, 112, 98),
        320: (42, 54, 73, 90, 101, 112, 126, 134, 124),
        270: (50, 65, 80, 93, 106, 124, 148, 157, 142),
        220: (55, 73, 88, 102, 118, 138, 166, 194, 194),
        170: (60, 84, 98, 110, 126, 152, 186, 209, 204),
        120: (64, 92, 110, 120, 136, 160, 182, 178, 164),
    }
    # The bony nostril is so large that the skin over it sinks in a little.
    sinks = {375: 0, 320: 12, 270: 18, 220: 18, 170: 9, 120: 0}
    ease = 0, 0.5, 0.9, 1, 1, 0.8, 0.3, 0, 0
    grid = np.array(
        [[(a, y - 22 - sinks[z] * e, z) for a, y, e in zip(x, row, ease)] for z, row in outer.items()], float
    )
    h.sheet(grid, 44, blend=26)
    # The front of the snout between beak and nose horn is a thin bar, which is plaster in the scan. The full nose over
    # it is chosen.
    h.tube(
        [(-102, 0, 222), (-142, 0, 262), (-182, 0, 308), (-212, 0, 352), (-246, 0, 384)], (30, 37, 38, 34, 28), blend=44
    )
    h.ellipsoid((-182, 22, 172), (92, 46, 78), blend=46, pitch=-35)


def _cheek(h):
    """Lips over the front teeth, skin over the tooth rows, and behind it the band that ties cheek bone and jaw."""
    lip = face.LIP
    upper = [
        [(-226, 92, 66), (-226, 98, 46), (-226, 96, 34)],
        [(-264, 104, 72), (-264, 112, 50), (-264, 108, 29)],
        [(-320, 116, 84), (-320, 122, 56), lip[2] + (0, -2, 6)],
        [(-390, 128, 106), (-390, 134, 66), lip[3] + (0, -2, 6)],
        [(-450, 140, 126), (-448, 144, 78), lip[4] + (0, -2, 6)],
        [(-520, 156, 160), (-518, 160, 100), (-512, 146, 28)],
    ]
    h.sheet(np.array(upper, float), np.array([22, 28, 32, 36, 40, 44])[:, None], blend=26)
    lower = [
        [(-318, 104, 6), (-320, 98, -26), (-322, 80, -62)],
        [lip[3] + (0, -2, -7), (-390, 114, -22), (-392, 92, -66)],
        [lip[4] + (0, -2, -7), (-448, 122, -26), (-448, 96, -78)],
        [(-512, 144, 18), (-512, 134, -26), (-512, 104, -88)],
    ]
    h.sheet(np.array(lower, float), np.array([24, 32, 38, 44])[:, None], blend=20)
    # The skin sinks in over the rows of teeth, which stand far inside both jaws. Behind them a strong band fills the gap.
    rows = [
        # upper edge on the skull      upper middle          lower middle          lower edge on the jaw
        ((-505, 156, 168), (-504, 156, 96), (-502, 136, 14), (-500, 102, -88)),
        ((-560, 194, 200), (-556, 182, 108), (-552, 154, 16), (-548, 116, -92)),
        ((-630, 232, 224), (-626, 220, 120), (-620, 184, 22), (-614, 142, -93)),
        ((-700, 265, 232), (-695, 253, 126), (-688, 219, 24), (-680, 172, -88)),
        ((-770, 298, 220), (-766, 284, 122), (-760, 267, 22), (-752, 216, -80)),
        ((-840, 305, 158), (-838, 292, 82), (-834, 281, 6), (-828, 246, -66)),
        ((-900, 302, 100), (-900, 294, 40), (-898, 287, -14), (-892, 273, -62)),
        ((-960, 299, 90), (-962, 293, 26), (-962, 287, -22), (-958, 276, -60)),
    ]
    h.sheet(rows, 48, blend=34)
    # Behind the jaw joint a cord of flesh runs from the ear region down to the end of the jaw, for the muscle that opens
    # the mouth. Its form is chosen.
    path = [(-1014, 322, 190), (-1028, 316, 110), (-1040, 304, 26), (-1044, 286, -44), (-1040, 262, -92)]
    h.tube(path, (46, 54, 58, 54, 42), blend=50)


def _throat(h):
    """The floor of the mouth hangs between the two halves of the lower jaw."""
    line = [(-300, 0, -120), (-420, 0, -114), (-560, 0, -106), (-720, 0, -98), (-880, 0, -92), (-1040, 0, -80)]
    sections = [(40, 40, 34), (70, 50, 38), (96, 42, 42), (138, 32, 46), (196, 40, 50), (244, 50, 54)]
    square = (2.2, 2.4, 2.5, 2.6, 2.6, 2.4)
    h.sweep(line, np.column_stack([sections, square]), blend=46)
    # A second floor, wide and flat, begins deep inside. It reaches the lower edges of the jaw, so that no step is left.
    line = [(-540, 0, -70), (-640, 0, -82), (-760, 0, -90), (-890, 0, -90), (-1040, 0, -80)]
    sections = [(30, 20, 14, 2.2), (104, 26, 20, 2.3), (196, 34, 30, 2.3), (246, 44, 36, 2.2), (276, 52, 40, 2.2)]
    h.sweep(line, sections, blend=84)
    # A small pad of the chin runs out over the rear end of the lower beak.
    line = [(-392, 0, -155), (-350, 0, -160), (-318, 0, -158), (-292, 0, -152)]
    h.tube(line, (46, 44, 36, 24), blend=16, flat=(16, 15, 12, 8), flat_axis=(0, 0, 1))


def rim(stored, count=60):
    """Points along the edge of the bony frill, from the middle of its top round to the lower corner."""
    d, o, s = stored["distance"], stored["origin"], stored["spacing"]
    back = d[: int((-1120 - o[0]) / s)]
    low = back.min(0)  # The frill in front view, with the depth of its deepest point.
    depth = o[0] + s * back.argmin(0)
    y, z = o[1] + s * np.arange(d.shape[1]), o[2] + s * np.arange(d.shape[2])
    out = []
    for a in np.deg2rad(np.linspace(90, -36, count)):
        r = np.arange(820, 200, -2.0)
        j = np.clip(((r * np.cos(a) - y[0]) / s).round().astype(int), 0, len(y) - 1)
        k = np.clip(((330 + r * np.sin(a) - z[0]) / s).round().astype(int), 0, len(z) - 1)
        i = np.argmax(low[j, k] < 0)
        if low[j[i], k[i]] < 0:  # Below the lower corner a ray meets nothing.
            out.append((depth[j[i], k[i]], y[j[i]], z[k[i]]))
    return gaussian_filter1d(np.array(out), 2.0, axis=0, mode="nearest")


def edge_bones(bone):
    """The edge bones of the left half of the frill from its top to its lower corner: the middle of each on the rim, the
    directions along the rim, out of it and through the frill, and half its length.
    """
    path = rim(bone)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    share = np.array(SPEC["frill_edge"]["lengths"], float)
    share[0] /= 2  # The first one lies across the midline.
    ends = np.concatenate([[0], np.cumsum(share)]) * way[-1] / share.sum()
    middle = (ends[1:] + ends[:-1]) / 2
    middle[0] = 0

    def place(at):
        """A point of the rim, and the directions along it, out of it and through the frill."""
        p, q = (np.array([np.interp(at + ahead, way, path[:, k]) for k in range(3)]) for ahead in (0, 20))
        p = p * (1, at > 0, 1)
        tangent = (q - p) / np.linalg.norm(q - p)
        out = np.array([0, p[1], p[2] - 330])
        out = out / np.linalg.norm(out)
        out -= tangent * (tangent @ out)
        out /= np.linalg.norm(out)
        return p, np.stack([tangent, out, np.cross(tangent, out)])

    half = [ends[1] if i == 0 else (ends[i + 1] - ends[i]) / 2 for i in range(len(middle))]
    return [(*place(at), h) for at, h in zip(middle, half)], [place(at) for at in ends[1:-1]]


def caps(bone):
    """The caps of horn on the rim, for both sides: side, number, middle, directions, half length, how far it stands out."""
    c, (pieces, _) = SPEC["frill_edge"], edge_bones(bone)
    for side, name in face.SIDES:
        gap, stand = c["gap"][name], c["stand"][name]
        between = [gap[0], *gap, gap[-1]]
        for i, (p, axes, half) in enumerate(pieces):
            yield side, i, p, axes, half - (between[i] + between[i + 1]) / 4, stand[i]


def _edge_bones(h, bone):
    """The worn edge bones of an old adult: low, long and nearly merged, each under its own cap of horn.

    No two are alike: height, fullest place and the notch beside it differ, and so do left and right.
    """
    c, across = SPEC["frill_edge"], np.arange(-60, 61, 2.0)

    def piece(p, axes, half, deep, thick, stand, relief, blend, side):
        """An ellipsoid along the rim, in the middle of the frill, that stands so far out of its edge and its faces."""
        p = p - axes[1] * (deep - stand)
        flesh = across[bones.at(bone, p + across[:, None] * axes[2]) < 3]
        p = p + np.mean((flesh[0], flesh[-1])) * axes[2]
        yaw, pitch, roll = angles(axes)
        size = (half, deep, min(np.ptp(flesh) / 2, thick) + relief)
        h.ellipsoid(p, size, blend=blend, yaw=yaw, pitch=pitch, roll=roll, side=side)

    names = dict(face.SIDES)
    for side, i, p, axes, half, stand in caps(bone):
        piece(p, axes, half, 46, 27, stand - 7, c["relief"][i], 26, side)
        fuller = p + c["lean"][names[side]][i] * half * axes[0]
        piece(fuller, axes, 0.62 * half, 44, 22, stand, c["relief"][i] + 1.5, 30, side)
    for side, name in face.SIDES:
        for (p, axes), apart in zip(edge_bones(bone)[1], c["gap"][name]):  # Skin bridges the notches between them.
            piece(p, axes, 36, 24, 20, 9 - 0.4 * apart, -7, 22, side)
