"""Skin weights: which bones every place on the animal follows.

Everything here is a smooth function of where a point lies, never of its number, so the meshes may change. A flight
feather, a claw, a nail fold and an eye are stiff: all their points take the weights of one place. The small feathers of
the coat bend a little with the skin.
"""

from dataclasses import replace

import numpy as np
from scipy.spatial import cKDTree

import legs
from adult import FINGERS, FOOT, FOREARM, HAND, JOINTS, SHANK, THIGH, TOES, UPPER_ARM, along, number
from sculptkit import surface
from sculptkit.field import Field
from sculptkit.surface import from_segments, step
from skeleton import TOE_BONES

#: Where the bones along the spine hand over to the next one, from the tail to the head: which way the border faces
#: above the spine and below it, in degrees from straight ahead, and how many mm to either side of it the skin bends.
#: The hips reach far back below the root of the tail, so the borders there run down and back.
SPINE_BORDERS = (
    ("tail_5", 0, 0, 80), ("tail_4", 0, 0, 85), ("tail_3", 0, -6, 60), ("tail_2", 0, -27, 42), ("tail_1", 0, -50, 38),
    ("chest", 0, 0, 70), ("neck", 15, 55, 42), ("neck_2", 40, 62, 36), ("neck_3", 45, 55, 40), ("skull", 8, -4, 26),
)  # fmt: skip

CUBE = 6.0  # The flesh is weighed in cubes of this many mm.
#: The two bodies that spread the flight feathers of the forearm have no flesh, but a body that turns needs a mass. Each
#: takes this many kg off the forearm.
FEATHERS = {"quills": 0.004, "quills_2": 0.004}


def _ahead(p, at, above, below, half):
    """From 0 behind a joint of the spine to 1 in front of it."""
    u = p - at
    over = step(u[:, 2], -30, 30)
    way = np.deg2rad(above * over + below * (1 - over))
    return step(u[:, 0] * np.cos(way) + u[:, 2] * np.sin(way), -half, half)


def _spine(p, bones):
    """The shares of hips, chest, neck, head and tail, as if there were no limbs."""
    # A joint belongs to the bone that hangs on it. On the tail that is the one behind it, elsewhere the one ahead.
    ahead = {"tail_5": "tail_4", "tail_4": "tail_3", "tail_3": "tail_2", "tail_2": "tail_1", "tail_1": "pelvis"}
    out, rest, behind = {}, np.ones(len(p)), "tail_5"
    for name, above, below, half in SPINE_BORDERS:
        share = _ahead(p, np.multiply(bones[name].at, 1000), above, below, half)
        out[behind], rest, behind = rest * (1 - share), rest * share, ahead.get(name, name)
    return out | {behind: rest}


def _turn(p, at, one, other, soft, blunt):
    """From 0 on one bone to 1 on the other that it meets at a joint, by the direction in which a place lies from there.

    So the skin that spans a bent joint opens like a fan. soft is half the width of the change, as the sine of an angle,
    and blunt how many mm from the joint it starts to count.
    """
    u = p - at
    across = along(one, other)
    return step(u @ across / np.sqrt((u * u).sum(1) + blunt**2), -soft, soft)


def _fold(p, at, one, other, opens, closes, core):
    """Like _turn, for a joint that is folded in the rest pose and opens far.

    Goes around the joint in degrees, from the middle of the fold toward the other bone. The share of that bone rises
    over the stretch opens, where the skin has to open like a fan, and falls over the stretch closes on the outer side.
    There the skin gets pressed together: over a short stretch it would fold through itself. Nearer to the joint than
    core mm the direction loses its meaning.
    """
    one, other = one / np.linalg.norm(one), other / np.linalg.norm(other)
    u = p - at
    x, y = u @ along(-one, other), u @ along(one, other)
    angle = np.degrees(np.arctan2(y, x)) % 360
    share = np.maximum(step(angle, *opens) * (1 - step(angle, *closes)), step(angle - 360, *opens))
    return 0.5 + (share - 0.5) * step(np.hypot(x, y), 0, core)


def _away(p, places, radius):
    """How far places lie outside a limb that is as thick as given around a line."""
    places = np.asarray(places, float)
    return (from_segments(p, places[:-1], places[1:])[0] - np.asarray(radius)).min(1)


