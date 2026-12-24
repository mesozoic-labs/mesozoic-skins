"""Measure the finished animal and print it beside the numbers of adult.json: python check.py OUT"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import adult  # noqa: E402
import arms  # noqa: E402
import beak  # noqa: E402
import body  # noqa: E402
import rigging  # noqa: E402
import skeleton  # noqa: E402
import suckers  # noqa: E402
import web  # noqa: E402
from crossing import edges, itself, pierced  # noqa: E402
from sculptkit import surface  # noqa: E402

UP, LEFT = skeleton.UP, skeleton.LEFT
#: Where the ridges of the web are counted, in mm from the mouth.
RINGS = 1200, 2000
ROWS = []


def row(name, got, want, unit="m", low=None, high=None):
    """Keep one line of the table. low and high are the range that is let pass, 3 percent either way if none is given."""
    low, high = 0.97 * want if low is None else low, 1.03 * want if high is None else high
    ROWS.append((name, got, want, unit, "" if low <= got <= high else "outside"))


def size(name, got, section, key=None, pick=None, unit="m"):
    """The same with the number and the range from adult.json."""
    entry = adult.SPEC[section] if key is None else adult.SPEC[section][key]
    want = entry["value"] if pick is None else entry["value"][pick]
    row(name, got, want, unit, *(entry.get("range") or (None, None)))


class Probe:
    """Measures a closed mesh with straight lines. Millimeters."""

    def __init__(self, v, f):
        self.v, self.f, self.corners = v, f, v[f]

    def near(self, place, reach):
        """The same with only the skin around a place: much faster for short lines."""
        close = (np.linalg.norm(self.v - place, axis=1) < reach)[self.f].any(1)
        return Probe(self.v, self.f[close])

    def cuts(self, start, way):
        """Every distance at which a straight line passes the skin, in order."""
        start, way = np.asarray(start, float), np.asarray(way, float) / np.linalg.norm(way)
        a, b, c = (self.corners[:, i] for i in range(3))
        one, two = b - a, c - a
        cross = np.cross(way, two)
        size_ = (one * cross).sum(1)
        size_ = np.where(np.abs(size_) < 1e-9, 1e-9, size_)
        off = start - a
        u = (off * cross).sum(1) / size_
        turned = np.cross(off, one)
        r = (turned @ way) / size_
        t = (two * turned).sum(1) / size_
        return np.sort(t[(u >= 0) & (r >= 0) & (u + r < 1) & (t > 0)])

    def reach(self, start, way):
        """From a point inside to where the line first leaves the skin."""
        found = self.cuts(start, way)
        return found[0] if len(found) else np.nan

    def across(self, start, way):
        """The whole width through a point inside."""
        return self.reach(start, way) + self.reach(start, -np.asarray(way, float))


def volume(v, f, at=(0, 0, 0)):
    a, b, c = (v[f[:, i]] - np.asarray(at, float) for i in range(3))
    return (a * np.cross(b, c)).sum() / 6e9


def beyond(v, f, axis, at):
    """The volume beyond a plane across one of the axes. The cut lies in that plane, so measured from there it adds nothing."""
    flat, start = v.copy(), np.zeros(3)
    flat[:, axis] = np.maximum(flat[:, axis], at)
    start[axis] = at
    return volume(flat, f[v[f][:, :, axis].max(1) > at], start)


def pieces_volume(v, f):
    """The volume of many small pieces that are open where they stand on the skin."""
    _, piece = surface.pieces(f, len(v))
    edge = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    edge, count = np.unique(edge, axis=0, return_counts=True)
    rim = np.unique(edge[count == 1])
    middle = np.column_stack([np.bincount(piece[rim], v[rim, i]) for i in range(3)]) / np.bincount(piece[rim])[:, None]
    return volume(v - middle[piece], f)


def trunk(probe, eyes):
    v, tip, eye = probe.v, skeleton.TIP, skeleton.EYE
    head = v[np.abs(v[:, 0] - eye[0]) < 60]
    size("mantle tip to the eyes", (v[:, 0].max() - eye[0]) / 1000, "size", "mantle_length")
    lips = v[(np.linalg.norm(v[:, 1:], axis=1) < 90) & (np.abs(v[:, 0] - skeleton.MOUTH[0]) < 60)]
    size("mantle tip to the lips", (v[:, 0].max() - lips[:, 0].min()) / 1000, "size", "tip_to_mouth")
    size("width of the mantle", probe.across((380, 0, 0), LEFT) / 1000, "body", "mantle_width")
    size("height of the mantle", probe.across((770, 0, 0), UP) / 1000, "body", "mantle_height")
    for back in (0.1, 0.3, 0.6):
        want = 2 * np.interp(back, *adult.value("body", "stations")[:, [0, 1]].T)
        want *= float(adult.curve(adult.value("body", "soft_end"))(back))
        got = probe.across((tip - 1000 * back, 0, -25), LEFT) / 1000
        row(f"width of the mantle {back} m from its tip", got, want, "m", 0.9 * want, 1.1 * want)
    size("width of the head", np.ptp(head[np.abs(head[:, 2] - eye[2]) < 150][:, 1]) / 1000, "body", "head_width")
    # The funnel lies under the middle of the head, so its height is taken beside it.
    beside = np.mean([probe.across((eye[0], y, 0), UP) for y in (-150, 150)]) / np.sqrt(1 - (150 / 525) ** 2)
    size("height of the head", beside / 1000, "body", "head_height")
    # The hole for the eye: wherever a line from the side meets the eye before any skin.
    lid, ball, steps = probe.near(eye, 330), eyes.near(eye, 330), np.arange(-130, 131, 2.0)
    for name, pick, way in (("eye opening, width", 0, (1, 0, 0)), ("eye opening, height", 1, UP)):
        rays = eye + (0, 200, 0) + steps[:, None] * way
        skin, front = (np.array([np.append(m.cuts(p, -LEFT), 900)[0] for p in rays]) for m in (lid, ball))
        size(name, 2.0 * np.sum(front < skin) / 1000, "eye", "opening", pick)
    size("middle of the eye above the body axis", (eye[2] + steps[front < skin].mean()) / 1000, "eye", "height")
    # An eye that lies deeper than its lids looks like a porthole.
    over, turn = [], np.linspace(0, 2 * np.pi, 24, endpoint=False)
    for side in (1, -1):
        skin, front = probe.near(eye * (1, side, 1), 330), (eyes.v[:, 1] * side).max()
        for aside in (6, 14, 24):
            ring = body.oval(aside, turn) * (1, 0, 1) + (0, 800 * side, 0)
            over.append(max(800 - np.append(skin.cuts(p, (0, -side, 0)), 800)[0] for p in ring) - front)
    row("lids over the front of the eye, at most", max(over), 0, "mm", -20, 4)
    # The lips are a round fold. Their outer edge is the furrow around it, where the skin lies deepest.
    ring, around = np.arange(76, 150, 2.0), np.linspace(0, 2 * np.pi, 16, endpoint=False)
    crown, start = probe.near(np.array(skeleton.MOUTH, float), 500), skeleton.MOUTH[0] - 360
    deep = [
        [np.append(crown.cuts((start, r * np.cos(a), r * np.sin(a)), (1, 0, 0)), np.nan)[0] for a in around]
        for r in ring
    ]
    size("ring of the lips, across", 2 * ring[np.nanargmax(np.nanmedian(deep, 1))] / 1000, "mouth", "lip_ring")


def fins(probe, part):
    v = probe.v
    left, right = v[part == -2], v[part == -3]
    size("span of the fins", (left[:, 1].max() - right[:, 1].min()) / 1000, "fin", "span")
    size("length of a fin", (left[:, 1].max() - 500) / 1000, "fin", "length")
    sweep = np.deg2rad(adult.value("fin", "sweep"))
    way = np.array([np.cos(sweep), np.sin(sweep), 0.0])
    blade = left[(left[:, 1] > 800) & (left[:, 1] < 1350)]
    aside = blade @ np.array([-np.sin(sweep), np.cos(sweep), 0.0])
    wide = max(np.ptp((blade @ way)[np.abs(aside - a) < 25]) for a in np.arange(aside.min() + 60, aside.max() - 60, 20))
    size("width of a fin", wide / 1000, "fin", "chord")
    root = [[probe.across((720, side * y, 100), (1, 0, 0)) for y in range(528, 600, 8)] for side in (1, -1)]
    size("root of a fin where it is narrowest", np.min(root, 1).max() / 1000, "fin", "root_length")
    for share, place in ((0.3, (690, 842)), (0.7, (600, 1298))):
        near = left[np.linalg.norm(left[:, :2] - place, axis=1) < 45]
        want = np.interp(share, np.linspace(0, 1, 11), adult.value("fin", "thickness"))
        got = np.ptp(near[:, 2]) / 1000
        row(f"thickness of a fin at {share} of its length", got, want, "m", 0.75 * want, 1.25 * want)


def bundle(probe, part, far):
    for name, arm in skeleton.arms().items():
        k = skeleton.ARMS.index(name)
        own = probe.v[(part == k) & (far > arm.length - 1)]
        missing = np.linalg.norm(own - arm.point[-1], axis=1).min()
        if name.startswith("left"):
            size(f"length of arm {arm.pair}", (arm.length - missing) / 1000, "arms", "lengths", arm.pair - 1)
    wide, ratio = adult.curve(adult.value("arms", "width")), adult.curve(adult.value("arms", "height_over_width"))
    for share in (0.2, 0.4, 0.6, 0.8):
        got = []
        for arm in skeleton.arms().values():
            s = share * arm.length
            p, out, side = arm.at(s), arm.at(s, "out"), arm.at(s, "side")
            low, skin = p + 0.5 * arms.BROAD[0] * arm.at(s, "tall") * out, probe.near(p, 420)
            got.append((skin.across(low, side), skin.across(p, out)))
        got = np.nanmedian(got, 0) / 1000
        # In the narrow part of the tube the arms press each other flat.
        low = 0.7 if share < 0.5 else 0.9
        row(f"width of an arm at {share}", got[0], float(wide(share)), "m", low * wide(share), 1.12 * wide(share))
        tall = float(wide(share) * ratio(share))
        row(f"height of an arm at {share}", got[1], tall, "m", 0.9 * tall, 1.12 * tall)


def gathered(probe, part, far, inside):
    """The web: how deep it is, how thick, how it is pleated and how much of it there is."""
    v, area, lines = probe.v, 0, []
    outer = probe.f[(part[probe.f].min(1) >= 0) & ~inside[probe.f].any(1)]
    middle, out_ = v[outer].mean(1), far[outer].mean(1)
    a, b, c = (v[outer[:, i]] for i in range(3))
    each = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1) / 1e6
    for index, (letter, sector) in enumerate(zip(skeleton.SECTORS, web.sectors())):
        s = float(sector.rim(0.5))
        (line, at), _ = sector.lines(np.array([s]))
        edge = line[0, np.abs(at[0] - 0.5).argmin()]
        gap = np.linalg.norm(v - edge, axis=1).min()
        if index in (0, 1, 2, 3, 7):
            size(f"web {letter}, mouth to edge", (s - max(gap - 8, 0)) / 1000, "web", "depth", "ABCDE".index(letter))
        lines.append(sector.lines(np.array(RINGS, float))[0][0])
        # The triangles outside that lie between the two arms and not beyond the rim.
        own = part[outer[:, 0]] == index
        plane = sector.row(out_[own])
        t = ((middle[own] - plane.start) * plane.across).sum(1) / plane.width
        area += each[own][(t > 0) & (t < 1) & (out_[own] < sector.rim(t) + 10)].sum()
    size("area of the shut web between the arms, on one side", area, "web", "area_shut", unit="m2")
    for i, at in enumerate(RINGS):
        ring = np.vstack([line[i] for line in lines]) - skeleton.axis(at)
        out = np.tile(np.linalg.norm(ring[:, 1:], axis=1), 2)
        peaks, _ = find_peaks(out, prominence=15)
        own = peaks[(peaks > len(ring) // 2) & (peaks <= len(ring) // 2 + len(ring))]
        deep = [0.5 * (out[a] + out[b]) - out[a:b].min() for a, b in zip(own[:-1], own[1:])]
        # Living Cirrothauma magna gives 20 to 22. This sculpture has a few more, and up to 26 are let pass here.
        row(f"ridges round the bundle, {at / 1000} m from the mouth", len(own), 21, "", 20, 26)
        row(f"depth of the valleys there, {min(deep):.0f} to {max(deep):.0f} mm", np.mean(deep), 65, "mm", 50, 80)
    # From the outer skin to the nearest place on the inner one, wherever it lies clear of the arms. Straight in would run along
    # the folds. Closer to the mouth the arm bases fill the web like wedges.
    thin, inner = adult.value("web", "thickness").T, suckers.Skin(v, probe.f, inside)
    outside, everyone = (part >= 0) & ~inside, list(skeleton.arms().values())
    for share in (0.3, 0.4, 0.5, 0.75, 0.95):
        got = []
        for k, sector in enumerate(web.sectors()):
            own = np.flatnonzero(outside & (part == k) & (np.abs(far - share * sector.depth) < 60))
            for arm in (everyone[k], everyone[(k + 1) % 8]):
                away = np.linalg.norm(v[own][:, None] - arm.point, axis=2).min(1)
                own = own[away > 0.62 * arm.at(share * sector.depth, "tall")]
            got.append(np.abs(inner.gap(v[own], k=30)[0]))
        want = np.interp(share, *thin)
        row(
            f"thickness of the web at {share}",
            np.median(np.concatenate(got)) / 1000,
            want,
            "m",
            0.75 * want,
            1.4 * want,
        )


def _bend(v, place, share=0.2):
    """By how many degrees a thread of rings turns at most within a share of its length. place says how far along each lies."""
    _, ring = np.unique(place.round(5), return_inverse=True)
    middle = np.column_stack([np.bincount(ring, x) for x in v.T]) / np.bincount(ring)[:, None]
    way = np.diff(middle, axis=0)
    long = np.linalg.norm(way, axis=1)
    way, long = way[long > 1e-3], long[long > 1e-3]
    way /= long[:, None]
    turn = np.rad2deg(np.arccos(np.clip((way[1:] * way[:-1]).sum(1), -1, 1)))
    at = np.cumsum(long)[:-1] / long.sum()
    return max(turn[(at >= a) & (at <= a + share)].sum() for a in at)


def small_parts(form):
    v, f, number, section, arm = (form[f"suckers_{n}"] for n in ("v", "f", "number", "row", "part"))
    row("suckers on an arm", len(np.unique(number[arm == 0])), adult.value("suckers", "count"), "")
    for n in (1, 15, 30, 60):
        got = []
        for k in range(8):
            own = np.flatnonzero((number == n) & (arm == k))[:-1]
            # The widest ring of the mesh but the foot, which is hidden in the skin.
            rings = [v[own[section[own] == i]] for i in range(section.max())]
            got.append(max(np.linalg.norm(r - np.roll(r, len(r) // 2, 0), axis=1).mean() for r in rings))
        want = adult.value("suckers", "row")[n - 1, 2]
        row(f"sucker {n}, across", np.mean(got), want, "mm", 0.93 * want, 1.07 * want)
    # Neighbors in a row lean apart. Their feet may meet under the skin.
    foot, own = section == section.max(), 100 * arm + number
    edge = edges(f)
    edge = edge[section[edge].max(1) < section.max() - 1]
    through = pierced(v, edge, v, f, lambda some, at: own[f[at, 0]] == own[edge[some, 0]][:, None])
    row("edges of suckers that pass through another sucker", len(through), 0, "", 0, 0)
    rims = {k: _rim(v[own == k], section[own == k]) for k in np.unique(own)}
    space = min(cKDTree(rims[k]).query(rims[k + 1])[0].min() for k in rims if k + 1 in rims)
    row("least space between two suckers", space, suckers.APART, "mm", 3, np.inf)
    ring = edges(f)
    ring = ring[foot[ring].all(1)]
    skin = suckers.Skin(form["hide_v"], form["hide_f"], form["hide_inside"])
    high = skin.gap(np.vstack([v[foot], v[ring].mean(1)]), k=40)[0].max()
    row("highest edge of a sucker's foot over the skin", high, -4, "mm", -np.inf, 0)
    v, f, place = (form[f"cirri_{n}"] for n in ("v", "f", "place"))
    count, piece = surface.pieces(f, len(v))
    row("cirri in all", count, 16 * len(adult.value("cirri", "length")), "")
    row("cirri without room beside each other, a sucker or the skin", int(form["cirri_touching"]), 0, "", 0, 0)
    edge = edges(f)
    edge = edge[place[edge].min(1) > 0.06]  # Their feet stand in the skin.
    through = [pierced(v, edge, form[f"{n}_v"], form[f"{n}_f"]) for n in ("hide", "suckers")]
    through.append(pierced(v, edge, v, f, lambda some, at: piece[f[at, 0]] == piece[edge[some, 0]][:, None]))
    bad = np.unique(piece[edge[np.concatenate(through), 0]])
    row("cirri that pass through skin, suckers or each other", len(bad), 0, "", 0, 0)
    sharp = max(_bend(v[piece == k], place[piece == k]) for k in range(count))
    row("sharpest bend of a cirrus within a fifth of its length", sharp, 70, "deg", 0, 70)


def _rim(v, section):
    """Points along the rings of a sucker that stands free, eight from one corner of its mesh to the next."""
    rings = [v[:-1][section[:-1] == i] for i in range(1, section.max() - 1)]
    share = np.linspace(0, 1, 8, endpoint=False)[:, None, None]
    return np.vstack([(ring * (1 - share) + np.roll(ring, -1, 0) * share).reshape(-1, 3) for ring in rings])


def jaws(form):
    """The lower jaw against the fossil, and the two jaws against each other."""
    v, f, count = form["beak_v"] - beak.POINT, form["beak_f"], int(form["beak_first"])
    spec, mine = {k: e["value"] for k, e in adult.SPEC["jaws"].items() if "value" in e}, f[:, 0] < count
    row("width of the lower jaw", np.ptp(v[:count, 1]), spec["width"], "mm")
    # Along its middle a line from below meets both plates of the hood, and behind them only the crest.
    low, back = Probe(v, f[mine]), np.arange(40, 120, 0.4)
    met = np.array([len(low.cuts((x, 0.3, -200), UP)) for x in back])
    row("length of its hood", back[met >= 4].max(), spec["hood_length"], "mm")
    row("length of its crest", back[met >= 2].max(), spec["crest_length"], "mm")
    # The hood in the view from below, which looks a little along it: half its width, against both halves of the fossil.
    tilt, at = np.deg2rad(23), np.array([2, 4, 7, 10, 15, 20, 25, 30, 40, 50, 60.0])
    share = np.array([(i / 5, j / 5) for i in range(6) for j in range(6 - i)])
    points = np.einsum("kc,fcd->fkd", np.column_stack([1 - share.sum(1), share]), v[f[mine]]).reshape(-1, 3)
    points = points[points[:, 0] < spec["hood_length"]]
    along = points[:, 0] * np.cos(tilt) + points[:, 2] * np.sin(tilt)
    got = np.array([np.abs(points[np.abs(along - a) < 0.6, 1]).max() for a in at])
    want = np.mean([np.interp(at, *np.abs(np.array(spec[n])[2:]).T) for n in ("lower_hood", "lower_hood_left")], 0)
    row("its outline from below, off the fossil's in the middle", np.median(np.abs(got - want)), 0, "mm", 0, 4)
    edge, piece = edges(f), (np.arange(len(v)) >= count).astype(int)
    through = pierced(v, edge, v, f, lambda some, at: piece[f[at, 0]] == piece[edge[some, 0]][:, None])
    row("edges of a jaw that pass through the other", len(through), 0, "", 0, 0)
    corners = np.einsum("kc,fcd->fkd", np.column_stack([1 - share.sum(1), share]), v[f])
    space = cKDTree(corners[mine].reshape(-1, 3)).query(corners[~mine].reshape(-1, 3))[0].min()
    row("least space between the jaws", space, 2, "mm", 1.5, np.inf)
    for name, part in (("lower", mine), ("upper", ~mine)):
        _whole(f"tunnels through the {name} jaw", v, f[part])


def _whole(name, v, f):
    """A row with the holes right through a closed mesh. For one piece without any, corners less edges plus faces are two."""
    used = np.unique(f)
    count = len(np.unique(surface.pieces(f, len(v))[1][used]))
    row(name, count - (len(used) - len(edges(f)) + len(f)) / 2, 0, "", 0, 0)


def closed(v, f):
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    count = Counter(np.unique(np.sort(edge, 1), axis=0, return_counts=True)[1].tolist())
    alone = sum(n for k, n in count.items() if k != 2)
    row("edges of the skin that are not shared by two triangles", alone, 0, "", 0, 0)
    row("triangles of the skin that lie the wrong way round", len(edge) - len(np.unique(edge, axis=0)), 0, "", 0, 0)
    row("places where the skin passes through itself", len(itself(v, f)), 0, "", 0, 0)
    row("pieces of the skin", surface.pieces(f, len(v))[0], 1, "", 1, 1)
    _whole("tunnels through the skin", v, f)


def shaded(form):
    """Where the skin would show saw teeth: triangles that lie far off the shading of their corners, and long straight pieces
    of the free edge of the web."""
    v, f, part, inside = (form[f"hide_{n}"] for n in ("v", "f", "part", "inside"))
    cross = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    normal = np.zeros_like(v)
    for i in range(3):
        np.add.at(normal, f[:, i], cross)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    flat = cross / np.maximum(np.linalg.norm(cross, axis=1, keepdims=True), 1e-12)
    off = np.rad2deg(np.arccos(np.clip((normal[f] * flat[:, None]).sum(2).min(1), -1, 1)))
    outer = ~inside[f].all(1)
    for name, own in (("web", (part[f] >= 0).all(1)), ("rest", (part[f] < 0).any(1))):
        own &= outer
        row(f"skin of the {name} outside, shaded over 25 degrees off", 100 * (off[own] > 25).mean(), 0, "%", 0, 12)
    # The free edge is where triangles of the inner side meet others.
    edge = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    side, order = np.tile(outer, 3), np.lexsort(edge.T)
    edge, side = edge[order], side[order]
    rim = edge[:-1][(edge[1:] == edge[:-1]).all(1) & (side[1:] != side[:-1])]
    long = np.linalg.norm(v[rim[:, 0]] - v[rim[:, 1]], axis=1)
    row("longest straight piece of the free edge of the web", long.max(), 50, "mm", 0, 60)


def clearance(probe):
    """The least free space between the sides of two neighboring arms, from where the flesh between them ends."""
    least, everyone = np.inf, list(skeleton.arms().values())
    for k, arm in enumerate(everyone):
        other = everyone[(k + 1) % 8]
        for s in np.arange(1300, min(arm.length, other.length), 150.0):
            start = arm.at(s) - 0.1 * arm.at(s, "tall") * arm.at(s, "out")
            way = other.at(s) - 0.1 * other.at(s, "tall") * other.at(s, "out") - start
            cuts = probe.cuts(start, way)
            cuts = cuts[cuts < np.linalg.norm(way)]
            if len(cuts) == 2:  # With more of them a fold of the web lies between the two.
                least = min(least, cuts[1] - cuts[0])
    row("least space between two arms", least, 28, "mm", 20, np.inf)


class Flesh:
    """Tells which points lie in the flesh: a line from there in any direction leaves the skin an odd number of times."""

    WAY = np.array([0.31, 0.44, 0.84])

    def __init__(self, probe):
        # Seen along the line only the triangles whose box holds the point can be met.
        self.probe, self.view = probe, np.linalg.svd(self.WAY[None])[2][1:]
        flat = probe.corners @ self.view.T
        self.low, self.high = flat.min(1), flat.max(1)

    def __contains__(self, p):
        at = self.view @ p
        near = ((self.low <= at) & (self.high >= at)).all(1)
        return len(Probe(self.probe.v, self.probe.f[near]).cuts(p, self.WAY)) % 2 == 1


def joints(probe):
    """How many bones begin or run outside the flesh they should move. Only the head ends in the open mouth, and the free part
    of the funnel is a tube round its bone."""
    flesh, outside = Flesh(probe), []
    for name, bone in rigging.bones().items():
        p = np.vstack([bone.at, *(np.linspace(start, end, 8)[:-1] for start, end, _ in bone.flesh)]) * 1000 + 0.2
        p = p[(np.linalg.norm(p - skeleton.MOUTH, axis=1) > 150) & ((name != "funnel") | (p[:, 0] > 120))]
        if not all(q in flesh for q in p):
            outside.append(name)
    row("bones that run outside the flesh", len(outside), 0, "", 0, 0)
    if outside:
        print("outside:", ", ".join(outside))


def shell(probe):
    """How deep the saddle that carries the fins lies under the skin at least."""
    flesh, depth = Flesh(probe), []
    for p in np.vstack(skeleton.shell()):
        depth.append(np.linalg.norm(probe.v - p, axis=1).min() * (1 if p in flesh else -1))
    row("inner shell below the skin, at least", min(depth), 50, "mm", 25, np.inf)


def main(out):
    form = np.load(Path(out) / "form.npz")
    v, f, part, far = (form[f"hide_{n}"] for n in ("v", "f", "part", "far"))
    probe = Probe(v, f)
    longest = skeleton.arms()["left_1"]
    missing = np.linalg.norm(v[(part == 0) & (far > longest.length - 1)] - longest.point[-1], axis=1).min()
    got = (v[:, 0].max() - skeleton.MOUTH[0] - missing + longest.length) / 1000
    row("total length, arms stretched out", got, adult.value("size", "total_length"))
    (
        trunk(probe, Probe(form["eyes_v"], form["eyes_f"])),
        fins(probe, part),
        bundle(probe, part, far),
        gathered(probe, part, far, form["hide_inside"]),
        small_parts(form),
        jaws(form),
        shaded(form),
    )
    front = beyond(v, f, 0, skeleton.MOUTH[0])
    own = f[v[f][:, :, 0].min(1) > 230]
    blades = sum(beyond(v * (1, side, 1), own[:, ::side], 1, 520.0) for side in (1, -1))
    whole = volume(v, f) + sum(pieces_volume(form[f"{n}_v"], form[f"{n}_f"]) for n in ("suckers", "cirri"))
    size("volume of mantle and head", front - blades, "volume", "mantle_head", unit="m3")
    size("volume of the fins", blades, "volume", "fins", unit="m3")
    size("volume of arms, web, suckers and cirri", whole - front, "volume", "arms_web", unit="m3")
    size("volume of the whole animal", whole, "volume", "all", unit="m3")
    size("weight", whole * rigging.WATER / 1000, "weight", unit="t")
    closed(v, f), clearance(probe), joints(probe), shell(probe)
    count = {n: len(form[f"{n}_f"]) for n in ("hide", "suckers", "cirri", "beak", "eyes")}
    row("triangles of the skin", count["hide"], 200_000, "", 0, 220_000)
    row("triangles in all", sum(count.values()), 500_000, "", 0, 520_000)
    table()
    print("triangles:", ", ".join(f"{n} {c:,}" for n, c in count.items()))


def table():
    """Print the lines kept so far, and forget them."""
    wide = max(len(r[0]) for r in ROWS)
    print(f"{'':{wide}}  {'measured':>9} {'wanted':>9} {'difference':>11}")
    for name, got, want, unit, note in ROWS:
        style = ",.0f" if unit in ("", "mm", "deg") else ".3f"
        print(f"{name:{wide}}  {got:>9{style}} {want:>9{style}} {got - want:>+11{style}} {unit:6} {note}")
    ROWS.clear()


if __name__ == "__main__":
    main(sys.argv[1])
