"""Paint the skin: color and relief for every pixel of the images of the body, the arms and the fins.

Every color and height is worked out from the place on the animal and from numbers that change smoothly over its skin.
So the paint runs on over all cuts by itself, from the body to the arms, from the outside of the web to its inside and
out over the fins.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

import adult
import animal
import arms
import body
import cells
import charts
import details
import fins
import flow
import funnel
import packing
import skeleton
from sculptkit import atlas, creases, surface, tones
from sculptkit.surface import step

#: Pixels to a side of the images. The relief gets RELIEF at most: the finest grain is in the material (see stage.py).
#: PLAIN at most are for the image that MuJoCo shows. It knows no relief, so there the light on it is painted in.
SIZES, RELIEF, PLAIN = {"body": 4096, "arms": 4096, "fins": 1024}, 2048, 2048
#: Which row of cells.open says how many color cells some colors of the skin have. Those that are not here have none
#: that one can see.
CELLS = {
    "back": "mantle_back", "mantle_end": "mantle_end", "side": "mantle_side", "belly": "mantle_belly",
    "head_top": "head_top", "eye_ring": "eye_ring", "eye_bar": "head_top", "funnel": "funnel",
    "arm_back": "arm_back_near", "arm_side": "mantle_side", "arm_far": "arm_back_far", "web_outside": "web_outside",
    "web_outer_half": "web_outside", "web_edge": "mantle_back", "web_inside": "web_inside",
    "sucker_side": "between_sucker_rows", "fin_upper": "fin_upper", "fin_outer": "fin_upper", "clouds": "mantle_end",
    "pale_spots": "web_outside",
}  # fmt: skip
#: So many cells of all four kinds stand on a mm2 where every field of cells.py has one. Only the two dark kinds are
#: drawn: 82 fields on a mm2, of which about 45 on the back show a dot.
FULL = 235
#: How many mm away something is that is nowhere near.
AWAY = 99.0
#: Down from this height in mm over the skin the foot of a fin is shaded more and more like the skin itself.
FOOT = 0.6
#: How wide the smooth ring round the opening of an eye is, and how far out the outer lip of the mouth lies, in mm.
RIM, LIP = adult.value("eye", "ring"), float(adult.value("mouth", "lips")[0]) / 2


def _even(graph, values, rounds):
    """Values at the vertices, spread softly over the skin."""
    for _ in range(rounds):
        values = 0.5 * values + 0.5 * (graph @ values)
    return values


def _round(v):
    """What every place on mantle and head has, whether on the skin or on a fin: how far up on the round of the body it
    lies, 1 on the back and -1 on the belly, how far in front of the edge of the mantle, and how many degrees from the
    middle of the belly."""
    ahead, angle = body.beside_edge(v)
    return {"up": -np.cos(np.deg2rad(angle)), "slit": np.clip(ahead, -40, 40), "angle": angle}


#: What the skin of a fin has none of.
NOWHERE = {
    "arm": 0.0, "low": 0.0, "far": 0.0, "end": AWAY, "web": 0.0, "inner": 0.0, "left": -AWAY, "eye": AWAY, "tube": 0.0,
    "bore": 0.0, "tube_end": AWAY, "within": 0.0, "socket": 0.0, "hollow": 0.0,
}  # fmt: skip


def prepare(hide):
    """The way the skin faces at each vertex, everything else about it that the painter needs, and the lines of its
    folds."""
    v, f, part, far, turn = (hide[name] for name in ("v", "f", "part", "far", "turn"))
    x, y, z = v.T
    normal, fine, _ = surface.cavities(v, f)
    graph = surface.neighbors(f, len(v))
    out = _round(v) | {"fin": 0 * x, "out": 0 * x, "foot": 0 * x}

    # The arms and the web. On the head behind them they fade out.
    front = np.flatnonzero(x > -14)
    own, s, angle, reach = animal.field().relief.beside(v[front])
    free = part[front] >= 0
    s, angle = np.where(free, far[front], s), np.where(free, turn[front], angle)
    out["arm"] = step(x, -10, 3)
    up = np.ones(len(v))
    up[front] = np.sin(angle)
    out["up"] = _even(graph, out["up"] + out["arm"] * (up - out["up"]), 2)
    out["far"] = np.where(part >= 0, far, 0)
    long = np.array([arm.length for arm in skeleton.arms().values()])
    out["end"] = np.where(part >= 0, long[part] - far, AWAY)
    # The arms on the belly side are paler near the head.
    out["low"] = out["arm"] * step(-z / np.maximum(np.hypot(y, z), 1), 0.1, 0.95) * (1 - step(far, 30, 110))
    off, left, _ = animal.field().web.beside(v)
    plain = np.full(len(v), AWAY)
    for k, arm in enumerate(skeleton.arms().values()):
        some = own == k
        plain[front[some]] = arms.plain(arm, s[some], angle[some])
    aside = np.zeros(len(v))
    aside[front] = reach / plain[front] - 1
    web = (x < 45) * step(aside, 0.0, 0.6) * step(left, -1.5, 0.5) * step(x, -9, 0)
    out["web"], out["left"] = _even(graph, web, 1), np.clip(left, -20, 40)
    # What looks to the mouth: the skin between the suckers and all that the web closes in.
    inner = np.zeros(len(v))
    inner[front] = step(-np.sin(angle), 0.30, 0.72) * step(x[front], -4, 0)
    # The web leans outward, so its inner side looks to the axis of the crown and a little forward.
    round_ = np.maximum(np.hypot(y, z), 1)
    toward = 0.5 * normal[:, 0] - 0.87 * (normal[:, 1] * y + normal[:, 2] * z) / round_
    closed = step(left, -1.0, 6.0) * step(-off, -0.12, 0.12) * step(toward, -0.2, 0.2) * step(x, -4, 0)
    out["inner"] = _even(graph, np.maximum(inner, closed), 1)

    # Round the eyes, and what is hidden behind them.
    *_, w, eye = body.lids(v)
    out["eye"] = np.where((w > 0.5) & (np.abs(x - skeleton.EYE[0]) < 22), np.clip(eye, -5, 40), 40)
    out["socket"] = step(0.5 * adult.value("eye", "ball") - body.from_eye(v), 0.3, 0.8)

    # The funnel and its bore, and the pocket behind the edge of the mantle.
    shut, lifted = body.outline(v)
    _, wall, _ = body.opened(v, shut + body.rolled(v) + body.fold(v), lifted)
    along, *_ = funnel.beside(v)
    gap, last = funnel.outside(v), funnel.line()[-1]
    box = ((v > funnel.BOX[0]) & (v < funnel.BOX[1])).all(1)
    tube = box * (1 - step(gap, 0.15, 0.7)) * step(np.abs(wall), 0.15, 0.45) * step(along, 2, 9)
    out["tube"], out["bore"] = _even(graph, tube, 1), _even(graph, tube * step(-gap, 0.3, 0.6), 1)
    out["tube_end"] = np.where(box, last - along, AWAY)
    pocket = (out["angle"] < body.ENDS[1] + 4) * step(-out["slit"], 0.2, 1.6) * step(-shut, 0.8, 1.5) * (x > -62)
    out["within"] = _even(graph, pocket * (1 - tube), 1)

    out["open"] = _even(graph, surface.openness(v, f, normal, 20, 0.02), 2)
    out["hollow"] = np.tanh(fine / 0.05)
    lines = creases.Lines(v, f, flow.ways(hide, normal), flow.CELL)
    return normal, out, lines


def _level(v, normal, high, skin):
    """Relief in mm for the feet of the fins, which dive into the skin at an angle. It turns the light on them back to
    that on the skin beneath, so that no edge shows. high says how far above it each vertex lies and skin which way it
    faces there."""
    out = np.zeros(len(v))
    turned = (normal - skin) * ((1 - step(high, 0, FOOT)) * (high > -0.1))[:, None]
    for own in np.split(np.arange(len(v)), 2):
        rings = own[:-2].reshape(-1, fins.AROUND)
        way, lean = np.diff(v[rings], axis=0), 0.5 * (turned[rings][1:] + turned[rings][:-1])
        out[rings[1:]] = np.cumsum((way * lean).sum(2), 0)
        out[own] += (out[rings[-1]].mean() - out[own]) * step(high[own], FOOT, 3)
    return out


def on_fins(form):
    """What prepare() gives, for the fins, which spread on the skin with their feet."""
    v, f = form["fins_v"], form["fins_f"]
    ground = fins.ground(form["hide_v"], form["hide_f"])
    normal = surface.normals(v, f)
    out = _round(v) | {name: np.full(len(v), value) for name, value in NOWHERE.items()}
    high, skin = ground.gap(v, k=12)
    out |= {"out": form["fins_far"], "fin": step(high, 0.0, 3.5)}
    out["foot"] = _level(v, normal, high, skin)
    # Fine rays fan out from the root to the edge.
    side = np.where(form["fins_side"] == 0, 1.0, -1.0)
    root = np.column_stack([0 * side - 112.0, 12.0 * side, 0 * side + 3.0])
    way = v - root
    way -= (way * normal).sum(1, keepdims=True) * normal
    return normal, out, creases.Lines(v, f, way / np.linalg.norm(way, axis=1, keepdims=True), 0.8)


def _mix(a, b, share):
    """From a to b. pattern.mix() does the same but rounds the last digit in another way."""
    share = np.asarray(share, np.float32)[:, None]
    return a * (1 - share) + b * share


class Painter:
    """Colors and heights for any points of the skin."""

    def __init__(self, lines):
        self.lines, self.cells, self.tone = lines, cells.Cells(), {}
        for name in adult.SPEC["colors"]:
            if name == "about":
                continue
            many, opened = adult.value("cells", "open")[CELLS[name]] if name in CELLS else (0, 0)
            # The fourth and the fifth value: how many fields have a cell, and how wide these are open.
            row = [*tones.lab(adult.value("colors", name) / 255), min(many / FULL, 1), 0.4 + opened]
            self.tone[name] = np.array([row], np.float32)
        self.size = {name: adult.value("relief", name) for name in adult.SPEC["relief"] if name != "about"}

    # ------------------------------------------------------------------------------------------------------- color
    def average(self, s):
        """The color of the skin as one sees it from a little way off, with its cells: rows of L*, a*, b*, how many
        fields have a cell and how wide these are open."""
        t, (x, y, z), p = self.tone, s.p.T, s.p
        # No border runs straight, but all are wide: toward the belly the cells get fewer and fewer.
        loose = 0.08 * creases.grain(p, 12, 3) + 0.05 * creases.grain(p, 3.5, 4)
        up = s.up + loose
        c = _mix(t["side"], t["back"], step(up, -0.05, 0.85))
        c = _mix(c, _mix(t["belly"], t["sheen"], 0.15 + 0 * x), step(-up, -0.05, 1.0))
        head = step(x + 4 * loose, -34, -22) * (1 - step(x, -4, 6))
        c = _mix(c, t["head_top"], 0.9 * head * step(up, 0.10, 0.75))
        end = 1 - step(x + 9 * loose, -126, -112)
        c = _mix(c, t["mantle_end"], end * (0.35 + 0.65 * step(up, -0.85, 0.1)))
        # The cells stand closer along the edge of the mantle. All pale it would look cut out of paper.
        behind = -s.slit + 14 * loose
        hem = step(-s.slit, -0.3, 0.4) * (1 - step(s.angle, 70, 100)) * (1 - s.arm)
        c = _mix(c, t["side"], hem * (0.35 * (1 - step(behind, 0.5, 5.0)) + 0.4 * (1 - step(behind, 0.2, 1.2))))
        if (s.fin > 0).any():
            c = _mix(c, self.blade(s, loose, c), s.fin)
        c = _mix(c, self.front(s, up, loose), s.arm)
        # The bulges of the eyes are as dark as the head between them, and the narrow ring round the lids shines.
        near = 1 - step(s.eye + 9 * loose, 2.5, 8.5)
        c = _mix(c, t["head_top"], 0.75 * near * step(z, -4, 6) * (1 - s.arm))
        ahead = step(x, -13, -8) * (1 - step(x, 0, 12)) * (np.abs(y) > 8)
        bar = ahead * np.exp(-(((z - 4.6 + 0.16 * (x + 9) + 5 * loose) / 2.6) ** 2)) * (1 - s.inner)
        c = _mix(c, t["eye_bar"], 0.55 * bar)
        ring = step(s.eye, -0.3, 0.25) * (1 - step(s.eye + 0.56 * creases.grain(p, 1.4, 12), 0.3, RIM + 1.1))
        c = _mix(c, t["eye_ring"], 0.72 * ring)
        c = _mix(c, 0.35 * t["eye_bar"], (1 - step(s.eye, -0.45, -0.05)) * (s.eye > -4.9))
        if (s.tube > 0).any():
            c = _mix(c, self.funnel(s, loose), s.tube)
        c = _mix(c, t["mantle_inside"], s.within)
        return _mix(c, 0.35 * t["eye_bar"], s.socket)

    def blade(self, s, loose, beside):
        """The fins. The color of the skin beside them runs on over the blade and thins out toward the edge, where light
        shines through. The underside is paler, and rays run out on both."""
        t = self.tone
        c = _mix(beside, t["fin_upper"], 0.35 * step(s.out, 0.0, 0.3))
        c = _mix(c, t["fin_outer"], 0.35 * step(s.out + 0.5 * loose, 0.3, 1.0))
        c = _mix(c, t["fin_lower"], 0.5 * step(-s.n[:, 2] + 0.3 * loose, -0.25, 0.35))
        c[:, 0] -= 3.0 * np.clip(self.lines.smear(s.p, 0.7, 44, steps=24), -1.5, 2) * step(s.out, 0.1, 0.4)
        return c

    def funnel(self, s, loose):
        """The funnel, a thin pale tube with a darker lip. It has more cells on its upper side and toward its root, and
        bands of muscle run along it under the skin."""
        t = self.tone
        above, root = step(s.n[:, 2] + 5 * loose, -0.1, 0.9), step(s.tube_end + 30 * loose, 4, 22)
        c = _mix(t["funnel"], t["side"], np.maximum(0.75 * above, 0.25 * root + 0.4 * root * above))
        c = _mix(c, t["side"], 0.45 * step(cells.freckled(s.p, 4.0, 47), 0.5, 1.7))
        c = _mix(c, t["back"], 0.5 * (1 - step(s.tube_end + 5 * loose, 0.3, 2.4)))
        c[:, 0] += 1.1 * np.clip(self.lines.smear(s.p, 0.9, 43, steps=30), -2, 2)
        return _mix(c, t["funnel_inside"], s.bore * step(s.tube_end, 0.3, 2.5))

    def front(self, s, up, loose):
        """The arms, the web between them and the mouth."""
        t, (x, y, z) = self.tone, s.p.T
        back = _mix(t["arm_back"], t["arm_far"], step(s.far + 40 * loose, 70, 135))
        back = _mix(back, t["arm_tip"], 1 - step(s.end + 20 * loose, 14, 40))
        # The color of the arms runs on over the web. It gets paler toward the edge, where light shines through, but the
        # cells go on. The edge itself is a dark line.
        c = _mix(t["arm_side"], back, step(np.maximum(up, 0.45 * step(s.left, -9, 3)), -0.05, 0.75))
        web = _mix(t["web_outside"], back, 0.4 * step(s.left + 20 * loose, 5, 14))
        web = _mix(web, t["web_outer_half"], 0.5 * (1 - step(s.left + 25 * loose, 0, 11)))
        c = _mix(c, web, s.web)
        c = _mix(c, t["side"], 0.75 * s.low * step(up, 0, 0.6))
        inside = _mix(t["sucker_side"], t["web_inside"], s.web)
        # Muscles in the web shine through as white strands.
        strand = self.lines.smear(s.p, 0.55, 41, steps=24) if (s.web > 0.02).any() else 0 * x
        inside = _mix(inside, t["web_strands"], 0.75 * s.web * step(strand, 0.7, 1.7))
        away = np.hypot(y, z)
        lips = (np.abs(x) < 6) * (1 - step(away, LIP + 0.4, LIP + 1.6))
        inside = _mix(inside, t["lips"], lips)
        inside = _mix(inside, 0.4 * t["eye_bar"], lips * step(-x, 0.6, 2.8))
        c = _mix(c, inside, s.inner)
        rim = np.exp(-((np.maximum(np.abs(s.left - 0.25), 0) / 0.45) ** 2)) * s.web
        return _mix(c, t["web_edge"], 0.6 * rim * (1 - 0.8 * s.inner))

    def pattern(self, s, c):
        """Soft dark clouds, pale spots, and the small differences that every skin has."""
        t, p = self.tone, s.p
        colored = (1 - s.inner) * (1 - s.within) * (1 - s.bore) * (1 - s.socket) * (1 - 0.3 * s.fin)
        above = colored * step(s.up, -0.55, 0.25) * (1 - 0.7 * s.low)
        cloud = step(cells.freckled(p, 17, 21), 0.35, 1.5) * (1 - s.arm)
        c = _mix(c, t["clouds"], 0.42 * above * cloud * (1 - s.web))
        # Along the arms they stand in a row as uneven bands with paler skin between them, and fade toward the tips.
        band = cells.freckled(p * (1, 0.6, 0.6), 13, 27)
        strong = above * s.arm * (1 - s.web) * (1 - 0.8 * step(s.far, 80, 165))
        c = _mix(c, t["clouds"], 0.62 * strong * step(band, 0.1, 1.2))
        c = _mix(c, t["pale_spots"], 0.32 * strong * step(-band, 0.2, 1.3))
        cloud = np.maximum(cloud, s.arm * step(band, 0.1, 1.2))
        spot = step(cells.freckled(p, 5.5, 31), 1.25, 2.4) * (1 - cloud)
        c = _mix(c, t["pale_spots"], 0.3 * above * spot * (1 - step(s.far, 40, 120)))
        c[:, 0] += 0.9 * creases.grain(p, 1.6, 5) + 1.2 * creases.grain(p, 5, 6)
        lively = colored * (0.3 + 0.7 * step(s.up, -0.7, 0.1))
        c[:, 1] += (0.9 * creases.grain(p, 3.0, 7) + 0.7 * creases.grain(p, 14, 9)) * lively
        c[:, 2] += (0.9 * creases.grain(p, 3.6, 8) + 0.9 * creases.grain(p, 17, 10)) * lively
        # Neighbors open together.
        c[:, 4] *= 1 + colored * (0.06 * creases.grain(p, 4.0, 32) + 0.05 * creases.grain(p, 1.3, 33))
        return c

    # ------------------------------------------------------------------------------------------------------ relief
    def _run(self, out, s, share, name, seed, dark=1.0, **shape):
        """Folds along the lines of the skin, only worked out where there are any. They have a share of their full
        height, in mm, and darken the color by the same share."""
        (spacing, height), own = self.size[name], share > 0.02
        if own.any():
            deep = share[own] * self.lines.folds(s.p[own], spacing, seed, **shape)
            out.relief[own] -= height * deep
            out.dark[own] += dark * np.minimum(deep, 1.2)

    def folds(self, s):
        """The relief in mm, and how deep in a groove each point lies from 0 to 1."""
        x, _, z = s.p.T
        p, out = s.p, SimpleNamespace(relief=np.zeros(len(x), np.float32), dark=np.zeros(len(x), np.float32))
        outside = (1 - s.within) * (1 - s.socket) * (1 - s.tube)
        body_ = outside * (1 - s.arm) * (1 - s.fin)
        # Folds lie in soft patches with smooth skin between them. Close ones that are alike everywhere look combed.
        patch = np.clip(0.6 + 0.6 * creases.grain(p, 13, 91), 0.05, 1.3)
        back, soft = step(s.up, 0.0, 0.7), {"steps": 24, "wide": 1.3}
        nape = step(x, -48, -41) * (1 - step(x, -28, -22)) * back
        self._run(out, s, body_ * patch * 0.5 * (1 - nape) * (1 - step(x, -40, -30)), "mantle", 71, 0.5, **soft)
        self._run(out, s, body_ * nape * np.clip(patch, 0.4, 1.2), "nape", 72, 0.8, start=-0.1, **soft)
        near = 1 - step(s.eye, 4.5, 9)
        top = step(x, -29, -23) * (1 - step(x, -6, 1)) * back * (1 - near)
        self._run(out, s, body_ * top * patch, "head_top", 73, 0.6, **soft)
        self._run(out, s, body_ * near * step(s.eye, RIM - 0.1, RIM + 1.1) * patch, "eye_bulge", 74, 0.6, **soft)
        cheek = step(x, -33, -28) * (1 - back) * (1 - near)
        self._run(out, s, body_ * cheek * patch * 0.8, "cheek", 75, 0.6, **soft)
        self._run(out, s, s.tube * (1 - s.bore), "funnel", 76, 0.6)
        # Pleats of the thin lid, which point to the pupil, and those of the soft edge of the mantle.
        spacing, height = self.size["eye_ring"]
        middle = skeleton.EYE * np.array([1, 0, 1])
        around = np.arctan2((z - middle[2]) * 1.25, x - middle[0])
        pleat = np.sin(2 * np.pi * 5.0 / spacing * around + 1.5 * creases.grain(p, 1.5, 77))
        ring = step(s.eye, 0.0, 0.4) * (1 - step(s.eye, RIM - 0.3, RIM + 0.5)) * (s.eye < 5)
        out.relief += 0.4 * height * ring * pleat * np.clip(0.6 + 0.5 * creases.grain(p, 2.0, 78), 0, 1.2)
        # They come in groups and are not equally long, or the edge would look sewn.
        reach = 2.2 + 0.9 * creases.grain(p, 2.6, 80)
        lip = (1 - step(np.abs(s.slit + 0.6), 0.5, np.maximum(reach, 1.0))) * (1 - step(s.angle, 70, 95)) * body_
        fine, broad = (creases.grain(p * (0.35, 1, 1), size, seed) for size, seed in ((0.8, 79), (1.9, 89)))
        out.relief += lip * np.clip(0.55 + 0.6 * creases.grain(p, 5.0, 90), 0, 1.4) * (0.034 * fine + 0.030 * broad)

        outer, free = 1 - s.inner, s.arm * (1 - s.web)
        slim = 1 - step(s.far, 90, 165)
        base = s.arm * outer * (1 - step(s.far, 22, 48))
        self._run(out, s, base * (1 - 0.6 * s.web) * patch, "arm_bases", 81, 0.7, **soft)
        self._run(
            out, s, free * outer * step(s.far, 22, 48) * (0.25 + 0.75 * slim) * patch * 0.45, "arm_bases", 82, 0.4
        )
        self._run(out, s, free * s.inner * step(s.far, 6, 11) * (0.15 + 0.85 * slim), "sucker_side", 83, 0.6, steps=16)
        self._run(out, s, s.web * outer, "web_outside", 84, 0.7, steps=30, wide=1.4)
        self._run(out, s, s.web * s.inner, "web_inside", 85, 0.7, steps=30, wide=1.4)
        # Rays run out over the fins.
        self._run(out, s, s.fin * step(s.out, 0.12, 0.4), "fin_upper", 86, 0.4, steps=24, close=creases.CLOSER)
        out.relief += s.foot
        return out

    def __call__(self, s):
        fold, c = self.folds(s), self.pattern(s, self.average(s))
        light = tones.linear(tones.srgb(c[:, :3]))
        # Close to the tips of the arms the cells are smaller than a pixel, all but a few.
        many = c[:, 3] * (0.12 + 0.88 * step(s.end, 8, 50))
        light = self.cells(s.p, light, np.clip(many, 0, 1), np.clip(c[:, 4], 0.2, 1.3))
        # Pigment gathers in the grooves.
        light = light * (1 - 0.16 * np.tanh(1.5 * fold.dark) - 0.05 * np.clip(s.hollow, 0, 1))[:, None]
        return {"color": tones.encoded(light), "relief": fold.relief}


def _gleam(v, tight):
    """How the skin shines: 1 where it is stretched tight, 0 elsewhere, and less in soft patches, or the gleam would run
    over the round of the mantle as one white bar, as on plastic."""
    return tight - (1 - tight) * 1.2 * step(cells.freckled(v, 7, 51), -0.5, 1.2)


def flesh(hide, carry):
    """How much light soaks into the skin at each vertex, where it is so thin that it comes out on the other side, and
    how it shines."""
    x = hide["v"][:, 0]
    much = {name: adult.value("glow", name)[0] for name in ("body", "arms", "tips", "web")}
    out = much["body"] + (much["arms"] - much["body"]) * carry["arm"]
    out = out + (much["tips"] - out) * (1 - step(carry["end"], 25, 60))
    thin = np.maximum(carry["web"] * (1 - step(carry["left"], 4, 14)), carry["tube"])
    out = out + (much["web"] - out) * np.maximum(carry["web"], carry["tube"])
    # Two meshes meet at this ring. Light that goes in on one side does not come out on the other one.
    out = out * step(np.abs(x - charts.RING), 0.0, 4.0)
    tight = np.maximum(1 - step(carry["eye"], 1.0, 5.0), 0.6 * carry["tube"] * (1 - step(carry["tube_end"], 0.5, 4)))
    return out, np.maximum(thin, 1 - step(carry["end"], 15, 50)), _gleam(hide["v"], tight)


def _smaller(image, most):
    """An image with at most so many pixels to a side."""
    few = min(len(image), most)
    many = len(image) // few
    return image.reshape(few, many, few, many, *image.shape[2:]).mean((1, 3))


def _save(folder, name, images):
    lit = tones.encoded(_smaller(tones.linear(images["lit"]), PLAIN))
    images = {"color": images["color"], "lit": lit, "relief": _smaller(images["relief"], RELIEF)}
    return atlas.save_small(folder, name, images, 0.0005)


def paint(form, out, share=1.0, only=None, say=print):
    """Lay the skin out flat, paint every image into OUT/textures, and return what stage.animal() needs. form holds the
    arrays of form.npz. share makes the large images smaller, and only names the ones to paint, both to try things
    out."""
    folder = Path(out) / "textures"
    folder.mkdir(parents=True, exist_ok=True)
    hide = {name: form[f"hide_{name}"] for name in ("v", "f", "part", "far", "turn", "inside")}
    normal, carry, lines = prepare(hide)
    made = {"normal": normal} | dict(zip(("flesh", "thin", "wet"), flesh(hide, carry)))
    say("measured the skin")
    painter = Painter(lines)
    for name, (f, piece, fine) in charts.cut(hide).items():
        if only and name not in only:
            continue
        uv = packing.packed(atlas.lay_out(hide["v"], f, piece, fine, 60, 0.03, 6, 0.002, 0.2)[0])
        size = int(SIZES[name] * share)
        images = atlas.bake(hide["v"], f, uv, size, painter, normal, carry, carry["open"], chunk=1_500_000)
        made |= {f"{name}_f": f, f"{name}_uv": uv, f"{name}_depth": _save(folder, name, images)}
        wide = np.median(atlas.pixels(hide["v"], f, uv, size))
        say(f"{name}: {len(f):,} triangles, {atlas.covered(uv):.0%} of the image used, {wide:.3f} mm to a pixel")
    if not only or "fins" in only:
        normal, carry, lines = on_fins(form)
        v, f, size = form["fins_v"], form["fins_f"], int(SIZES["fins"] * share)
        uv = details.fin_places(form, normal)
        images = atlas.bake(v, f, uv, size, Painter(lines), normal, carry)
        made |= {"fins_uv": uv, "fins_depth": _save(folder, "fins", images)}
        made["fins_wet"] = _gleam(v, np.interp(form["fins_far"], (0.1, 0.6), (0, 0.5)))
        say("fins")
    places, images = details.paint(form)
    for name, image in images.items():
        Image.fromarray(atlas.as_bytes(image)).save(folder / f"{name}.png")
    return made | {f"{name}_uv": uv for name, uv in places.items()}
