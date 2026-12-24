"""Paint the skin: color and relief for every pixel of the three large images.

Every color and height is worked out from the place on the animal and from numbers that change smoothly over its skin. So the
paint runs on over all cuts by itself, from arm to arm, from the outside of the web to its inside and from head to web.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.sparse.csgraph import dijkstra

import adult
import body
import charts
import creases
import details
import fins
import skeleton
import tones
from sculptkit import atlas, surface
from sculptkit.pattern import noise, wrinkles
from sculptkit.surface import step

MOUTH, EYE = skeleton.MOUTH, skeleton.EYE
#: Pixels to a side of the large color images. The inside of the web is so dark and soft that nobody sees more, even from 1 m
#: away. The relief never gets more than RELIEF: the finest creases are not in it but in the material (see stage.py).
SIZES, RELIEF = {"body": 4096, "outside": 4096, "inside": 2048}, 2048
#: Pale patches in the skin: their middle, half length and half height in mm, tilt in degrees and strength. They have no edge but
#: fade from the middle on. One lies under each eye and one over the root of each fin. Left and right are not alike.
PATCHES = {
    1: ((14, 470, -190, 200, 90, -9, 0.33), (726, 560, 250, 205, 115, 7, 0.18)),
    -1: ((46, 474, -182, 175, 100, -3, 0.33), (680, 560, 246, 195, 120, -5, 0.23)),
}


def shelter(v, f, normal, reach=500.0, rays=48, seed=5):
    """How much of the open water each vertex sees, from 0 in a deep fold to 1."""
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
    rng = np.random.default_rng(seed)
    height, turn = np.sqrt((np.arange(rays) + 0.5) / rays), 2.39996 * np.arange(rays)
    flat = np.sqrt(1 - height**2)
    way = np.column_stack([flat * np.cos(turn), flat * np.sin(turn), height])
    side = np.cross(normal, np.where(np.abs(normal[:, :1]) < 0.7, [[1.0, 0, 0]], [[0, 1.0, 0]]))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    other, spin = np.cross(normal, side), rng.random(len(v)) * 2 * np.pi
    out = np.empty(len(v))
    start = v + 0.6 * normal
    for i in range(len(v)):
        c, s = np.cos(spin[i]), np.sin(spin[i])
        a, b = c * side[i] + s * other[i], c * other[i] - s * side[i]
        total = 0.0
        for ray in way @ np.stack([a, b, normal[i]]):
            hit = tree.ray_cast(start[i], ray, reach)[3]
            total += 1.0 if hit is None else (hit / reach) ** 0.7
        out[i] = total / rays
    return out


def _upward(v, own):
    """How far up on the round of the body each vertex lies: 1 on the back, 0 on the flanks, -1 on the belly. Folds and pleats do
    not count, so that the back stays dark in one piece."""
    x = np.arange(-6200, 2100, 50.0)
    middle = np.full((len(x), 2), np.nan)
    size = middle.copy()
    for i, at in enumerate(x):
        near = own & (np.abs(v[:, 0] - at) < 60)
        if near.sum() > 20:
            low, high = np.percentile(v[near][:, 1:], (1, 99), axis=0)
            middle[i], size[i] = (low + high) / 2, (high - low) / 2
    good = np.isfinite(middle[:, 0])
    middle, size = (
        np.column_stack([gaussian_filter1d(np.interp(x, x[good], a[good, k]), 3) for k in (0, 1)])
        for a in (middle, size)
    )
    off = np.column_stack(
        [(v[:, k + 1] - np.interp(v[:, 0], x, middle[:, k])) / np.interp(v[:, 0], x, size[:, k]) for k in (0, 1)]
    )
    return off[:, 1] / np.maximum(np.linalg.norm(off, axis=1), 0.35)


def prepare(hide):
    """Everything about each vertex that the painter needs."""
    v, f, part, far, inside, across = (hide[k] for k in ("v", "f", "part", "far", "inside", "across"))
    normal, fine, broad = surface.cavities(v, f)
    web, x, y = part >= 0, v[:, 0], v[:, 1]
    out = {"normal": normal}
    way = creases.ways(v, f, part, far, inside, normal)
    lines = creases.Lines(v, f, way)
    graph, links = surface.neighbors(f, len(v)), charts.edges(v, f)

    # From the outside, 0, to the inside, 1, softly round the rim of the web and the edges of the free arms.
    turned = inside.astype(float)
    for _ in range(7):
        turned = 0.5 * turned + 0.5 * (graph @ turned)
    out["turned"] = turned
    # Distance from the mouth. The skin of the head goes on counting where the arms end, so that no edge shows there.
    out["back"] = np.where(web, far + 40, np.where(inside, 240, -x - 205))
    out["web"] = web * step(far, 200, 520)
    # Sideways from the middle of an arm: 0 there, 1 where the web begins, 1.5 halfway to the next arm. On the head it is 0.
    aside = np.where(web, np.minimum(across, 3 - across), 0) * step(far, 200, 520)
    out["aside"] = aside
    half = np.zeros(len(v))
    for k, arm in enumerate(skeleton.arms().values()):
        for unit, own in ((k, across < 1.5), ((k - 1) % len(skeleton.ARMS), across >= 1.5)):
            own = own & (part == unit)
            half[own] = 0.5 * arm.at(far[own], "wide")
    out["strip"] = np.where(web, np.minimum(aside, 1) * half, 0)
    out["half"] = np.where(web, half, 145)
    # Over the skin to the rim of the web.
    edge = np.flatnonzero(web & (across > 1.05) & (across < 1.95) & _borders(f, inside))
    out["rim"] = np.minimum(dijkstra(links, indices=edge, min_only=True, limit=700), 700)

    fin = (part < -1) | (~web & ~inside)
    blade = step(np.abs(y), 560, 700) * fin
    # The colors of the fin begin more slowly than its ribs.
    out["fin"], out["fin_tone"] = blade, step(np.abs(y), 520, 860) * fin
    # How far each point lies from the whole rim, from the edge toward the mantle tip and from the edge toward the eyes.
    end = fins._outline()[1]
    rim, (mantle, foot), eyes = fins.edge(v), fins.edge(v, 0, end + 1), fins.edge(v, end)
    for name, gap in (("fin_rim", rim[0]), ("fin_mantle", mantle), ("fin_eyes", eyes[0])):
        out[name] = np.where(np.abs(y) > 500, gap, 999)
    # How far it lies in the dark seam along the edge toward the mantle tip, from 1 to 0. At the end of the fin the seam runs out
    # thin.
    wide = np.maximum(step((end - foot) / end, 0.02, 0.34), 0.02)
    out["fin_seam"] = blade * (1 - step(out["fin_mantle"] / wide, 0, 74))
    out["fin_out"] = fins._place(np.column_stack([x, np.abs(y)]))[0]
    body_skin = ~inside & (part == -1) & (np.abs(y) < 640)
    out["up"] = np.clip(_upward(v, (body_skin | (web & ~inside)) & (v[:, 2] > -560)), -1.1, 1.1)
    # Where the skin lies in a valley, above 0, or on a ridge, below it.
    out["hollow"] = 1.5 * np.tanh((fine / 4.0 + broad / 40.0) / 1.5)
    # How far in front of the free edge of the mantle each point lies. On the belly a slit leads in under that edge.
    out["slit"] = x - body.mantle_edge(y)

    out["funnel"], out["funnel_tip"], out["funnel_edge"], out["funnel_bore"] = _funnel(v, normal, graph)
    out["funnel"] *= body_skin
    # Where the skin is thin, light soaks through it: over the outer part of the web and the blade of the fins.
    more, reach = adult.value("glow", "web_rim")
    web_edge = web * step(aside, 0.75, 1.0) * (1 - step(out["rim"], 150 * reach, 950 * reach))
    fin_more, fin_reach = adult.value("glow", "fin_rim")
    stiff = adult.value("fin", "stiff")
    fin_edge = blade * step(out["fin_out"], stiff - 0.15, stiff + 0.25)
    fin_edge = fin_edge * (1 - 0.6 * step(out["fin_rim"], 500 * fin_reach, 5000 * fin_reach))
    # The pigment of the dark seam swallows it.
    fin_edge = fin_edge * (1 - 0.95 * step(out["fin_seam"], 0, 0.6))
    out["thin"] = np.maximum(web_edge, fin_edge)
    # The rest of the web is thin as well, but one mesh holds only one of its faces there, and light would get lost between them.
    thick = 1 - web * step(aside, 0.7, 1.0)
    out["flesh"] = adult.value("glow", "flesh")[0] * thick + np.maximum(more * web_edge, fin_more * fin_edge)
    out["lips"] = (inside & ~web) * (1 - step(np.linalg.norm(v - MOUTH, axis=1), 95, 135))
    # What changes slowly over the skin: soft clouds, a slow change of hue, and how strongly it is wrinkled and freckled.
    # On the smooth mantle a single small dark one would look like a bruise.
    small = 0.30 * (1 - 0.6 * step(x, 650, 1000)) * creases.grain(v, 240, 23)
    out["cloud"] = np.tanh(0.50 * creases.grain(v, 560, 11) + small)
    # The tip of the mantle has a color of its own.
    out["cloud"] *= 1 - 0.8 * step(x, 1450, 1850)
    out["hue"] = np.column_stack([0.8 * creases.grain(v, 430, 31), 0.5 * creases.grain(v, 540, 37)])
    out["patchy"] = np.clip(1 + 0.30 * creases.grain(v, 260, 61), 0.25, 1.8)
    out["freckled"] = np.clip(0.42 + 0.24 * creases.grain(v, 130, 47), 0.08, 0.85)
    out["open"] = shelter(v, f, normal)
    for _ in range(2):
        out["open"] = 0.4 * out["open"] + 0.6 * (graph @ out["open"])
    return out, lines


def _funnel(v, normal, graph):
    """How much each point belongs to the funnel, how close it is to the free end, how far in mm it lies behind the edge of the
    opening, and whether it lies in the bore."""
    path, wide, tall = body.funnel()
    gap, at = surface.from_segments(v, path[:-1], path[1:])
    close = gap.argmin(1)
    at = at[np.arange(len(v)), close]
    place, way = close + at, np.diff(path, axis=0)
    along = (way / np.linalg.norm(way, axis=1, keepdims=True))[close]
    side = np.cross(along, (0, 0, 1))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    off = v - path[close] - at[:, None] * way[close]
    x = (off * side).sum(1) / np.interp(place, np.arange(len(path)), wide)
    y = (off * np.cross(side, along)).sum(1) / np.interp(place, np.arange(len(path)), tall)
    room = np.hypot(x, y)
    # The head above the free end looks at the funnel and is not part of it.
    outward = (off * normal).sum(1)
    own = (1 - step(room, 1.05, 1.25)) * step(place, 1.6, 2.6) * ((outward > 0) | (room < 1)) * (v[:, 2] < -350)
    bore = ((outward < 0) & (room < 1) & (place > 3)).astype(float)
    for _ in range(2):
        own, bore = 0.5 * own + 0.5 * (graph @ own), 0.5 * bore + 0.5 * (graph @ bore)
    # No knife has cut the edge: it stands out farther on one side than on the other.
    reach, turn = ((v - path[-1]) * along[close == len(way) - 1][0]).sum(1), np.arctan2(y, x)
    near = (room < 1.3) & (np.abs(reach) < 45) & (own > 0.3)
    bins = np.linspace(-np.pi, np.pi, 37)
    edge = np.array([reach[near & (turn >= a) & (turn < b)].max(initial=-45) for a, b in zip(bins[:-1], bins[1:])])
    edge = gaussian_filter1d(edge, 1.0, mode="wrap")
    behind = np.interp(turn, 0.5 * (bins[:-1] + bins[1:]), edge, period=2 * np.pi) - reach
    return own, step(place, 3.6, 6.0), np.where(own > 0.02, np.maximum(behind, 0), 999), bore


def _borders(f, inside):
    """All corners of the triangles that lie half outside and half inside."""
    mixed = (inside[f].any(1)) & (~inside[f].all(1))
    out = np.zeros(len(inside), bool)
    out[f[mixed].ravel()] = True
    return out


def _round_mouth(p):
    """How far each point lies from the axis of the mouth, and at which angle round it."""
    y, z = p[:, 1] - MOUTH[1], p[:, 2] - MOUTH[2]
    return np.hypot(y, z), np.arctan2(z, y)


def _patch(p):
    """How strongly each point lies in a pale patch."""
    out = np.zeros(len(p), np.float32)
    for side, patches in PATCHES.items():
        for x, y, z, long, high, tilt, strength in patches:
            offset = p - np.array([x, side * y, z], np.float32)
            near = np.linalg.norm(offset, axis=1) < 1.6 * long
            if not near.any():
                continue
            along = offset[near] @ np.array([np.cos(np.deg2rad(tilt)), 0, np.sin(np.deg2rad(tilt))], np.float32)
            up = np.sqrt(np.maximum((offset[near] ** 2).sum(1) - along**2, 0))
            away = np.hypot(along / long, up / high) + 0.09 * creases.grain(p[near], 260, 301)
            out[near] = np.maximum(out[near], strength * (1 - step(away, 0.0, 1.3)))
    return out


class Painter:
    """Colors and heights for any points of the skin."""

    def __init__(self, lines):
        self.lines = lines
        self.tone = {
            name: tones.own(name) for name in adult.SPEC["colors"] if name not in ("about", "clouds", "grooves")
        }
        self.clouds, self.grooves = adult.value("colors", "clouds"), adult.value("colors", "grooves")
        self.size = {name: adult.mm("relief", name) for name in adult.SPEC["relief"] if name != "about"}

    # ---------------------------------------------------------------------------------------------------- relief
    def _add(self, out, share, height, deep, dark=1.0):
        """Add grooves that have a share of their full height, in mm. They darken the color by the same share."""
        out.relief -= share * height * deep
        out.dark += dark * np.minimum(share, 1.2) * deep

    def _run(self, out, s, share, name, seed, dark=1.0, **shape):
        """Folds along the lines of the skin, only worked out where there are any."""
        spacing, height = self.size[name]
        own = share > 0.02
        if own.any():
            part = SimpleNamespace(relief=np.zeros(own.sum(), np.float32), dark=np.zeros(own.sum(), np.float32))
            self._add(part, share[own], height, self.lines.folds(s.p[own], spacing, seed, **shape), dark)
            out.relief[own] += part.relief
            out.dark[own] += part.dark

    def folds(self, s):
        """The relief in mm, and how deep in a groove each point lies from 0 to 1."""
        out = SimpleNamespace(relief=np.zeros(len(s.p), np.float32), dark=np.zeros(len(s.p), np.float32))
        # No fold is as deep everywhere.
        patchy = s.patchy
        outer, inner = 1 - s.turned, s.turned
        front = outer * (1 - s.web) * (1 - s.fin)
        side = np.where(s.p[:, 1] > 0, 1, -1)
        x, y, z = s.p[:, 0], np.abs(s.p[:, 1]), s.p[:, 2]

        # Swimming, mantle and head are smooth, most of all toward the tip. Behind the fins and at their roots the skin gathers.
        away, fine, deep, fade = creases.rings(s.p, 71)
        gather = step(y, 250, 420) * step(x, 60, 230) * (1 - step(x, 430, 640)) * (1 - step(np.abs(z - 40), 110, 330))
        root = step(y, 430, 540) * (1 - step(y, 600, 760)) * step(x, 250, 380) * (1 - step(x, 1010, 1130))
        root = root * (1 - step(np.abs(z - 105), 90, 210))
        calm = 0.62 * (1 - 0.75 * step(x, 900, 1600)) * (1 - gather) * (1 - root)
        slack = front * patchy * (1 - 0.8 * fade) * (1 - s.funnel)
        soft = {"steps": 30, "wide": 1.35}
        # Folds lie in soft patches with smooth skin between them. Close ones that are alike everywhere look combed.
        patches = np.clip(0.45 + 0.75 * creases.grain(s.p, 260, 91), 0.08, 1.2)
        self._run(out, s, slack * calm * patches, "body", 72, dark=0.45, start=0.3, **soft)
        self._run(out, s, slack * (1.3 * gather + 1.2 * root), "body", 73, dark=0.7, start=0.25, steps=30, wide=1.5)
        ringed = front * fade * np.clip(0.75 + 0.8 * noise(s.p, 70, 1, 79), 0.2, 1.3)
        self._add(out, ringed * (1 - step(away, 45, 130)), self.size["eye_fine"][1], fine)
        self._add(out, ringed, self.size["eye_deep"][1] * 0.8, deep)

        # Over the closed web they run along the arms, deepest in the valleys, and across the arms close to the head.
        valley = step(s.aside, 0.55, 1.15)
        on_web = outer * s.web * patchy
        soft["start"] = 0.35
        # Where the web is spread, its skin is smooth.
        taut = 1 - 0.6 * step(s.back, 3100, 4300)
        patches = np.clip(0.75 + 0.6 * creases.grain(s.p, 260, 91), 0.1, 1.4)
        self._run(out, s, on_web * (0.22 + 0.50 * valley) * taut * patches, "web_outside", 83, dark=0.9, **soft)
        spacing, height = self.size["web_outside"]
        cross = outer * patchy * step(s.back, 60, 420) * (1 - 0.5 * step(s.back, 900, 1700)) * (1 - 0.75 * s.fin)
        cross = cross * (1 - 0.6 * valley) * np.clip(0.45 + 0.6 * creases.grain(s.p, 130, 90), 0, 1)
        own = cross > 0.02
        if own.any():
            q = s.p[own] + 0.35 * spacing * side[own, None] * (0, 1, 0)
            part = SimpleNamespace(relief=np.zeros(own.sum(), np.float32), dark=np.zeros(own.sum(), np.float32))
            self._add(part, 0.2 * cross[own], height, wrinkles(q, spacing, (1, 0.12, 0.1), 89, length=1.8, sharp=1.2))
            out.relief[own] += part.relief
            out.dark[own] += part.dark

        # Inside straight lines run from the mouth to the rim, and round the mouth the skin is lumpy.
        free = inner * s.web * (0.35 + 0.65 * step(s.aside, 0.45, 1.0))
        self._run(out, s, free * patches * np.clip(patchy, 0.4, 1.4), "web_inside", 97, dark=0.7, **soft)
        self._run(out, s, 0.8 * free * np.minimum(patchy, 1.2), "web_inside_coarse", 101, dark=0.5, **soft)
        spacing, height = self.size["mouth"]
        round_it = inner * (1 - step(np.linalg.norm(s.p - MOUTH, axis=1), 330, 620)) * (1 - 0.7 * s.lips)
        if (round_it > 0.02).any():
            out.relief += round_it * height * 0.9 * noise(s.p, 1.15 * spacing, 2, 103)
        # Uneven furrows run in over the lips.
        wide, turn = _round_mouth(s.p)
        furrow = 1.5 * np.sin(26 * turn + 2.5 * np.sin(3 * turn + 1) + 1.5 * np.sin(5 * turn))
        self._add(out, s.lips * step(wide, 18, 40) * (1 - step(wide, 75, 115)), 2.5, creases.groove(furrow, start=0.3))

        # Ribs over the fins.
        blade = outer * s.fin * patchy * step(s.fin_rim, 2, 30)
        few = {"dark": 0.45, "steps": 24}
        self._run(out, s, blade * (1 - step(s.fin_out, 0.12, 0.5)), "fin_root", 107, **few)
        self._run(out, s, blade * step(s.fin_out, 0.2, 0.55), "fin_rim", 109, close=creases.CLOSER, **few)
        self._run(out, s, outer * s.funnel, "funnel", 113)
        # The edge of its opening is rolled, with a shallow furrow behind it.
        lip = s.funnel * (1 - s.funnel_bore)
        out.relief += 1.5 * lip * (1 - step(s.funnel_edge, 2, 22))
        self._add(out, lip, 2.0, step(s.funnel_edge, 14, 28) * (1 - step(s.funnel_edge, 30, 62)))
        # The surface is never quite even.
        out.relief += 0.35 * noise(s.p, 55, 2, 127) * (1 - 0.5 * inner)
        out.away = away
        return out

    # ---------------------------------------------------------------------------------------------------- color
    def outer(self, s, away):
        """Mantle, head, fins, funnel and the outside of arms and web."""
        t, n = self.tone, len(s.p)
        c = tones.mix(np.broadcast_to(t["flank"], (n, 3)), t["back"], step(s.up, -0.05, 0.62))
        c = tones.mix(c, t["belly"], step(-s.up, 0.12, 0.80))
        tip = step(s.p[:, 0], 1380, 1880)
        c = tones.mix(c, t["apex"], 0.95 * tip)
        # The web is redder and darker than the head.
        strand = self.lines.smear(s.p, 46, 151, steps=16)
        broad = self.lines.smear(s.p, 120, 157, steps=16)
        web = tones.mix(
            np.broadcast_to(t["web_outside"], (n, 3)), t["belly"] - (13, 0, 0), 0.62 * step(-s.up, 0.0, 0.9)
        )
        c = tones.mix(c, web, step(s.back, 40, 1000) * (1 - s.fin))
        # The muscle of each arm shows through as a pale band, clearest behind the head. It fades by half way out.
        bands = (1 - step(s.aside, 0.35, 1.05)) * np.clip(0.75 + 0.09 * strand + 0.06 * broad, 0.25, 1.0)
        bands = bands * (1 - 0.75 * step(s.back + 90 * creases.grain(s.p, 330, 205), 1100, 3100))
        c = c + np.outer(bands * step(s.back, 230, 800) * (1 - s.fin), t["web_bands"] - t["web_outside"])
        # The fins. The color of their upper side reaches round the rim and runs out on the lower side.
        below = step(-s.n[:, 2] + 0.08 * creases.grain(s.p, 150, 179), -0.35, 0.45)
        below = below * (0.4 + 0.6 * step(s.fin_rim, 0, 90))
        fin = tones.mix(np.broadcast_to(t["fin_upper"], (n, 3)), t["fin_lower"], below)
        # The stiff core of the fin is paler.
        core = (1 - step(s.fin_out, 0.35, 0.85)) * (1 - step(np.abs(s.fin_mantle - 330), 120, 330))
        fin = fin + np.outer(core, (3.5, 1.5, 2.0))
        # From below the thin blade is lit through, and its flesh shows in faint strands.
        fin = fin + np.outer(below * (0.9 * strand + 0.7 * broad), (0.6, 0.5, 0.3))
        # One edge is dark, and toward the other one the color fades.
        fin = fin + np.outer(1 - step(s.fin_eyes, 0, 280), (5.0, -2.0, -0.5))
        seam = np.clip(s.fin_seam * (1 + 0.16 * creases.grain(s.p, 230, 163)), 0, 1)
        c = tones.mix(c, tones.mix(fin, t["fin_seam"], 0.85 * seam), s.fin_tone)
        # The funnel is redder toward its free end. This ends in a soft pale lip, and its bore gets dark behind it.
        funnel = tones.mix(np.broadcast_to(t["funnel"], (n, 3)), t["funnel_tip"], 0.6 * s.funnel_tip)
        funnel = funnel + np.outer(1 - step(s.funnel_edge, 2, 20), (10, -5, -4))
        funnel = tones.mix(funnel, t["web_inside"], 0.75 * s.funnel_bore * step(s.funnel_edge, 6, 60))
        c = tones.mix(c, funnel, 0.85 * s.funnel)
        pale = 0.5 * (t["pale_patch"] + c + np.array([24, 1, 0], np.float32))
        c = tones.mix(c, pale, _patch(s.p))
        # Toward the slit under the free edge of the mantle the head gets darker, and the thin lip above it is paler.
        ends = (1 - step(np.abs(s.p[:, 1]), 160, 215)) * step(-s.p[:, 2], 300, 340)
        lip = step(s.slit, -9, -4) * (1 - step(s.slit, 6, 26)) * step(-s.n[:, 2], 0.5, 0.9) * step(s.open, 0.2, 0.5)
        c[:, 0] += ends * (4.0 * lip - 10.0 * step(s.slit, -38, -8) * (1 - step(s.slit, -8, -4)))
        # The edge of the skin round the eye, and the faint ring beyond it.
        wavy = away + 2.5 * noise(s.p, 30, 2, 167)
        ring = step(wavy, 5, 11) * (1 - step(wavy, 15, 28)) * np.clip(0.40 + 0.75 * noise(s.p, 60, 1, 173), 0.10, 0.62)
        c = tones.mix(c, t["eye_ring"], ring)
        c = tones.mix(c, t["eye_edge"], 0.9 * (1 - step(wavy, 3, 11)))
        # Thin edges let some light in and look warmer.
        warm = (1 - s.fin) * s.web * (1 - step(s.rim, 0, 110)) + 0.5 * s.fin * (1 - step(s.fin_rim, 0, 60)) * (1 - seam)
        c = c + np.outer(warm, (3.5, 5.0, 4.0))
        # The folds of the web are a little paler on their crests, and faint streaks run along them.
        c = c + np.outer(s.web * (1 - s.fin) * np.clip(-s.hollow, -1.2, 1.2), (1.2, -0.25, -0.1))
        streak = 0.5 * strand + 0.6 * broad
        c = c + np.outer(streak * (1 - 0.6 * bands) * (1 - 0.6 * s.fin), (1, 0.10, 0.10))
        # Grooves, pigment cells and the shade in folds darken the skin by so much. It starts lighter, so that it ends up right.
        lit = np.maximum(2.2 * s.web, s.fin * (1.2 + 2.2 * below))
        c[:, 0] += 0.8 + np.maximum(lit, 1.8 * step(-s.up, 0, 0.8) * (1 - tip))
        return c

    def inner(self, s):
        """The side of arms and web that the suckers sit on, and the lips."""
        t, n = self.tone, len(s.p)
        strand = self.lines.smear(s.p, 60, 181, steps=16)
        # Beyond suckers 16 to 18 it gets a little paler, and once more in the last meter before the rim.
        pale = 0.5 * step(s.back, 1500, 2600) + 0.5 * step(s.back, 3900, 4900)
        pale = pale * (0.55 + 0.45 * step(s.aside, 0.8, 1.3))
        c = tones.mix(np.broadcast_to(t["web_inside"], (n, 3)), t["web_inside_rim"], pale)
        # A strip on both sides of the suckers. Its edge is ragged and runs out into the cirri.
        edge = s.strip / s.half + 0.16 * strand + 0.18 * noise(s.p, 70, 2, 191)
        strip = (1 - step(edge, 0.34, 0.95)) * step(s.back, 260, 700)
        c = tones.mix(c, t["beside_suckers"], 0.80 * strip)
        c = tones.mix(c, t["lips"], 0.9 * s.lips)
        # Lighter and redder strands beside darker ones make this skin look alive. It starts lighter as well, see outer().
        c = c + np.outer(strand, (1, 0.6, 0.3)) + np.outer(1 - step(s.rim, 0, 90), (2.0, 4.0, 2.0))
        c[:, 0] += 3.2
        # The hole between the lips is a dark pit.
        pit = step(s.p[:, 0] - MOUTH[0], 6, 38) * (1 - step(_round_mouth(s.p)[0], 40, 72))
        return c * (1 - np.outer(pit, (0.74, 0.30, 0.30)))

    def __call__(self, s):
        r = self.folds(s)
        out, inside = s.turned < 0.999, s.turned > 0.001
        c = np.zeros((len(s.p), 3), np.float32)
        pick = lambda own: SimpleNamespace(**{k: a[own] for k, a in vars(s).items()})  # noqa: E731
        if out.any():
            c[out] += (1 - s.turned[out])[:, None] * self.outer(pick(out), r.away[out])
        if inside.any():
            c[inside] += s.turned[inside][:, None] * self.inner(pick(inside))
        c += np.outer(self.clouds * s.cloud * (1 - 0.35 * s.turned), (1, 0.10, 0.04))
        loose = s.web * step(s.aside, 0.8, 1.2) * step(s.back, 600, 1200)
        # Inside, less red would look olive in blue water.
        c[:, 1] += s.hue[:, 0] * (1 - 0.75 * s.turned)
        c[:, 2] += s.hue[:, 1]
        # The fine grain of pigment cells. No video shows a finned octopus changing color, and the sources disagree whether
        # they can. When the web opens, the skin between the arms is stretched, and the grain with it. So it is fainter there.
        c += np.outer(1.2 * (1 - 0.45 * loose) * creases.grain(s.p, 9, 41), (1, 0.1, 0.1))
        # Freckles are chosen. A fresh Grimpoteuthis imperator had red spots on its mantle and funnel.
        freckles = creases.dots(s.p, 5.5, s.freckled, 43)
        c += np.outer(freckles * (1 - 0.6 * s.turned), (-3.2, 1.8, 1.0))
        # Pigment gathers in the grooves, and less light gets there.
        dark = 1.9 * self.grooves * np.tanh(1.8 * r.dark) * (1 - 0.35 * loose) + 2.6 * np.maximum(s.hollow, 0)
        c += np.outer(-dark, (1, -0.15, -0.05))
        # The inside of the web has to be readable, so less of it is left dark.
        c[:, 0] *= 1 - (0.34 - 0.18 * s.turned) * np.clip(1 - s.open, 0, 1) ** 1.2
        return {"color": tones.srgb(c), "relief": r.relief}


def paint(form, out, share=1.0, only=None, say=print):
    """Lay the skin out flat, paint every image into OUT/textures, and return what stage.animal() needs. form holds the arrays of
    form.npz. share makes the large images smaller, and only names the ones to paint, both to try things out."""
    folder, made = Path(out) / "textures", {}
    folder.mkdir(parents=True, exist_ok=True)
    hide = {name: form[f"hide_{name}"] for name in ("v", "f", "part", "far", "inside", "across")}
    carry, lines = prepare(hide)
    normal, painter = carry.pop("normal"), Painter(lines)
    made |= {"normal": normal, "flesh": carry.pop("flesh"), "thin": carry.pop("thin")}
    say("measured the skin")
    for name, (f, piece, dense) in charts.cut(hide).items():
        if only and name not in only:
            continue
        uv, piece = charts.flat(hide["v"], f, piece, dense)
        if name == "outside":
            uv = charts.side_by_side(uv, piece)
        size = int(SIZES[name] * share)
        images = atlas.bake(hide["v"], f, uv, size, painter, normal, carry, depth=None, chunk=1_500_000)
        few = min(size, RELIEF)
        relief = images["relief"].reshape(few, size // few, few, size // few).mean((1, 3))
        depth = atlas.save_images(folder, name, {"color": images["color"], "relief": relief})
        made |= {f"{name}_f": f, f"{name}_uv": uv, f"{name}_depth": depth}
        fine = np.median(atlas.pixels(hide["v"], f, uv, size)[dense == 1])
        say(f"{name}: {len(f)} triangles, {atlas.covered(uv):.0%} of the image used, {fine:.2f} mm to a pixel")
    places, images = details.paint(form)
    for name, image in images.items():
        Image.fromarray(atlas.as_bytes(image)).save(folder / f"{name}.png")
    return made | {f"{name}_uv": uv for name, uv in places.items()}