def _near(p, lines, soft):
    """How much each of several limbs that lie close together counts at each place. lines are (places, radii)."""
    away = np.array([_away(p, *line) for line in lines])
    share = np.exp((away.min(0) - away) / soft)
    return share / share.sum(0)


def _past(p, at, one, other, back, front):
    """From 0 to 1 along a finger or toe, across the joint where one direction gives way to the other."""
    return step((p - at) @ along(np.zeros(3), np.asarray(one) + np.asarray(other)), -back, front)


def _ankle(q):
    """How much a place on the left leg follows the foot and not the shank."""
    return _past(q, JOINTS["ankle"], SHANK.axis, FOOT.axis, 17, 17)


def _leg(q):
    """How much a place on the left leg, or on the flank and belly around it, follows the leg, the part of that which
    belongs to the shank and what hangs on it, and how much of the place the arm must leave alone."""
    line = np.array([JOINTS["hip"], JOINTS["knee"], JOINTS["ankle"]]) * (1, 0, 1)
    away = from_segments(q * (1, 0, 1), line[:-1], line[1:])[0].min(1)
    p = q - JOINTS["hip"]
    down, front = p @ THIGH.axis, p @ THIGH.front
    # The skin of flank and belly takes up the swing of the thigh, over a wider stretch the farther it is from the hip.
    reach = np.where(front > 0, np.interp(down, [0, 140], [55, 115]), np.interp(down, [0, 140], [60, 100]))
    own = step(down, -55, 60) * (1 - step(away - 30, 0, reach)) * step(q[:, 1], 0, 40)
    # Between the legs it reaches farther down, because there one leg pulls it forward and the other one back. On the
    # midline it belongs to neither.
    low = 1 - step(q[:, 2], 270 - 45 * (1 - step(q[:, 1], 30, 60)), 312)
    own = np.maximum(own, low * step(q[:, 1], 0, 20))
    # The flank ahead of the hip stays with the trunk, or a tuft of its feathers would rise above the upper arm and open
    # a dark slit whenever the leg swings forward. The arm gets half of what the leg gives up: these feathers lie on it.
    free = step(q[:, 2], 300, 390) * step(q[:, 0], -30, 10)
    # Behind the knee the calf and the thigh share a wide stretch of skin. In front it is short, and the skin of the
    # belly there belongs to the thigh.
    k = q - JOINTS["knee"]
    before = step(k[:, 0], -22, 22)
    way = np.array([[0.158, -0.987]]) * (1 - before[:, None]) + np.array([[-0.57, -0.82]]) * before[:, None]
    half = 40 * (1 - before) + 19 * before
    shin = step(k[:, 0] * way[:, 0] + k[:, 2] * way[:, 1], -half, half)
    return own * (1 - free), shin, own * (1 - free / 2)


def _shoulder(q):
    """How far the skin over the left upper arm has come along it, from 0 at the shoulder to 1 before the elbow, and how
    much of the skin of the trunk counts as lying on the arm."""
    p = q - UPPER_ARM.a
    far = p @ UPPER_ARM.axis
    away = np.linalg.norm(p - far[:, None] * UPPER_ARM.axis, axis=1)
    away = np.hypot(away, np.maximum(far - UPPER_ARM.length, 0))
    return step(far, 5, 105), (1 - step(away, 22, 58)) * step(q[:, 1], 55, 80)


def _sides(p):
    """Places mirrored to the left side, and the letters of both sides with the places that belong to them."""
    left = p[:, 1] >= 0
    return np.where(left[:, None], p, p * (1, -1, 1)), (("l", left), ("r", ~left))


def body(p, bones):
    """The coat of the body and what lies under it: spine, legs down to the ankle, shoulders."""
    q, sides = _sides(p)
    leg, shin, kept = _leg(q)
    foot = _ankle(q)
    far, on = _shoulder(q)
    arm = far * on * (1 - kept)
    out = {name: share * (1 - leg - arm) for name, share in _spine(p, bones).items()}
    for side, here in sides:
        out |= {f"{side}_thigh": leg * (1 - shin) * here, f"{side}_tibia": leg * shin * (1 - foot) * here}
        out |= {f"{side}_metatarsus": leg * shin * foot * here, f"{side}_arm": arm * here}
    return out


