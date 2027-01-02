"""The scales that stand in rows: on the lips, on the rough rims of the nose, over the eye, under neck and tail, and on
feet and fingers. And the course of the layout of all scales."""

import numpy as np

import arms
import face
import feet
import mouth
import regions
from adult import SIDES, SPEC, head_frame, joint
from sculptkit import layout, scales
from sculptkit.patches import window
from sculptkit.surface import step
from ways import units

#: Kinds of scales beside the ordinary and the large ones of layout.py in the kit.
LIP, RIM, BROW, BAND, TAIL, TOE, SHIELD, FINGER = range(2, 10)
#: Which row of adult.json gives the height and the groove of each kind. SHIELD are the plates of the middle foot.
KINDS = {
    LIP: "upper_lip", RIM: "nasal_rim", BROW: "brow", BAND: "neck", TAIL: "tail", TOE: "toes", SHIELD: "foot_front",
    FINGER: "fingers",
}  # fmt: skip
#: How wide a large scale is that lies among the ordinary ones, in mm.
BROAD = 5.0
SEED = 60
#: So far round a row the scales lie along it, and none of the large ones lie at random, in mm.
BESIDE = 14.0
#: A scale of a row lies no farther from its place on the line than the first number, and no farther from the next vertex
#: of the skin than the second, in mm. Else it belongs to the other foot or to the other image.
UNDER = 45.0, 15.0


def _size(c, name, share):
    """A size of the plates of a row, where it may change along its line: then adult.json lists shares of it with mm."""
    return (
        np.interp(share, *np.array(c[name], float).T) if np.ndim(c[name]) else np.full(np.shape(share), float(c[name]))
    )


def _on(ground, at, ahead, kind, width, longer, rng):
    """Scales of one kind on the skin under these places, and which way they point. Those that lie elsewhere are left
    out."""
    place, normal, high, near = ground.foot(at)
    here = (np.abs(high) < UNDER[0]) & (np.linalg.norm(place - ground.v[near], axis=1) < UNDER[1])
    chance = rng.random((len(at), scales.CHANCES))
    made = layout.Placed(place, normal, near, width, np.full(len(at), kind), chance, longer)
    return layout.Placed(*(values[here] for values in made)), units(ahead[here])


def _row(ground, line, c, rng, kind):
    """Plates one behind the other on the skin beside a line."""
    way, at, share = np.linalg.norm(np.diff(line, axis=0), axis=1).sum(), 0.0, []
    while at < way:
        share.append(at / way)
        at += float(_size(c, "long", share[-1])) + c["gap"]
    share, count = np.array(share), len(share)
    along, across = (
        _size(c, name, share) * (1 + c["uneven"] * rng.uniform(-1, 1, count) * part)
        for name, part in (("long", 1), ("wide", 0.5))
    )
    at = layout.in_row(line, along, np.full(count - 1, c["gap"]))
    return _on(ground, at, np.gradient(at, axis=0), kind, np.sqrt(along * across / scales.ROUND), along / across, rng)


def _head_rows(ground, moved):
    """Lips, rims of the nose and brows of both sides."""
    c, frame, line = SPEC["skin"]["rows"], head_frame(), mouth.lip()
    rims = np.array(SPEC["nose_rims"]["line"], float)
    made = []
    for side, name in SIDES:
        rng, flip = np.random.default_rng(SEED + 5 + side), (1, side, 1)
        for lip, up in (("upper_lip", 1), ("lower_lip", -1)):
            own = c[lip]
            made.append(_row(ground, moved(frame((line + (0, 0, up * own["off"])) * flip)), own, rng, LIP))
        for off in c["nasal_rim"]["off"]:
            # The upper row lies on the edge of the roof, the lower one on its outer side.
            rim = rims[:, :3] + np.column_stack([0 * rims[:, 3], rims[:, 3] + 0.35 * off, 0.55 * rims[:, 3] - off])
            made.append(_row(ground, frame(rim * flip), c["nasal_rim"], rng, RIM))
        for place, (long, broad, _), _, _ in face.brow_scales(name):
            at, ahead = frame(np.array([place]) * flip), frame.turn(np.array([(1.0, 0, 0)]))
            size = np.array([2 * c["brow"]["covers"] * np.sqrt(long * broad)])
            made.append(_on(ground, at, ahead, BROW, size, np.array([long / broad]), rng))
    return made


def _bands(ground):
    """Broad smooth bands across the under side of the neck."""
    c = SPEC["skin"]["rows"]["neck"]
    x, low, _ = regions.stations()
    skull = joint("skull")[0]
    at = np.linspace(*(skull - np.array(c["where"]) * (skull - regions.FIRST_BACK)), 60)
    line = np.column_stack([at, 0 * at, np.interp(at, x, low)])
    return [_row(ground, line, c, np.random.default_rng(SEED), BAND)]


