"""How the skin goes with the bones, how heavy the bones are, and which joints move together.

All weights follow from the place on the body alone, never from the mesh, so they also fit another mesh of the same
animal. Places are in meters.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator

import mouth
from adult import SPEC, head_frame
from sculptkit import joints, masses
from sculptkit.joints import unit
from sculptkit.parts import rigid_weights
from sculptkit.surface import step

#: The pieces of the backbone.
TAIL = tuple(f"tail_{i}" for i in range(1, 12))
BACK = tuple(f"back_{i}" for i in range(1, 4))
NECK = tuple(f"neck_{i}" for i in range(1, 6))
#: The bones of a leg and of an arm from the top down, without toes and fingers.
LEG, ARM = ("thigh", "shin", "foot"), ("upper_arm", "forearm", "hand")
SIDED = ("left", "right")
#: The bones of each toe and finger, with the name that adult.json gives it.
TOES = {digit: (f"toe_{i}", f"tip_{i}") for i, digit in ((2, "II"), (3, "III"), (4, "IV"))}
FINGERS = {
    "I": ("finger_1", "claw_1"),
    "II": ("finger_2", "middle_2", "claw_2"),
    "III": ("finger_3", "middle_3", "claw_3"),
}

#: How far the skin of the body goes with a limb, seen from the side. A limb that swings carries the skin on circles round
#: its upper joint, so the skin gives way there like a fan, by the angle: that folds it least.
#: up: the middle of the fan lies so far above the joint. along: the fan is measured from this direction, in degrees from
#: straight down, ahead positive. The thigh points that way when the animal stands. ahead, behind: up to the first angle all
#: of the skin goes with the limb, and from the second on none. away: between these two distances from the joint the edge of
#: the fan gets steeper, else a thigh would lift the whole flank. above: the share fades out between these two heights over
#: the joint. ends: the fan ends between these two distances.
#: own: whatever lies so close to the limb's own line goes with it alone, first between its second and third joint, then
#: farther down, and over how much the share fades around it. This keeps one leg from pulling at the other. below: the
#: same for the bones below the second joint. Skin of the flank that lies farther from them goes with the upper one alone.
#: middle: rows of a height and the distances from the midline from which on the skin goes not at all and all with the
#: limb. Below 0 both limbs pull at the skin between them.
ROOTS = {
    "leg": {
        "up": 0.05,
        "along": 25,
        "ahead": (-18, 105),
        "behind": (15, 117),
        "away": (0.40, 0.82),
        "above": (0.23, 0.42),
        "ends": (0.67, 1.20),
        "own": (0.14, 0.30, 0.135),
        "below": (0.20, 0.30, 0.20),
        "middle": (
            (0.88, 0, 0.03),
            (0.98, 0.02, 0.11),
            (1.06, 0, 0.17),
            (1.20, 0, 0.27),
            (1.40, 0, 0.32),
            (1.70, 0, 0.32),
        ),
    },
    "arm": {
        "up": 0.30,
        "along": -60,
        "ahead": (21, 52),
        "behind": (43, 122),
        "away": (0.39, 0.48),
        "above": (-0.22, 0.31),
        "ends": (0.18, 0.72),
        "own": (0.07, 0.18, 0.10),
        "below": (0.07, 0.18, 0.10),
        "middle": (
            (1.10, -0.01, 0.03),
            (1.15, -0.17, 0.26),
            (1.22, -0.07, 0.33),
            (1.32, 0.10, 0.36),
            (1.45, 0.17, 0.29),
        ),
    },
}
#: Where the skin gives way along the limbs: over how many meters before and after the joint, how much more for each meter
#: toward the inside of the bend and toward its outside, up to how far out, and on which side the inside is (1 is ahead).
BENDS = {
    "knee": (0.15, 0.7, 0.9, 0.11, -1),
    "ankle": (0.075, 0.3, 0.6, 0.16, 1),
    "elbow": (0.06, 0.9, 0.35, 0.10, 1),
    "wrist": (0.04, 0.4, 0.7, 0.04, -1),
}
#: Where the skin of the trunk, the neck and the head gives way: how far behind the joint, by how many degrees the border
#: leans ahead of upright at its top, over how many meters to each side of the border, and how much more for each meter
#: below and above the joint. The lower the neck goes, the more the throat is squeezed, so the skin gives way there over a
#: long stretch. Along the tail each border lies at its joint, across the line of the bones.
BORDERS = {
    "back_1": (0, -8, 0.20, 0.0, 0.0),
    "back_2": (0, -5, 0.20, 0.0, 0.0),
    "back_3": (0, 5, 0.16, 0.1, 0.0),
    "neck_1": (0, 20, 0.09, 0.35, 0.0),
    "neck_2": (0, 26, 0.10, 0.45, 0.0),
    "neck_3": (0, 33, 0.12, 0.35, 0.2),
    "neck_4": (0, 30, 0.11, 0.2, 0.3),
    "neck_5": (0.05, 20, 0.08, 0.1, 0.2),
    "skull": (0.085, 8, 0.075, 0.0, 0.1),
}
#: No place hangs on more bones than the first number, because the .glb for the website holds no more. The others are the
#: weights of joints.few() for a bone of a limb and for a whole limb.
MOST, LIMB, WHOLE = 4, 8, 10
#: The order in which the model shows what its joints can do, by the first word of their names.
ORDER = (
    "jaw",
    "skull",
    "neck",
    "back",
    "tail",
    "upper",
    "forearm",
    "hand",
    "finger",
    "thigh",
    "shin",
    "foot",
    "toe",
    "tip",
)
#: What moves besides, in degrees. knee: how far the knee bends while the thigh goes ahead, and how far it opens while the thigh
#: goes back. lift: how far thigh and knee bend before a foot moves. behind: so far back a leg goes inward. room: so far outward
#: both legs go before something in them turns. inward: a thigh turns no farther inward. tail: how much of its limits the tail
#: shows when all of it bends at once.
TOUR = {
    "knee": (60, 10),
    "lift": (-12, 50),
    "behind": 30,
    "room": 10,
    "inward": 15,
    "tail": {"yaw": 0.5, "pitch": 0.25},
}


def _ramp(t, soft):
    """From 0 to 1 with round ends and a straight middle: skin that gives way like this is squeezed least."""
    t = np.clip(t, 0, 1)
    low, high = t < soft, 1 - t < soft
    even = (t - soft / 2) / (1 - soft)
    round_low = t**2 / (2 * soft * (1 - soft))
    round_high = 1 - (1 - t) ** 2 / (2 * soft * (1 - soft))
    return np.where(low, round_low, np.where(high, round_high, even))


def _along(rows, at):
    rows = np.array(sorted(rows), float)
    return PchipInterpolator(rows[:, 0], rows[:, 1:])(np.clip(at, *rows[[0, -1], 0]))


def _fan(ahead, up, c):
    """How much the skin at these places from the upper joint of a limb goes with it, seen from the side."""
    angle, away = np.degrees(np.arctan2(ahead, c["up"] - up)) - c["along"], np.hypot(ahead, up)
    angle = (angle + 180) % 360 - 180
    (low, high), (near, far) = c["above"], c["away"]
    out = _ramp((high - up) / (high - low), 0.15) * (1 - step(away, *c["ends"]))
    away = _ramp((away - near) / (far - near), 0.15)
    for turn, (whole, none) in ((angle, c["ahead"]), (-angle, c["behind"])):
        out = out * _ramp((none - turn) / (none - whole), 0.12) * (1 - away * step(turn, whole, none))
    return out


def _close(p, line, zone):
    """1 close to a limb of the left side from its second joint on, and 0 farther off. line holds its joints from the top
    down, and zone is own or below in ROOTS."""
    *radii, soft = zone
    return 1 - step(joints.outside(p, line[1:], radii), 0, soft)


def _root(p, kind, line):
    """How much the skin goes with the left and with the right limb of a pair. line holds the joints on the left from the
    top down."""
    c, (x, y, z) = ROOTS[kind], p.T
    none, whole = _along(c["middle"], z).T
    fan, out = _fan(x - line[0][0], z - line[0][2], c), []
    for way in (1, -1):
        own = _close(p * (1, way, 1), line, c["own"])
        out.append((1 - (1 - fan) * (1 - own)) * _ramp((way * y - none) / (whole - none), 0.3))
    return out


def _past(p, a, b, c, bend):
    """0 before the joint b of a limb and 1 after it. a and c are the joints above and below it. The rest is in BENDS."""
    half, inside, outside, most, way = bend
    down = unit(unit(b - a) + unit(c - b))
    into = way * ((p - b) @ unit(np.array((-down[2], 0, down[0]))))
    half = half + inside * np.clip(into, 0, most) + outside * np.clip(-into, 0, most)
    return _ramp((p - b) @ down / (2 * half) + 0.5, 0.2)


class Backbone:
    """The pieces of the body from the tip of the tail to the head, and where the skin gives way between them."""

    def __init__(self, bones):
        self.names = [*TAIL[::-1], "trunk", *BACK, *NECK, "skull"]
        self.joints = [*TAIL[::-1], *BACK, *NECK, "skull"]
        at = np.array([bones[name].at for name in self.joints], float)
        gaps = np.linalg.norm(np.diff(at, axis=0), axis=1)
        self.half = np.column_stack([0.7 * (np.r_[gaps[0], gaps] + np.r_[gaps, gaps[-1]]) / 2, np.zeros((len(at), 2))])
        self.ways = np.zeros((len(at), 3))
        self.line = at.copy()
        for i, name in enumerate(self.joints):
            if name in BORDERS:
                back, lean, *self.half[i] = BORDERS[name]
                self.ways[i] = np.cos(np.deg2rad(lean)), 0, np.sin(np.deg2rad(lean))
                at[i] -= back * self.ways[i]
            else:
                self.ways[i] = unit(at[min(i + 1, len(TAIL) - 1)] - at[max(i - 1, 0)])
        self.at = at

    def flank(self, p):
        """How much the skin goes with each piece, a column each."""
        beyond = []
        for at, way, (half, below, above) in zip(self.at, self.ways, self.half):
            high = (p - at) @ np.array((-way[2], 0, way[0]))
            beyond.append(
                _ramp(
                    (p - at) @ way / (2 * (half + below * np.maximum(-high, 0) + above * np.maximum(high, 0))) + 0.5,
                    0.3,
                )
            )
        beyond = np.minimum.accumulate(np.column_stack([np.ones(len(p)), *beyond]), 1)
        return -np.diff(np.column_stack([beyond, np.zeros(len(p))]), axis=1)


def _digit(part, digit):
    """The places of a toe or finger of the left side, the tip of the claw last."""
    return np.array(SPEC[part][digit]["joints"], float) / 1000


def _ways(line, places):
    """The direction in which a line goes on at each of these places, halfway between before and behind."""
    steps = [unit(b - a) for a, b in zip(line[:-1], line[1:])]
    at = [np.linalg.norm(line - place, axis=1).argmin() for place in places]
    return [unit(steps[i - 1] + steps[i]) for i in at]


def _polar(p, at):
    """Seen from the side: the direction from a joint to each place in degrees from straight down, positive ahead."""
    return np.degrees(np.arctan2(p[:, 0] - at[0], at[2] - p[:, 2]))


def _toes(p, at):
    """How much each place of a left foot goes with the foot itself and with the pieces of its toes."""
    lines = [_digit("toes", digit) for digit in (*TOES, "I")]
    near = joints.among(p, [(line, (0.045, *[0.034] * (len(line) - 2))) for line in lines], 0.008)
    out = {"foot": near[-1].copy()}
    for names, line, mine in zip(TOES.values(), lines, near):
        a, b = (at[f"left_{name}"] for name in names)
        angle = _polar(p, a)
        on = _ramp((175 - angle) / 85, 0.25) * _ramp((angle + 125) / 145, 0.3)
        beyond = _ramp((p - b) @ _ways(line, [b])[0] / 0.08 + 0.5, 0.3)
        out["foot"] = out["foot"] + mine * (1 - on)
        out[names[0]], out[names[1]] = mine * on * (1 - beyond), mine * on * beyond
    return out


def _leg(p, at, close):
    """How much each place of a left leg goes with its bones. close tells how much those below the knee count at all."""
    hip, knee, ankle, toe = (at[f"left_{name}"] for name in (*LEG, "toe_3"))
    first, second = close * _past(p, hip, knee, ankle, BENDS["knee"]), _past(p, knee, ankle, toe, BENDS["ankle"])
    out = {"thigh": 1 - first, "shin": first * (1 - second)}
    return out | _beyond(_toes, p, at, first * second)


def _beyond(part, p, at, share):
    """What lies beyond a joint, shared out by part(). Only the places that go with it at all take the trouble."""
    here, out = np.flatnonzero(share > 0), {}
    for name, x in part(p[here], at).items():
        out[name] = np.zeros(len(p))
        out[name][here] = share[here] * x
    return out


def _fingers(p, at):
    """How much each place of a left hand goes with the hand itself and with the pieces of its fingers."""
    lines, wrist, out = [_digit("fingers", digit) for digit in FINGERS], at["left_hand"], {"hand": 0}
    for names, line, mine in zip(FINGERS.values(), lines, joints.among(p, [(line, 0.02) for line in lines], 0.006)):
        places = [at[f"left_{name}"] for name in names]
        ways = _ways(np.vstack([wrist, line]), places)
        rest, *own = joints.chain(p, places, ways, [0.024, *[0.016] * (len(names) - 1)]).T
        out["hand"] = out["hand"] + mine * rest
        out |= {name: mine * share for name, share in zip(names, own)}
    return out


def _arm(p, at, close):
    """How much each place of a left arm goes with its bones. close tells how much those below the elbow count at all."""
    shoulder, elbow, wrist = (at[f"left_{name}"] for name in ARM)
    hand = wrist + unit(wrist - elbow)
    first, second = (
        close * _past(p, shoulder, elbow, wrist, BENDS["elbow"]),
        _past(p, elbow, wrist, hand, BENDS["wrist"]),
    )
    out = {"upper_arm": 1 - first, "forearm": first * (1 - second)}
    return out | _beyond(_fingers, p, at, first * second)


def hide(p, jaw, bones):
    """One row for each place on the skin and one column for each bone. jaw tells how much of it goes with the jaw."""
    column = {name: i for i, name in enumerate(bones)}
    at = {name: np.asarray(bone.at, float) for name, bone in bones.items()}
    out, left = np.zeros((len(p), len(bones))), joints.left(p)
    lines = {"leg": ("thigh", "shin", "foot", "tip_3"), "arm": ("upper_arm", "forearm", "hand", "middle_2")}
    lines = {kind: [at[f"left_{name}"] for name in names] for kind, names in lines.items()}
    limbs = {kind: _root(p, kind, line) for kind, line in lines.items()}
    total = np.sum([share for pair in limbs.values() for share in pair], 0)
    for kind, shares in (("leg", _leg), ("arm", _arm)):
        here = np.flatnonzero(np.maximum(*limbs[kind]) > 0)
        close = _close(left[here], lines[kind], ROOTS[kind]["below"])
        for name, share in shares(left[here], at, close).items():
            for side, whole in zip(SIDED, limbs[kind]):
                out[here, column[f"{side}_{name}"]] = whole[here] * share / np.maximum(total[here], 1)
    spine = Backbone(bones)
    out[:, [column[name] for name in spine.names]] = spine.flank(p) * np.clip(1 - total, 0, 1)[:, None]
    out *= 1 - jaw[:, None]
    out[:, column["jaw"]] += jaw
    families = [limb for pair in _limbs() for limb in pair] + [["jaw"]]
    return joints.few(out, bones, families, MOST, LIMB, WHOLE, least=2e-3)


def _limbs():
    """The bones of both legs and those of both arms."""
    out = []
    for main, ends in ((LEG, TOES), (ARM, FINGERS)):
        names = (*main, *(name for digit in ends.values() for name in digit))
        out.append([[f"{side}_{name}" for name in names] for side in SIDED])
    return out


def weights(made, shares, bones):
    """{mesh: one row per vertex, one column per bone}. made holds the meshes in meters, and shares how much of them goes
    with the jaw, as animal.py saves them."""
    column, one = {name: i for i, name in enumerate(bones)}, np.eye(len(bones))
    out = {name: hide(made[name][0], np.asarray(shares[name], float), bones) for name in ("hide", "mouth")}
    out["claws"] = rigid_weights(*made["claws"], made["hide"][0], out["hide"])
    for name in ("teeth", "crests", "eyes"):
        jaw = np.asarray(shares.get(name, np.zeros(len(made[name][0]))), float)
        out[name] = np.outer(1 - jaw, one[column["skull"]]) + np.outer(jaw, one[column["jaw"]])
    return out


def tour(bones):
    """The joints that move at the same time when the model shows what it can do, {label: joints}. Neck, back and tail move
    as a whole, and so do all fingers and all toes. Both sides are mirror images, but the thighs swing against each other as
    in a step, and go sideways one after the other."""
    out = {}
    for name in (name for bone in bones.values() for name, *_ in bone.joints):
        side, _, rest = name.partition("_")
        rest = rest if side in SIDED else name
        part, kind = rest.split("_")[0], rest.rpartition("_")[2]
        part = {"claw": "finger", "middle": "finger"}.get(part, part)
        label = f"{part}_{kind}" if part in ("neck", "back", "tail", "finger", "toe", "tip") else rest
        alone = rest == "thigh_spread"
        other = side == "right" and (kind in ("spread", "turn", "tilt") or rest == "thigh_swing") and not alone
        if rest == "toe_4_turn":  # The outer toes turn toward the middle one.
            other = not other
        out.setdefault(name if alone else label, []).append(f"-{name}" if other else name)
    return dict(sorted(out.items(), key=lambda row: ORDER.index(_part(row[0]))))


def _part(label):
    """The first word of a joint without its side."""
    words = label.split("_")
    return words[words[0] in SIDED]


def beside(bones):
    """What moves with a group of the tour: a function of its label and of how far it has gone, from -1 to 1.

    A thigh that goes far ahead bends its knee, and one that goes back opens it a little. A leg goes inward only behind the
    other one: ahead of it the lower end of the pubis is in the way. Feet and toes move in the air. The whole tail at its
    limits would curl round to the hips or go into the ground, so it shows only a part of them.
    """
    limits, c = {name: (low, high) for bone in bones.values() for name, _, low, high in bone.joints}, TOUR

    def turns(label, amount):
        part, kind, far, out = _part(label), label.rpartition("_")[2], abs(amount), {}
        for side, way in zip(SIDED, (1, -1)):
            if label == "thigh_swing":
                out[f"{side}_shin_knee"] = np.interp(way * amount, (-1, 0, 1), (c["knee"][0], 0, -c["knee"][1]))
            if label == f"{side}_thigh_spread":
                out[f"{side}_thigh_swing"] = max(-way * amount, 0) * c["behind"]
            if part in ("foot", "toe", "tip"):
                out |= {f"{side}_{joint}": far * x for joint, x in zip(("thigh_swing", "shin_knee"), c["lift"])}
            if kind in ("turn", "tilt"):
                out[f"{side}_thigh_spread"] = way * far * c["room"]
            if label == "thigh_turn":
                # The joint itself goes to its limit, so this takes back what is too much.
                out[f"{side}_{label}"] = way * max(-amount, 0) * (-c["inward"] - limits[f"left_{label}"][0])
        if part == "tail":
            for name in (name for name in limits if name.startswith(part) and name.endswith(kind)):
                out[name] = (c["tail"][kind] - 1) * amount * limits[name][1]
        return {name: np.deg2rad(angle) for name, angle in out.items()}

    return turns


#: The flesh is weighed in cubes of so many mm.
CELL = 12.0
#: Flesh of the body belongs to a limb where more than this share of it goes along. So the limbs weigh about what they do in the
#: evidence.
FLESH = {"leg": 0.34, "arm": 0.48}


def loaded(made, bones):
    """The same bones with the weight of the flesh round them, measured in the finished animal. made is in meters."""
    v, f = (np.concatenate(rows) for rows in zip(*((1000 * v, f + k) for (v, f), k in _welded(made))))
    p = masses.fill([(v, f)], CELL) / 1000
    jaw = np.zeros(len(p))
    head = head_frame().back(1000 * p)
    near = (head[:, 0] > -140) & (p[:, 2] > 1.5)
    jaw[near] = mouth.mouth().share(head[near])
    names, c = np.array(list(bones)), SPEC["movement"]["masses"]
    owner = np.zeros(len(p), int)
    for some in np.array_split(np.arange(len(p)), len(p) // 100_000 + 1):  # All of them at once fill the memory.
        w = hide(p[some], jaw[some], bones)
        for kind, pair in zip(("leg", "arm"), _limbs()):
            w[:, np.isin(names, pair)] *= (1 - FLESH[kind]) / FLESH[kind]
        owner[some] = w.argmax(1)
    part = names[owner]
    dense = np.full(len(p), float(c["rest"]))
    dense[np.isin(part, ("trunk", *BACK)) & (1000 * p[:, 0] > c["chest_from"])] = c["chest"]
    dense[np.isin(part, NECK)], dense[np.isin(part, ("skull", "jaw"))] = c["neck"], c["head"]
    return masses.loaded(bones, owner, p, dense * (CELL / 1000) ** 3)


def _welded(made):
    """Hide and the lining of the mouth together are one closed skin. With each comes the number of its first vertex."""
    return (made["hide"], 0), (made["mouth"], len(made["hide"][0]))