def _knuckles(q):
    """From 0 on the palm to 1 on the second and third finger."""
    two, three = (HAND(FINGERS[k]) for k in (2, 3))
    # Their knuckles do not lie side by side.
    line = along(three[1], two[1])
    across = np.cross(line, HAND.palm)
    return step((q - two[1]) @ (across * np.sign(across @ HAND.along)), -9, 9)


def arm(p, bones):
    """Forearm and hand with their small feathers, and the skin that spans the bent elbow."""
    q, sides = _sides(p)
    fore = _turn(q, JOINTS["elbow"], UPPER_ARM.a - UPPER_ARM.b, FOREARM.b - FOREARM.a, 0.36, 6)
    # Toward the wrist everything belongs to the forearm, also the rim of the skin that spans the elbow. A sudden change
    # there would tear a ledge out of the rim when the wing opens.
    fore = np.maximum(fore, step(FOREARM.share(q), 0.6, 1.05))
    hand = fore * _turn(q, JOINTS["wrist"], FOREARM.a - FOREARM.b, HAND.along * 100, 0.5, 8)
    one, two, three = (HAND(FINGERS[k]) for k in (1, 2, 3))
    first = _near(q, [(one[1:], 6.5), (two, 7.5), (three, 7.5)], 2.5)[0]
    first = first * _past(q, one[1], along(one[0], one[1]), along(one[1], one[2]), 7, 8)
    tips = _knuckles(q)
    far = _shoulder(q)[0]
    out = {"chest": (1 - fore) * (1 - far)}
    for side, here in sides:
        out |= {f"{side}_arm": (1 - fore) * far * here, f"{side}_forearm": (fore - hand) * here}
        out |= {f"{side}_thumb": hand * first * here, f"{side}_fingers": hand * (1 - first) * tips * here}
        out[f"{side}_hand"] = hand * (1 - first) * (1 - tips) * here
    return out


def fan(p, bones):
    """The flight feathers of the wing and the long coverts on them, by the place of the root.

    When the wing opens, each feather of the forearm turns by 0.35 of the wrist's angle near the elbow up to 0.7 near
    the wrist. The first of the hand still lag a little behind it. So all of them spread like the sticks of a fan.
    """
    q, sides = _sides(p)
    share = np.clip(FOREARM.share(q), 0, 1)
    turn = 0.27 + 0.46 * share
    hand = np.maximum(2 * turn - 1, 0)
    carried = np.minimum(2 * turn, 2 - 2 * turn)
    # What the hand and the outer body pull off the forearm, the inner one pushes back.
    inner = (1 - share) * (carried + 1.5 * hand)
    outer = carried - inner
    rest = 1 - hand - carried
    # The feathers of the hand stay with it, except next to the wrist.
    on = _turn(q, JOINTS["wrist"], FOREARM.a - FOREARM.b, HAND.along * 100, 0.3, 4)
    lag = 0.5 * np.exp(-np.maximum((q - JOINTS["wrist"]) @ HAND.along - 8, 0) / 25)
    hand, outer = (1 - on) * hand + on * (1 - lag), (1 - on) * outer + on * lag
    inner, rest, tips = (1 - on) * inner, (1 - on) * rest, _knuckles(q)
    out = {}
    for side, here in sides:
        out |= {f"{side}_forearm": rest * here, f"{side}_quills": inner * here, f"{side}_quills_2": outer * here}
        out |= {f"{side}_hand": hand * (1 - tips) * here, f"{side}_fingers": hand * tips * here}
    return out


def _flesh(p, toe):
    """How far places lie outside the flesh of one toe."""
    field = Field(grain=1.0)
    legs.flesh(field, toe)
    return field(p)