def _under_the_tail(ground):
    """Broad plates across the under side of the tail. A row of smaller ones along either end keeps them blunt."""
    c, rng = SPEC["skin"]["rows"]["tail"], np.random.default_rng(SEED + 1)
    x, low, _ = regions.stations()
    share, made = np.linspace(0, 1, 200), []
    at = np.interp(share, (0, 1), c["where"]) * x[0]
    for side, own in ((0, c), (1, c["beside"]), (-1, c["beside"])):
        out = side * (0.88 * _size(c, "wide", share) + _size(own, "wide", share)) / 2
        made.append(_row(ground, np.column_stack([at, out, np.interp(at, x, low)]), own, rng, TAIL))
    return made


def _limb_rows(ground):
    """Plates on toes, middle foot and fingers of both sides."""
    c, made = SPEC["skin"]["rows"], []
    ankle, foot = joint("ankle"), joint("toes")
    for side, _ in SIDES:
        rng, flip = np.random.default_rng(SEED + 20 + side), (1, side, 1)
        lines = []
        for name, (places, _, above) in feet.toes().items():
            top = places[:-1] + above[:-1, None] * feet.frames(places)[2]
            lines.append((c["toes"] | {"wide": c["toes"]["wide"][name]}, TOE, top))
        for places, _, high in arms.fingers().values():
            lines.append((c["fingers"], FINGER, places[:-1] + high[:-1, None] * arms.frames(places)[2]))
        for name in ("foot_front", "foot_rear"):
            own = c[name]
            out = np.array(own["faces"], float) / np.linalg.norm(own["faces"])
            beside = np.cross(out, foot - ankle) / np.linalg.norm(foot - ankle)
            for off, long, wide in own["rows"]:
                at = ankle + np.linspace(*own["where"], 20)[:, None] * (foot - ankle)
                lines.append((own | {"long": long, "wide": wide}, SHIELD, at + own["over"] * out + off * beside))
        made += [_row(ground, line * flip, own, rng, kind) for own, kind, line in lines]
    return made


def _round_lids(rows, q, skin):
    """Beads in curved rows round the eye and the ear."""
    eye = regions.eye()
    frame, away = head_frame(), q.head - eye.center
    half = np.array(eye.opening) / 2
    a, b = away @ eye.ahead / half[0] ** 2, away @ eye.up / half[1] ** 2
    out = frame.turn(a[:, None] * eye.ahead + b[:, None] * eye.up) * np.column_stack([1 + 0 * a, q.side, 1 + 0 * a])
    strict = 0.85 * (1 - step(q.lid, 8, 13)) * (q.lid < regions.FAR)
    rows.add(strict, out, 1.08 * skin.size, q.lid / (1.08 * skin.size) - 0.5)


def lay(ground, skin, q, lines, moved, say=print):
    """The layout of all scales of the hide that lies on this ground. lines are the folds. moved brings places of the
    animal at rest to where they lie on the ground, whose mouth is open."""
    rng, c = np.random.default_rng(SEED), SPEC["skin"]["rows"]["above_the_lips"]
    wider = window(q.lip, c["from"] - 3, c["from"], c["to"], c["to"] + 7) * step(q.head[:, 0], 262, 300)
    grown = np.maximum(c["size"] / skin.size, 1) ** wider
    skin.size = skin.size * grown
    for name in ("plate", "dome", "groove"):
        setattr(skin, name, getattr(skin, name) * grown**0.8)
    made = _head_rows(ground, moved) + _bands(ground) + _under_the_tail(ground) + _limb_rows(ground)
    for placed, ahead in made:
        for near, way in zip(ground.tree.query_ball_point(placed.place, BESIDE), ahead):
            skin.way[near], skin.dense[near] = way, 0.0
    skin.rows = layout.Rows(ground.n)
    _round_lids(skin.rows, q, skin)
    chosen = layout.Placed(*(np.concatenate(some) for some in zip(*(placed for placed, _ in made))))
    return layout.lay(ground, skin, lines, chosen, BROAD, rng, SEED, say=say)


def relief(mosaic, skin):
    """The form of every scale: that of the kit, with the numbers of adult.json for those in rows."""
    form, chance = scales.Relief(mosaic, skin), mosaic.chance
    for kind, name in KINDS.items():
        own, c = mosaic.kind == kind, SPEC["skin"]["rows"][name]
        form.high[own] = c["high"] * np.interp(chance[own, 2], (0, 1), (0.75, 1.25))
        form.groove[own], form.flat[own] = 0.42 * c["groove"], np.interp(chance[own, 1], (0, 1), (0.45, 0.85))
    return form
