"""Measure the finished animal and print it beside the evidence: python check.py OUT

The numbers wanted here are copied from the evidence by hand. They are not read from adult.json, so that a wrong number
there, or a wrong use of a right one, shows up.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import mending
import skeleton
from sculptkit import cups, mesh, steps
from sculptkit.crossing import edges, pierced
from sculptkit.measure import Flesh, Probe, Table, closed, off_shading, pieces_volume, volume
from suckers import ROWS

#: The body from the mantle tip to the mouth: x, half the width and half the height. Eyes and funnel come on top.
BODY = np.array([
    (-127.5, 4.4, 3.7), (-126.5, 8.2, 6.9), (-125, 11.1, 9.3), (-122, 14.8, 12.4), (-118, 17.7, 14.9),
    (-113, 19.8, 16.7), (-106, 22.0, 18.5), (-98, 23.9, 20.1), (-88, 25.0, 21.0), (-78, 24.3, 20.4), (-68, 22.7, 19.1),
    (-58, 20.9, 17.6), (-48, 19.6, 16.5), (-40, 19.0, 16.2), (-32, 18.2, 15.6), (-24, 17.7, 15.3), (-15.6, 18.2, 15.7),
    (-8, 17.1, 15.8), (0, 16.4, 16.1),
])  # fmt: skip
#: An arm of 188 mm: distance from the mouth, width, height without suckers.
ARM = np.array([
    (18.8, 9.2, 8.8), (28.2, 9.0, 8.6), (47, 8.5, 8.1), (65.8, 7.3, 6.9), (84.6, 6.0, 5.7), (103.4, 4.9, 4.6),
    (122.2, 4.2, 4.0), (141, 3.6, 3.4), (159.8, 2.8, 2.7), (178.6, 1.6, 1.5),
])  # fmt: skip
#: The length of each pair of arms from the mouth to the tip, dorsal to ventral.
LENGTHS = 194, 187, 182, 188
#: The edge of the mantle on the left side: x, y, z.
OPENING = np.array([
    (-32, 18.2, 0), (-32.3, 17.6, -4), (-33, 15.8, -7.8), (-34, 13, -11.1), (-35, 9.2, -13.7), (-35.7, 4.8, -15.3),
    (-36, 0, -15.9),
])  # fmt: skip
#: The free tube of the funnel: x, z, width, height.
FUNNEL = np.array([(-30, -14.2, 13.9, 9.5), (-24, -16.5, 12, 9.5), (-17, -19.1, 9.8, 9.1), (-15.2, -19.74, 9.25, 9.0)])
#: Suckers: distance from the mouth and diameter.
SUCKERS = np.array([(8, 3.75), (18.6, 4.94), (48, 3.6), (74, 2.45), (92, 2.0), (147, 1.15), (184, 0.36)])
#: The web, sector by sector from the back to the belly: distance from the mouth to the middle of its edge.
WEB = 26, 28, 28, 26, 20
#: The fin beyond its foot: share of its length, breadth, thickness.
FIN = np.array([(0.45, 11.5, 2.0), (0.5, 10.5, 1.8), (0.75, 6.2, 1.15), (0.9, 3.7, 0.7)])
#: Joints of the body on the left side.
JOINTS = {
    "head_rear": (-40, 0, 0), "head": (-24, 0, 0), "head_front": (-8, 0, 0), "mantle_1": (-60, 0, 0),
    "mantle_2": (-88, 0, 0), "mantle_3": (-113, 0, 0), "left_eye": (-15.6, 13, 8), "funnel_1": (-34, 0, -12.8),
    "funnel_2": (-24, 0, -16.5), "left_fin": (-112.25, 16.7, 7.25), "left_fin_tip": (-110.6, 25.6, 8.8),
}  # fmt: skip
#: Joints of an arm of 188 mm: distance from the mouth.
SECTIONS = 0, 20.6, 40.2, 58.8, 76.4, 93, 108.5, 122.9, 136.2, 148.3, 159.1, 168.6, 176.7, 183.3

UP, LEFT, AHEAD = np.array([0, 0, 1.0]), np.array([0, 1.0, 0]), np.array([1.0, 0, 0])
TABLE = Table(whole=("", "deg"))
row = TABLE.row


def outermost(probe, x, turn):
    """How far from the axis the skin lies on the outside at some x, at angles from the left side toward the back, and 0
    where there is none."""
    near = probe.near(np.array([x, 0, 0]), 45)
    out = []
    for a in turn:
        way = np.array([0, np.cos(a), np.sin(a)])
        cuts = 60 - near.cuts(60 * way + (x, 0, 0), -way)
        out.append(cuts[cuts > 0].max() if (cuts > 0).any() else 0.0)
    return np.array(out)


def trunk(probe, eyes):
    v = probe.v
    lips = [60 - probe.near(np.zeros(3), 12).cuts((60, 2.2 * np.cos(a), 2.2 * np.sin(a)), -AHEAD)[0] for a in range(7)]
    # The mouth itself is 128 mm from the tip. The lips stand out in front of it.
    row("mantle tip to the top of the lips", np.median(lips) - v[:, 0].min(), 129.4, "mm", 125.4, 133.4)
    row("mantle tip to the middle of the eyes", eyes[:, 0].mean() - v[:, 0].min(), 112.3, "mm", 109, 116)
    worst, turn = (0, 0), np.linspace(-np.pi, np.pi, 72, endpoint=False)
    for x, wide, tall in BODY:
        got = outermost(probe, x, turn)
        want = 1 / np.hypot(np.cos(turn) / wide, np.sin(turn) / tall)
        # Eyes, funnel and the first centimeter of the grooves between the arms are measured apart.
        plain = np.ones(len(turn), bool)
        if abs(x + 15.6) < 9:
            plain &= (np.sin(turn) < -0.2) | (np.sin(turn) > 0.95)
        if -62 < x < -5:
            plain &= (np.sin(turn) > 0) | (np.abs(np.cos(turn)) * wide > 11)
        if -37 < x < -23:  # In front of its edge the mantle leaves the head lower by its lip.
            plain &= np.sin(turn) > 0.2
        off = np.abs(got - want)[plain]
        if x > -9:
            off = np.abs(got.mean() - want.mean())
        if np.max(off) > worst[0]:
            worst = np.max(off), x
        if x in (-122, -88, -58, -32):
            row(f"width of the body at x {x:.0f}", got[0] + got[36], 2 * wide, "mm")
            if x < -60:
                row(f"height of the body at x {x:.0f}", got[18] + got[54], 2 * tall, "mm")
    row(f"skin off the outline of the body at most (x {worst[1]:.0f})", worst[0], 0, "mm", 0, 1.2)
    ring = mesh.section(v, probe.f, 0, -88.0)
    ring = ring[np.argsort(np.arctan2(ring[:, 2], ring[:, 1]))]
    row("girth where the mantle is widest", np.linalg.norm(ring - np.roll(ring, 1, 0), axis=1).sum(), 144.8, "mm")


def head(probe, eyes, eyes_f):
    x = skeleton.EYE[0]
    beside = outermost(probe, x, np.deg2rad([-12, 192])).sum() * np.cos(np.deg2rad(12)) / np.cos(np.arcsin(0.24))
    row("width of the head below the eyes", beside, 36.4, "mm", 33, 43.3)
    skin = probe.v[np.abs(probe.v[:, 0] - x) < 1.5]
    both = max(np.ptp(skin[:, 1]), np.ptp(eyes[:, 1]))
    row("width of the head over both eyes", both, 42, "mm", 40, 43.3)
    # The funnel lies under the middle, so the lower half is taken beside it.
    near = probe.near(np.array([x, 0, 0]), 30)
    low = np.mean([near.reach((x, side * 10.5, -4), -UP) + 4 for side in (1, -1)]) / np.sqrt(1 - (10.5 / 18.2) ** 2)
    row("height of the head at the eyes", near.reach((x, 0, 0), UP) + low, 31.4, "mm", 28, 37)
    near = probe.v[np.linalg.norm(probe.v - skeleton.EYE, axis=1) < 11]
    size = np.hypot(near[:, 1] / 18.2, near[:, 2] / 15.7)
    high = np.linalg.norm(near[:, 1:], axis=1) * (1 - 1 / size)
    row("eye bulge above the round of the head", high.max(), 5.9, "mm", 5.0, 6.8)
    row("eyeball", np.ptp(eyes[eyes[:, 1] > 0], axis=0).max(), 15, "mm", 14, 15.6)
    # The hole for the eye: wherever a line from the side meets the eye before any skin.
    up = np.deg2rad(10)
    look, high_ = np.array([0, np.cos(up), np.sin(up)]), np.array([0, -np.sin(up), np.cos(up)])
    lid, ball, at = probe.near(skeleton.EYE, 12), Probe(eyes, eyes_f).near(skeleton.EYE, 9), np.arange(-7, 7.01, 0.1)
    for name, way, want, low, top in (("width", AHEAD, 10.5, 9, 12.8), ("height", high_, 8, 7, 10)):
        first = np.array([
            [np.append(m.cuts(skeleton.EYE + 20 * look + a * way, -look), 99)[0] for m in (lid, ball)] for a in at
        ])  # fmt: skip
        row(f"eye opening, {name}", 0.1 * (first[:, 1] < first[:, 0]).sum(), want, "mm", low, top)
    gap = []
    for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        # From the rim of the opening straight in to the ball: a lid that stands off would throw a black ring.
        for r in np.arange(0.7, 1.4, 0.05):
            start = skeleton.EYE + 20 * look + r * (5.25 * np.cos(a) * AHEAD + 4 * np.sin(a) * high_)
            skin, front = (np.append(m.cuts(start, -look), 99)[0] for m in (lid, ball))
            if skin < front < 90:
                gap.append(front - skin)
                break
    row("edge of the lid above the eyeball, in the middle", np.median(gap), 0.6, "mm", 0, 1.3)
    row("least skin over an eyeball outside the lid", min(cover(probe, eyes, eyes_f)), 0.9, "mm", 0.8, 1.5)


def pupil(out, eyes, eyes_f):
    """The pupil where it lies on the left eyeball once that is painted, seen along the line of sight."""
    if not (out / "skin.npz").exists():
        return
    uv = steps.load(out / "skin.npz")["eyes_uv"]
    image = np.asarray(Image.open(out / "textures" / "eyes_color.png").convert("L"))
    front = np.abs(uv - 0.5).sum(1) + (eyes[:, 1] < 0)
    f, share = eyes_f[eyes[eyes_f[:, 0], 1] > 0], np.random.default_rng(0).dirichlet((1, 1, 1), 400)
    p, at = ((share @ x[f]).reshape(-1, x.shape[1]) for x in (eyes, uv))
    look = eyes[front.argmin()] - 0.5 * (eyes[eyes[:, 1] > 0].min(0) + eyes[eyes[:, 1] > 0].max(0))
    side = np.cross(UP, look / np.linalg.norm(look))
    side /= np.linalg.norm(side)
    across, high = (p - eyes[front.argmin()]) @ side, p @ np.cross(look / np.linalg.norm(look), side)
    column, line = (at * image.shape[::-1]).astype(int).clip(0, len(image) - 1).T
    black = (image[len(image) - 1 - line, column] < 25) & (
        (p - eyes[front.argmin()]) @ look > -5 * np.linalg.norm(look)
    )
    tall = [np.ptp(high[black & (np.abs(np.abs(across) - at) < 0.15)]) for at in (0, 2.8, 3.0, 3.2)]
    row("pupil on the eyeball, width", np.ptp(across[black]), 7.2, "mm", 6.7, 7.7)
    row("its height in the middle", tall[0], 1.2, "mm", 1.0, 1.4)
    row("its height near the ends", max(tall), 2.3, "mm", 2.0, 2.6)


def cover(probe, eyes, eyes_f):
    """How thick the skin over both eyeballs is, along lines from their middle, from 1.5 mm beyond the edge of the
    opening on. Where it is thin the ball comes through as soon as the head bends."""
    turn, tilt = np.arange(0, 360, 15), np.deg2rad(np.arange(20, 90, 2))
    for side in (1, -1):
        middle, mirror = skeleton.EYE * (1, side, 1), np.array([1, side, 1])
        up = np.deg2rad(10)
        look, high = np.array([0, np.cos(up), np.sin(up)]), np.array([0, -np.sin(up), np.cos(up)])
        skin, ball = probe.near(middle, 14), Probe(eyes, eyes_f).near(middle, 9)
        for a in np.deg2rad(turn):
            ways = np.outer(np.cos(tilt), look) + np.outer(np.sin(tilt), np.cos(a) * AHEAD + np.sin(a) * high)
            both = [[m.cuts(middle, way * mirror) for m in (skin, ball)] for way in ways]
            thick = np.array([s.max() - b.max() if len(s) and len(b) else np.nan for s, b in both])
            first = np.flatnonzero(thick > 0.1)[0]
            yield np.nanmin(thick[first + int(1.5 / (8 * (tilt[1] - tilt[0]))) + 1 :])


def mantle_edge(probe):
    """The free edge of the mantle, looked at from outside at every five degrees from the belly up both flanks."""
    wide, tall = (np.interp(-34, BODY[:, 0], BODY[:, i]) for i in (1, 2))
    spots, lips, deep, over = [], [], [], []
    middle = probe.corners.mean(1)
    band = (middle[:, 0] > -64) & (middle[:, 0] < -24)
    for a in np.arange(-105, 106, 5.0):
        out = np.array([0, np.sin(np.deg2rad(a)) * wide, -np.cos(np.deg2rad(a)) * tall])
        out /= np.linalg.norm(out)
        beside = np.linalg.norm(middle * (0, 1, 1) - (middle @ out)[:, None] * out, axis=1)
        near = Probe(probe.v, probe.f[band & (beside < 2.5) & (middle @ out > 0)])

        def cuts(x, near=near, out=out):
            return 40 - near.cuts((x, *(40 * out)[1:]), -out)

        # The outer skin drops where the mantle ends.
        xs = np.arange(-42, -27, 0.1)
        high = np.array([np.append(cuts(x), 0)[0] for x in xs])
        drop = high[:-5] - high[5:]
        edge = xs[drop.argmax() + 4]
        found = cuts(edge - 1.2)
        if len(found) < 3 or found[1] - found[2] < 0.1 or drop.max() < 0.5:
            continue
        spots.append((a, edge, *(high[drop.argmax()] * out)[1:]))
        lips.append(found[0] - found[1])
        if abs(a) < 20:
            over.append(found[0] - found[2])
        for back in np.arange(1, 25, 0.5):
            at = cuts(edge - back)
            if len(at) < 3 or at[1] - at[2] < 0.05:
                break
        deep.append(back)
    spots = np.array(spots)
    long = np.linalg.norm(np.diff(spots[:, 1:], axis=0), axis=1).sum()
    # OPENING is 54.1 mm long on both sides together. Each end of the slit runs out thinly over 5 mm more, because in
    # living skin no slit ends in a round hole.
    row("open edge of the mantle, along the curve", long, 63.5, "mm", 40, 73)
    own = spots[(np.abs(spots[:, 0]) > 30) & (np.abs(spots[:, 0]) < 80)]
    want = np.interp(np.abs(own[:, 2]), OPENING[::-1, 1], OPENING[::-1, 0])
    row("its place along the body, off by", np.abs(own[:, 1] - want).mean(), 0, "mm", 0, 1)
    row("thickness of its lip", np.median(lips), 1.0, "mm", 0.8, 1.4)
    row("its outside over the funnel, in the middle", np.median(over), 1.75, "mm", 1, 2)
    row("depth of the pocket behind it", np.median(deep), 13, "mm", 12, 25)


def funnel(probe):
    slope = np.arctan2(-3.6, 9.75)
    along, up = np.array([np.cos(slope), 0, np.sin(slope)]), np.array([-np.sin(slope), 0, np.cos(slope)])
    near, walls = probe.near(np.array([-20, 0, -18]), 32), []

    def wall(x, z, way):
        # Beyond the tip of a shorter funnel a line meets nothing.
        return np.append(near.cuts((x, 0, z), way), (np.nan, np.nan))[:2]

    for x, z, wide, tall in FUNNEL:
        left, right, low = (wall(x, z, way) for way in (LEFT, -LEFT, -up))
        walls += [np.ptp(cuts) for cuts in (left, right, low)]
        row(f"width of the funnel at x {x:.0f}", left[1] + right[1], wide, "mm", 0.93 * wide, 1.07 * wide)
        # Near its root it is one with the head above it.
        high = wall(x, z, up)[1] if x > -28 else low[1]
        row(f"height of the funnel at x {x:.0f}", high + low[1], tall, "mm", 0.9 * tall, 1.1 * tall)
    row("wall of the funnel", np.nanmedian(walls), 0.9, "mm", 0.7, 1.1)
    # It reaches as far as walls stand on both sides of its middle line.
    tip = 8.0
    while all(near.reach((-34, 0, -12.8) + tip * along, way) < 7 for way in (LEFT, -LEFT)):
        tip += 0.05
    row("edge of the mantle to the tip of the funnel", tip, 20.8, "mm", 13, 34)
    # It is free of the head from behind its first joint on, under the edge of the mantle. Otherwise its root would tear
    # open when it turns. It is free where air lies between the two: seen from its middle line come its own wall, a gap
    # and the head.
    x = min(-16.0, -34 + (tip - 1.5) * along[0])
    while x > -40:
        cuts = near.cuts((x, 0.01, np.interp(x, (-43, -34, -24, -14.5), (-9.5, -12.8, -16.5, -20))), up)
        if len(cuts) < 3 or cuts[1] - cuts[0] > 1.6 or cuts[2] - cuts[1] > 6:
            break
        x -= 0.25
    row("part of it that is free of the head", tip - (x + 0.25 + 34) / np.cos(slope), 25, "mm", 17, 34)
    hole = sum(wall(-15.2, -19.74, way)[0] for way in (LEFT, -LEFT, up, -up)) / 2
    row("hole at the end of the funnel", hole, 7.4, "mm", 6.8, 9)


def arms(probe, part, far):
    v, f = probe.v, probe.f
    got, own_line = [], []
    for k, (name, arm) in enumerate(skeleton.arms().items()):
        want = LENGTHS[arm.pair - 1]
        # Along the middles of cuts across the arm, and from the last one to the tip.
        own = np.flatnonzero(part == k)
        places = [arm.at(0.0)]
        near = probe.f[(part[f] == k).all(1)]
        for s in np.arange(45, arm.length - 1, 4.0):
            way = np.cross(arm.at(s, "side"), arm.at(s, "out"))
            side = (v - arm.at(s)) @ way
            cut = near[(np.sign(side[near]).min(1) != np.sign(side[near]).max(1)) & (np.abs(far[near] - s) < 6).all(1)]
            places.append(v[np.unique(cut)].mean(0))
        tip = v[own[far[own].argmax()]]
        line = np.vstack([places[0], arm.at(np.arange(4.0, 42, 4)), places[1:], tip])
        long = np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
        row(f"length of arm {name}", long, want, "mm", 0.99 * want, 1.01 * want)
        own_line.append(long)
        scale, tube = arm.length / 188, Probe(v, near)
        sizes = []
        for s, *_ in ARM:
            place, reach = arm.at(s * scale), 12
            sizes.append([tube.near(place, reach).across(place, arm.at(s * scale, way)) for way in ("side", "out")])
        got.append(np.array(sizes) / scale)
    row("length of an arm on average", np.mean(own_line), 188, "mm", 180, 195)
    row("mantle tip to the arm tips, laid straight", 128 + np.mean(own_line), 316, "mm", 305, 327)
    got = np.nanmean(got, 0)
    for (s, wide, tall), (w, t) in zip(ARM, got):
        if s in (18.8, 47, 84.6, 122.2, 159.8, 178.6):
            if s > 40:  # Before that the web runs into both sides.
                row(f"width of an arm at {s:.0f} mm", w, wide, "mm", 0.94 * wide, 1.06 * wide)
            row(f"height of an arm at {s:.0f} mm", t, tall, "mm", 0.94 * tall, 1.06 * tall)
    ends = [
        np.ptp(v[(part == k) & (far > arm.length - 0.35)], axis=0).max()
        for k, arm in enumerate(skeleton.arms().values())
    ]
    row("thickness of an arm tip a third of a millimeter from its end", np.max(ends), 0.45, "mm", 0.2, 0.7)
    # The free arms against each other.
    line = [v[(part == k) & (far > 40)] for k in range(8)]
    space = min(cKDTree(line[k]).query(line[(k + 1) % 8])[0].min() for k in range(8))
    row("least space between two free arms", space, 5, "mm", 3, np.inf)


def web(probe):
    """The web, cut from the axis outward in the middle of each sector."""
    everyone = list(skeleton.arms().values())
    near, depth, half, rim = probe.near(np.array([15, 0, 0]), 45), {}, [], []
    for k, letter in enumerate(skeleton.SECTORS):
        one, two = everyone[k], everyone[(k + 1) % 8]
        way = one.at(20.0) + two.at(20.0)
        way = way * (0, 1, 1) / np.linalg.norm(way[1:])
        found = []
        for x in np.arange(8, 40, 0.25):
            cuts = near.cuts((x, 0, 0), way)
            if len(cuts) < 2:
                break
            found.append((x, cuts[0], cuts[1] - cuts[0]))
        x, away, thick = np.array(found).T
        thick = thick / np.hypot(1, np.gradient(away, x))
        # From where the web would begin between the two arms at the mouth.
        depth.setdefault(letter, []).append(np.hypot(x[-1], away[-1] - 11.5 * np.cos(np.pi / 8)))
        half.append(np.interp(0.5 * (x[0] + x[-1]), x, thick)), rim.append(np.interp(x[-1] - 1.6, x, thick))
    for letter, want in zip("ABCDE", WEB):
        row(f"web {letter}, mouth to the middle of its edge", np.mean(depth[letter]), want, "mm", want - 2, want + 2)
    row("thickness of the web half way", np.median(half), 0.6, "mm", 0.4, 0.8)
    row("thickness of the web near its edge", np.median(rim), 0.4, "mm", 0.25, 0.6)


def suckers(form):
    v, f, number, section, arm = (form[f"suckers_{n}"] for n in ("v", "f", "number", "row", "part"))
    count = [len(np.unique(number[arm == k])) for k in range(8)]
    row("suckers on the arm with the fewest", min(count), 196, "", 196, 196)
    own = 1000 * arm + number
    label, own = np.unique(own, return_inverse=True)
    middle = np.column_stack([np.bincount(own, x) for x in v.T]) / np.bincount(own)[:, None]
    rim, waist = section == ROWS.index("rim"), section == ROWS.index("waist")
    top = np.column_stack([np.bincount(own[rim], x[rim]) for x in v.T]) / np.bincount(own[rim])[:, None]
    size = 2 * np.bincount(own[rim], np.linalg.norm(v[rim] - top[own[rim]], axis=1)) / np.bincount(own[rim])
    far = np.empty(len(label))
    for k, one in enumerate(skeleton.arms().values()):
        some = label // 1000 == k
        far[some] = one.along[cKDTree(one.point).query(middle[some])[1]] * 188 / one.length
        size[some] *= 188 / one.length
    for s, want in SUCKERS:
        near = np.abs(far - s) < max(0.6 * want, 0.8)
        row(f"suckers {s:.0f} mm from the mouth, across", size[near].mean(), want, "mm", 0.92 * want, 1.08 * want)
    skin = cups.Skin(form["hide_v"], form["hide_f"], form["hide_inside"], 7, 0.04)
    # The feet of the large ones end below the skin. Those of the small ones lie on it, and it comes through nowhere.
    foot, flush = (np.flatnonzero(section == ROWS.index(name)) for name in ("foot", "edge"))
    over, deep = skin.gap(v[foot], k=24)[0], np.isin(own[foot], own[flush])
    row("highest corner of a large sucker's foot over the skin", over[deep].max(), -0.025, "mm", -np.inf, 0)
    row("highest corner of a small sucker's foot over the skin", over[~deep].max(), 0.05, "mm", 0, 0.1)
    # What one sees from the side: how high the rim stands over the skin right below it.
    high = np.bincount(own[rim], skin.gap(v[rim], k=24)[0]) / np.bincount(own[rim]) / size
    row("rim above the arm beside it, large suckers", np.median(high[size > 1.6]), 0.62, "wide", 0.55, 0.75)
    row("rim above the arm beside it, small suckers", np.median(high[size < 1.4]), 0.77, "wide", 0.65, 0.95)
    # The narrowest place of the stalk of those that have one.
    stalk = np.column_stack([np.bincount(own[waist], x[waist], len(size)) for x in v.T])
    corners = np.bincount(own[waist], minlength=len(size))
    away = np.linalg.norm(v[waist] - stalk[own[waist]] / corners[own[waist], None], axis=1)
    slim = 2 * np.bincount(own[waist], away, len(size)) / np.maximum(corners, 1) / size
    row("waist of a sucker's stalk", slim[corners > 0].mean(), 0.8, "wide", 0.75, 0.85)
    edge = edges(f)
    edge = edge[section[edge].max(1) < ROWS.index("waist")]
    through = pierced(v, edge, v, f, lambda some, at: own[f[at, 0]] == own[edge[some, 0]][:, None], near=40)
    row("suckers that pass through another one", len(np.unique(own[edge[through, 0]])), 0, "", 0, 0)
    through = pierced(v, edge, form["hide_v"], form["hide_f"], near=30)
    row("suckers whose cup touches the skin", len(np.unique(own[edge[through, 0]])), 0, "", 0, 0)


def fins(form):
    v, f, side = form["fins_v"], form["fins_f"], form["fins_side"]
    row("span over both fins", np.ptp(v[:, 1]), 72.9, "mm")
    left = v[side == 0]
    probe = Probe(left, f[side[f[:, 0]] == 0])
    skin = cups.Skin(form["hide_v"], form["hide_f"], form["hide_v"][:, 0] < -90, 6, 0.02)
    gap, out = skin.gap(v, k=12)
    root = left[(gap[side == 0] > 0.8) & (gap[side == 0] < 2)]
    way = np.array([19.5, 7.0, 3.3]) / np.linalg.norm([19.5, 7.0, 3.3])
    row("root of a fin above its foot", np.ptp(root @ way), 20.7, "mm", 18.5, 25)
    for share, wide, thick in FIN:
        y, z = np.interp(share, (0, 1), (16.7, 36.5)), np.interp(share, (0, 1), (7.25, 10.7))
        x = np.arange(-124, -100, 0.2)
        got = np.array([np.append(probe.cuts((a, y, z + 8), -UP), (0, 0))[:2] for a in x])
        flesh = got[:, 1] - got[:, 0]
        # The outline comes from a relative. Here the edges bend gently and the tip is round.
        row(f"breadth of a fin at {share} of its length", 0.2 * (flesh > 0).sum(), wide, "mm", 0.86 * wide, 1.14 * wide)
        row(f"thickness of a fin at {share} of its length", flesh.max(), thick, "mm", 0.8 * thick, 1.25 * thick)
    for k, name in enumerate(("left", "right")):
        own = f[side[f[:, 0]] == k]
        edge = np.vstack([own[:, [0, 1]], own[:, [1, 2]], own[:, [2, 0]]])
        alone = (np.unique(np.sort(edge, 1), axis=0, return_counts=True)[1] != 2).sum()
        row(f"open edges of the {name} fin", alone, 0, "", 0, 0)
    row("deepest place of a fin under the skin", gap.min(), -1, "mm", -2.2, -0.1)
    # The skirt that spreads on the skin is not part of the fin that the evidence measures.
    a, b, c = (v[f[:, i]] for i in range(3))
    face, over = np.cross(b - a, c - a), out[f].mean(1)
    size, high = np.linalg.norm(face, axis=1), gap[f]
    row("area of both fins, one side", 0.25 * size[high.min(1) > 0.8].sum(), 416, "mm2", 354, 478)
    # Where two skins lie on each other they flicker through each other in every renderer.
    angle = np.degrees(np.arccos((face * over).sum(1) / size / np.linalg.norm(over, axis=1)))
    crossing = angle[high.min(1) * high.max(1) < 0]
    row("least angle between the foot of a fin and the skin", crossing.min(), 15, "deg", 10, 30)
    near = np.abs(skin.gap((a + b + c) / 3, k=12)[0]) < 0.05
    row("area of the feet less than 0.05 mm from the skin", 0.5 * size[near].sum(), 50, "mm2", 0, 100)


def joints(probe):
    """The joints of the rig against the evidence, and whether they lie in the flesh that they move."""
    flesh, bodies = Flesh(probe), skeleton.bodies()
    off = [np.linalg.norm(bodies[name][1] - want) for name, want in JOINTS.items()]
    row("joints of the body off their place at most", max(off), 0, "mm", 0, 0.05)
    off = [np.abs(skeleton.starts(name) * 188 / arm.length - SECTIONS).max() for name, arm in skeleton.arms().items()]
    row("joints of the arms off their place at most", max(off), 0, "mm", 0, 0.05)
    outside = [
        name
        for name, (_, place, _) in bodies.items()
        if "fin" not in name and "funnel" not in name and place + 0.05 not in flesh
    ]
    row("joints outside the flesh", len(outside), 0, "", 0, 0)
    if outside:
        print("outside:", ", ".join(outside))


def sides(probe, part):
    """How far the left differs from the right. The proportions are the same, folds and swells are not."""
    v = probe.v[(part < 0) & (np.linalg.norm(probe.v * (1, 0, 1) - (-24, 0, -16), axis=1) > 14)]
    skin = cups.Skin(probe.v, probe.f, np.ones(len(probe.v), bool), 6, 0.02)
    some = v[(v[:, 0] < -5) & (np.abs(v[:, 1]) > 2)][::7]
    off = np.abs(skin.gap(some * (1, -1, 1), k=12)[0])
    row("left against right, body and head, on average", off.mean(), 0.15, "mm", 0.01, 0.4)


def main(out):
    form = steps.load(out / "form.npz")
    v, f, part, far = (form[f"hide_{n}"] for n in ("v", "f", "part", "far"))
    probe, eyes = Probe(v, f), form["eyes_v"]
    trunk(probe, eyes), head(probe, eyes, form["eyes_f"]), pupil(out, eyes, form["eyes_f"])
    mantle_edge(probe), funnel(probe)
    arms(probe, part, far), web(probe), suckers(form), fins(form), joints(probe), sides(probe, part)
    small = pieces_volume(form["suckers_v"], form["suckers_f"]) * 1e6
    # Their feet, which spread on the skin, count here and not in the evidence.
    row("volume of all suckers", small, 5.1, "cm3", 4.1, 6.1)
    # The evidence has 195.7 with the water in the funnel and behind the edge of the mantle, about 2. Its 0.6 for the
    # fins is taken as it stands, because as sculpted their feet spread far over the skin.
    whole = volume(v, f) * 1e6 + small + 0.6
    row("volume inside the skin, with the water in the mantle", whole, 193.7, "cm3", 186, 201)
    closed(v, f, row)
    row("triangles that are only lines", mending.lines(v, f).sum(), 0, "", 0, 0)
    # Most of these lie at the thin rims of the lids, the web and the pocket.
    row("skin shaded over 25 degrees off", 100 * (off_shading(v, f) > 25).mean(), 0, "%", 0, 6)
    count = {n: len(form[f"{n}_f"]) for n in ("hide", "suckers", "fins", "eyes")}
    row("triangles in all", sum(count.values()), 400_000, "", 0, 450_000)
    TABLE.show()
    print("triangles:", ", ".join(f"{n} {c:,}" for n, c in count.items()))


if __name__ == "__main__":
    main(steps.folder(__doc__))