def foot(p, bones):
    """The bare foot from above the ankle down."""
    q, sides = _sides(p)
    shaft = [FOOT(0.0), FOOT(0.5), FOOT(0.93)]
    lines = [(shaft, (13, 12)), (TOES[1], 5), (TOES[3], (10.5, 9, 8.5, 7)), (TOES[4], (9.5, 8, 7.5, 7, 6))]
    near = _near(q, lines, 2.2)
    # The second toe is folded against the front of the foot, so the border around it is sharp. Beside the third toe it
    # runs halfway between the flesh of both, where a narrow cleft divides them.
    second = [TOES[2][0] - 60 * FOOT.axis, TOES[2][0]]
    others = [_away(q, *lines[i]) for i in (0, 1, 3)] + [_away(q, second, 6), _flesh(q, 3)]
    two = 1 / (1 + np.exp((_flesh(q, 2) - np.min(others, 0)) / 1.2))
    near *= 1 - two
    inner, outer, horn = np.diff(TOES[2], axis=0)
    claw = _fold(q, TOES[2][2], -outer, horn, (-26, 26), (165, 265), 8)
    tip = _fold(q, TOES[2][1], -inner, outer, (-10, 30), (80, 280), 8)
    out = {"toe_claw": two * claw, "tip_d2": two * (1 - claw) * tip, "toe_d2": two * (1 - claw) * (1 - tip)}
    # The small first toe has no joint of its own.
    out["metatarsus"] = near[0] + near[1]
    for toe, rest in ((3, near[2]), (4, near[3])):
        places, before, behind = TOES[toe], FOOT.axis, "metatarsus"
        for name, first in TOE_BONES[toe]:
            way = along(places[first], places[first + 1])
            share = _past(q, places[first], before, way, 8, 8)
            out[behind] = out.get(behind, 0) + rest * (1 - share)
            rest, behind = rest * share, name
            before = way if toe != 3 or first else along(places[2], places[3])
        out[behind] = rest
    # The pad below the base of the toes stays on the ground when the foot rises above it. Its heel follows them only
    # partly, or it would stand out behind like a spur when they curl.
    pad = (1 - step(q[:, 2], 2.5, 13)) * out["metatarsus"] * (0.5 + 0.5 * step(q[:, 0], 32, 56))
    fourth = step(q[:, 1], 43, 53)
    out["metatarsus"] = out["metatarsus"] - pad
    out["toe_d3"], out["toe_d4"] = out["toe_d3"] + pad * (1 - fourth), out["toe_d4"] + pad * fourth
    low, final = _ankle(q), {}
    for side, here in sides:
        final[f"{side}_tibia"] = (1 - low) * here
        final |= {f"{side}_{name}": low * share * here for name, share in out.items()}
    return final


def table(shares, bones):
    """Rows of weights that sum to 1, one column for each bone."""
    out = np.zeros((len(next(iter(shares.values()))), len(bones)))
    for i, name in enumerate(bones):
        if name in shares:
            out[:, i] = shares[name]
    out[out < 2e-3] = 0
    return out / out.sum(1, keepdims=True)


def _last_bone(p):
    """The bone at the end of the toe or finger whose last joint lies nearest to a stiff piece, such as a claw."""
    q, sides = _sides(p)
    ends = [("metatarsus", TOES[1][-2])] + [(TOE_BONES[k][-1][0], TOES[k][-2]) for k in TOE_BONES]
    ends += [("thumb", HAND(FINGERS[1][-2])), ("fingers", HAND(FINGERS[2][-2])), ("fingers", HAND(FINGERS[3][-2]))]
    away = [np.linalg.norm(q - place, axis=1).min() for _, place in ends]
    return f"{'l' if sides[0][1].mean() > 0.5 else 'r'}_{ends[int(np.argmin(away))][0]}"


def _stiff(v, f, bones):
    """Weights for pieces that each move with a single bone at the end of a toe or finger."""
    count, piece = surface.pieces(f, len(v))
    out, names = np.zeros((len(v), len(bones))), list(bones)
    for k in range(count):
        out[piece == k, names.index(_last_bone(v[piece == k]))] = 1
    return out


def _all_of(name, count, bones):
    out = np.zeros((count, len(bones)))
    out[:, list(bones).index(name)] = 1
    return out


def hide(form, bones):
    v, f, part = form["hide_v"], form["hide_f"], form["hide_part"]
    out = table(body(v, bones), bones)
    # The plain body under the coat is one large piece. The others of its kind lie in the arms.
    under = np.flatnonzero(part == "under")
    _, piece = surface.pieces(f, len(v))
    trunk = np.bincount(piece[under]).argmax()
    arms = np.isin(part, ("l_hand", "r_hand")) | ((part == "under") & (piece != trunk))
    out[arms] = table(arm(v[arms], bones), bones)
    feet = np.isin(part, ("l_foot", "r_foot"))
    out[feet] = table(foot(v[feet], bones), bones)
    nails = np.isin(part, ("l_cuticle", "r_cuticle"))
    index = np.cumsum(nails) - 1
    out[nails] = _stiff(v[nails], index[f[nails[f].all(1)]], bones)
    lids = np.isin(part, ("l_lid", "r_lid"))
    out[lids] = _all_of("skull", lids.sum(), bones)
    return out


def _give(p, tract):
    """How far each feather bends with the skin under it, from 0 (stiff) to 1 (as if painted on), by its middle.

    Where the skin between belly and thigh slopes one way while the bones turn the other way, stiff ones would stand off
    like open shutters and show the plain body in every step. Fully soft ones would open a hole ahead of a thigh that is
    drawn far back. The skin inside the folded elbow opens to three times its length, so the feathers there have to go
    along, those on the front rim of the wing nearly as far. On the outer side of the elbow they would crumple, so they
    stay stiff.
    """
    q, _ = _sides(p)
    elbow = _past(q, JOINTS["elbow"], -UPPER_ARM.axis, FOREARM.axis, 0, 15)
    wrist = _past(q, JOINTS["wrist"], -FOREARM.axis, HAND.along, 0, 15)
    return np.select([tract == "body", tract == "arm"], [np.full(len(p), 0.75), elbow * (0.75 + 0.25 * wrist)], 0.0)


def plumage(form, bones):
    tract, v = form["feather_tract"], form["plumage_v"]
    owner, count = form["plumage_owner"], len(tract)

    def under(place, tract):
        """Weights of the skin under places of the coat."""
        out = table(body(place, bones), bones)
        for name, of in (("arm", arm), ("covert", fan)):
            some = tract == name
            out[some] = table(of(place[some], bones), bones)
        out[tract == "lash"] = _all_of("skull", (tract == "lash").sum(), bones)
        return out

    size = np.bincount(owner, minlength=count)
    middle = np.stack([np.bincount(owner, v[:, i], count) for i in range(3)], 1) / size[:, None]
    long = np.isin(tract, ("covert", "tail"))
    middle[long] = form["feather_root"][long]
    out = under(middle, tract)[owner]
    give = _give(middle, tract)[owner]
    small = give > 0
    out[small] += give[small, None] * (under(v[small], tract[owner[small]]) - out[small])
    return out


def quills(form, bones):
    v, owner, far = form["quills_v"], form["quills_owner"], form["quills_uv"][:, 1]
    count = owner.max() + 1
    lowest = np.full(count, np.inf)
    np.minimum.at(lowest, owner, far)
    at_root = far <= lowest[owner] + 1e-3
    root = np.array([v[at_root & (owner == k)].mean(0) for k in range(count)])
    out = table(body(root, bones), bones)
    wing = root[:, 0] > 0
    out[wing] = table(fan(root[wing], bones), bones)
    return out[owner]


def weights(form, bones):
    """A row of weights for every point of every mesh, with one column for each bone."""
    return {
        "hide": hide(form, bones), "plumage": plumage(form, bones), "quills": quills(form, bones),
        "claws": _stiff(form["claws_v"], form["claws_f"], bones), "eyes": _all_of("skull", len(form["eyes_v"]), bones),
    }  # fmt: skip


def together(bones):
    """The joints that turn at the same time in a tour of all joints: {label: [joint, ...]}.

    The feathers of the forearm always open with the wrist. The elbow takes the wrist along, as when a bird unfolds its
    wing: alone it would push the folded hand through the flank.
    """
    out = {}
    for bone in bones.values():
        for name, *_ in bone.joints:
            side, joint = name[:2], name[2:]
            wing = [f"{side}wrist", f"{side}quills", f"{side}quills_2"]
            if joint not in ("quills", "quills_2"):
                out[name] = [name] * (joint != "wrist") + wing * (joint in ("elbow", "wrist"))
    return out


def beside(joint, amount):
    """What else moves when the tour of all joints turns one of them, by an amount from -1 to 1: {joint: radians}.

    The folded wing lies against the thigh. It opens a little when the thigh swings back or outward, or the thigh would
    pass through its feathers.
    """
    side, _, name = joint.partition("_")
    if name not in ("hip_pitch", "hip_roll", "hip_yaw") or amount <= 0:
        return {}
    return {f"{side}_shoulder_roll": np.deg2rad(10) * amount, f"{side}_shoulder_yaw": -np.deg2rad(10) * amount}


def _filled(v, f):
    """A closed mesh as a function like those of the forms: below 0 at the places inside.

    A line from the ground up to a place inside goes through the skin an odd number of times.
    """

    def field(places):
        lines, line = np.unique(places[:, :2], axis=0, return_inverse=True)
        flat, z = v[f][..., :2], v[f][..., 2]
        middle = flat.mean(1)
        near = cKDTree(lines).query_ball_point(middle, np.linalg.norm(flat - middle[:, None], axis=2).max())
        face, through = np.repeat(np.arange(len(f)), [len(some) for some in near]), np.concatenate(near).astype(int)
        x, y = np.moveaxis(flat[face] - lines[through, None] - (1e-4, 2e-4), 2, 0)  # Never through an edge.
        # How large the three triangles between that line and the edges of a face are. Outside it, their signs differ.
        share = np.roll(x, -1, 1) * np.roll(y, 1, 1) - np.roll(x, 1, 1) * np.roll(y, -1, 1)
        hit = np.abs(np.sign(share).sum(1)) == 3
        height = (share * z[face]).sum(1)[hit] / share.sum(1)[hit]
        # One sorted list does for all lines when each has ten meters of it for itself. An even number of walls lies in
        # every one, so those of the lines before change nothing.
        walls = np.sort(1e4 * through[hit] + height)
        return 0.5 - np.searchsorted(walls, 1e4 * line + places[:, 2]) % 2

    return field


def masses(form, bones):
    """What each bone carries, one row for each: its mass in kg, the center of that from the joint and the sides of the
    box with the same inertia, both in meters.

    The finished flesh is weighed in small cubes, each for the bone that it lies on. An upper arm carries only what lies
    within its own thickness: the flesh of shoulder and breast around it belongs to the chest. Left and right weigh the
    same.
    """
    import check

    owner, places, mass = check.weigh(_filled(form["flesh_v"], form["flesh_f"]), spacing=CUBE)
    right = np.array([name.startswith("r_") for name in owner])
    places = np.where(right[:, None], places * (1, -1, 1), places)
    owner = np.array([_one_side(name) for name in owner], object)
    share, (at, deep, wide) = UPPER_ARM.share(places), number("flesh", "upper_arm").T
    ahead, aside = ((places - UPPER_ARM.a) @ way for way in (UPPER_ARM.front, UPPER_ARM.out))
    slim = np.hypot(2 * ahead / np.interp(share, at, deep), 2 * aside / np.interp(share, at, wide)) < 1
    owner[(owner == "arm") & ~slim] = "chest"
    rows = []
    for name, bone in bones.items():
        part, sign = _one_side(name), -1 if name.startswith("r_") else 1
        if part in FEATHERS:
            rows.append((FEATHERS[part], 0, 0, 0, 0.10, 0.02, 0.10))
            continue
        m, p, paired = mass[owner == part], places[owner == part] / 1000, part != name
        middle = m @ p / m.sum() * (1, paired, 1)  # Bones on the midline balance there.
        size = np.sqrt(12 * (m @ (p - middle) ** 2) / m.sum() + (CUBE / 1000) ** 2)
        whole = m.sum() / (1 + paired) - (sum(FEATHERS.values()) if part == "forearm" else 0)
        rows.append((whole, *(middle * (1, sign, 1) - bone.at), *size))
    return np.array(rows)


def _one_side(name):
    return name.removeprefix("l_").removeprefix("r_")


def loaded(bones, rows):
    """The same bones with what they carry, as masses() gives it."""
    return {
        name: replace(bone, mass=row[0], middle=tuple(row[1:4]), size=tuple(row[4:]))
        for (name, bone), row in zip(bones.items(), rows, strict=True)
    }
