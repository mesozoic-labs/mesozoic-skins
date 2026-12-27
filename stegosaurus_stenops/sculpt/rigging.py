"""How the skin goes with the bones, how heavy the bones are, and which joints move together.

All weights follow from the place on the body alone, never from the mesh, so they also fit another mesh of the same
animal. This matters most at the folds. In front of the thigh and behind the elbow the skin hangs as a thin web with a
deep pocket behind it. Both sides of a web and both walls of a pocket lie close together, so they also move together,
and nothing passes through itself.

A plate turns with one vertebra and never bends. Left and right plates stand on different vertebrae. So the skin beside
them follows two rows: each foot holds its skin, and between two feet of a row it gives way. Further down the flank it
follows the backbone itself. Where the skin gives way, and how far, is chosen. Places are in meters.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import check
import mouth
import skeleton
from adult import SPEC, head_frame
from sculptkit import joints, masses
from sculptkit.parts import rigid_weights
from sculptkit.surface import step

# After each new build of the shape, run make.py rig. It weighs the flesh, reads the soles and solves the walk again, and
# it stops when a foot misses its print or a joint leaves its range. It cannot see whether these numbers still fit. They
# were set on the shape of today:
#   here         ROOTS to SLIDES below, the heights in _leg(), 0.02 in plate_rows() and its horns 2 and 4, the end of the
#                tail in _backbone(), the oval in _blade(), and the cut at 0.65 in _owners()
#   gait.py      BOX, SOLE and HANDS
#   check.py     the boxes that part the body in parts()
#   make.py      CAMERAS
#   adult.json   in "movement": on_blade; of the walk body, push, push_inward, heel, tips, clear, lag, lead, stray and
#                fold; of the poses lower and feet
# A wrong one shows first in skin near the ground that slides in the walk, at the roots of the hooves with the toes at -55
# and +25 degrees, at the shoulder at +26, at the elbow at +20, in the five joints closest to a limit, in the bodies that
# carry the spikes (2 and 4 have to be the left ones), and in the weights that FLESH names. Change push only if a sole has
# become more than 1 cm longer or shorter.

#: The bones of a leg from the top down.
HIND_LEG = ("hind_upper", "hind_lower", "pes", "toes")
FORE_LEG = ("fore_upper", "fore_lower", "manus", "fingers")
#: How far the skin of the body goes with a leg, seen from the side. A leg that swings carries it on circles round its
#: upper joint, so it gives way there like a fan, by the angle: that folds it least. up: the middle of the fan lies so
#: far above the joint. ahead, behind: up to the first angle from straight down, in degrees, all of the skin goes with
#: the leg, and from the second on none. Wider fans fold less at the ends of the swing, but they lift the skin off the
#: ends of the ribs in every step. away: between these two distances from the joint the skin lets go of the leg sooner,
#: else a thigh would lift the belly. above: the same between two heights over the joint. leg: below the first height
#: all of the skin goes with the leg, above the second one the fan counts. reach: between these two places along the body
#: the leg ends, because the one of the other pair begins.
#: middle: rows of a height and the distances from the midline from which on the skin goes not at all and all with the
#: leg. Below 0 both legs pull at the skin between them. belly: from the first to the second place along the body this
#: zone grows until it reaches the last number to each side. So the belly in front of the thighs rises less when one of
#: them goes ahead and the other back.
ROOTS = {
    "hind": {
        "up": 0.13,
        "ahead": (5, 53),
        "behind": (12, 58),
        "away": (0.72, 1.25),
        "above": (-0.23, 0.19),
        "leg": (0.50, 0.75),
        "reach": (0.75, 1.00),
        "middle": ((0.68, -0.04, 0.04), (0.80, -0.14, 0.14), (1.00, -0.20, 0.20)),
        "belly": (0.36, 0.60, 0.30),
    },
    "fore": {
        "up": 0.27,
        "ahead": (18, 66),
        "behind": (18, 66),
        "away": (0.34, 0.69),
        "above": (-0.15, 0.24),
        "leg": (0.50, 0.68),
        "reach": (0.65, 0.35),
        "middle": ((0.60, -0.02, 0.10), (0.72, 0.045, 0.215)),
    },
}
#: The first two joints of each leg: over how many meters the skin bends there before and after the joint, how much
#: more for each meter toward the inside of the bend, where it folds, up to how far in, and on which side that is (1 is
#: ahead). The inside of knee and elbow is a fan too, just wide enough for their whole bend: a wider one makes the leg
#: thin there.
BENDS = {
    "hind": ((0.13, 1.2, 0.20, -1), (0.10, 0.25, 0.20, 1)),
    "fore": ((0.08, 0.75, 0.15, 1), (0.08, 0.25, 0.15, -1)),
}
#: The size of the feet, where 1 stands for one 55 cm long.
FEET = {"hind": 0.7, "fore": 0.6}
#: The outer toe of the hind foot begins farther back than the others. So on that side the fold under the toes runs
#: backward by this angle, in degrees. Straight across, it would bare the hidden root of the outer hoof.
SLANT = 25
#: How the borders between the pieces of back and neck lean, in degrees, positive with their lower end ahead: so the
#: belly folds evenly between the legs, and breast and shoulders stay behind when the neck bends.
LEANS = {"back_1": -4, "back_2": -38, "back_3": -41, "back_4": -34, "back_5": 0}
LEANS |= {"cervicals_1": 28, "cervicals_2": 18, "cervicals_3": 8, "cervicals_4": 8, "cervicals_5": 13}
LEANS |= {"cervicals_6": 16, "skull": 10}
#: The skin of the face is tight. It gives way behind the joint of the skull: so many meters, and over so many each way.
NAPE = 0.10, 0.095
#: Beside a row of plates the skin goes with them. Further away than this share of the height of their feet over the
#: backbone it does no more.
BESIDE = 0.85
#: The flesh of the body below the upper joint of a leg goes with the leg where the skin does so by more than this share,
#: and only beyond this distance from the midline, in meters: outside of hips and ribs. So a thigh weighs 86 kg and an
#: upper arm 25 kg. The published model of this skeleton has 90 and 23 kg (dempsey2025).
FLESH, BESIDE_RIBS = 0.5, {"hind": 0.17, "fore": 0.24}
#: The lids go with the skull alone, or they would slide over the eyes when the mouth opens. From the first to the second
#: distance from the ball of the eye, in meters, the skin begins to follow the jaw.
LIDS = 0.008, 0.045
#: How many bones may hold one place of the skin, because the website shows no more. When one of them has to go, a bone of
#: a leg counts so many times as much as a piece of the backbone, and a leg as a whole even more: they move so much farther.
MOST, LEG, WHOLE = 4, 8, 10
#: Where more than one bone of the legs pulls at the skin, as between the thighs, two pieces of the backbone hold it at
#: most. This is complete where all but the strongest of these bones have this share together. Under the belly the borders
#: of the pieces lean so much that the ones named here have hardly any place between their neighbors: they are left out.
MORE, NARROW = 0.004, ("back_1", "back_2")
#: What moves along in the tour of the joints, in degrees: how far wrists and ankles tilt, how far the knee bends when
#: the thigh goes ahead, and how far outward one leg of a pair makes room for the other. neck: how much of its way up the
#: neck goes when the back bends down. holds: joints that stop before their limit, where the skin behind the knee gets too
#: thin and that behind the elbow stands out in a sharp ledge. No other movement goes that far.
TOUR = {"tilt": 8, "knee": 60, "room": {"hind": 15, "fore": 22}, "neck": 0.8}
TOUR["holds"] = {"hind_lower_knee": 80, "fore_lower_elbow": 20}
#: At its ends the foot of a plate slides through the skin: over this share of its length, but at most so many meters.
SLIDES = 0.2, 0.014


def _ramp(t, soft=0.25):
    """From 0 to 1 with round ends and a straight middle: skin that gives way like this is squeezed least."""
    t = np.clip(t, 0, 1)
    low, high = t < soft, 1 - t < soft
    even = (t - soft / 2) / (1 - soft)
    round_low = t**2 / (2 * soft * (1 - soft))
    round_high = 1 - (1 - t) ** 2 / (2 * soft * (1 - soft))
    return np.where(low, round_low, np.where(high, round_high, even))


def _along(rows, at):
    """Rows of a place and values as smooth curves, one column for each value."""
    rows = np.array(sorted(rows), float)
    return PchipInterpolator(rows[:, 0], rows[:, 1:])(np.clip(at, *rows[[0, -1], 0]))


def _fan(ahead, up, c):
    """How much the skin at these places from the upper joint of a leg goes with it, seen from the side."""
    angle, away = np.degrees(np.arctan2(ahead, c["up"] - up)), np.hypot(ahead, up)
    (low, high), (near, far) = c["above"], c["away"]
    out, away = _ramp((high - up) / (high - low), 0.15), _ramp((away - near) / (far - near), 0.15)
    for turn, (whole, none) in ((angle, c["ahead"]), (-angle, c["behind"])):
        out = out * _ramp((none - turn) / (none - whole), 0.08) * (1 - away * step(turn, whole, none))
    return out


def _root(p, kind, joint):
    """How much the skin goes with the left and with the right leg of a pair. joint is the upper one on the left."""
    c, (x, y, z) = ROOTS[kind], p.T
    none, whole = _along(c["middle"], z).T
    if "belly" in c:
        begins, ends, wide = c["belly"]
        ahead = step(x, begins, ends)
        none, whole = none - ahead * (wide + none), whole + ahead * (wide - whole)
    fan = 1 - (1 - _fan(x - joint[0], z - joint[2], c)) * step(z, *c["leg"])
    (begins, ends), way = c["reach"], np.sign(c["reach"][1] - c["reach"][0])
    fan = fan * (1 - step(way * x, way * begins, way * ends))
    return [fan * _ramp((way * y - none) / (whole - none), 0.5) for way in (1, -1)]


def _past(p, a, b, c, even, more, most, inside):
    """0 before the joint b of a leg and 1 after it. a and c are the joints above and below it. The rest is in BENDS."""
    down = joints.unit(joints.unit(b - a) + joints.unit(c - b))
    into = inside * ((p - b) @ np.array((-down[2], 0, down[0])))
    return _ramp((p - b) @ down / (2 * (even + more * np.clip(into, 0, most))) + 0.5, 0.2)


def _leg(p, at, kind):
    """How much each place of a leg goes with its four bones, a column each. p is on the left."""
    a, b, c, d = at
    first, second = _past(p, a, b, c, *BENDS[kind][0]), _past(p, b, c, d, *BENDS[kind][1])
    # On the sole all the bending lies behind the joint of the toes, so that the hooves stay flat on the ground. On the
    # instep the fold runs forward as it rises.
    size = FEET[kind]
    top = step(p[:, 2], 0.04 * size, 0.18 * size)
    ahead = p[:, 0] - d[0] - np.maximum(p[:, 2] - 0.18 * size, 0)
    if kind == "hind":
        ahead = ahead + np.tan(np.deg2rad(SLANT)) * np.maximum(p[:, 1] - d[1], 0)
    toes = step(ahead, size * (-0.13 + 0.05 * top), size * (0.09 * top))
    return np.stack([1 - first, first * (1 - second), first * second * (1 - toes), first * second * toes], 1)


class Backbone:
    """The pieces of the body from the tip of the tail to the head, and where the skin gives way between them."""

    def __init__(self, bones):
        tail = [name for name in bones if name.startswith("caudals")]
        front = [name for name in bones if name.startswith(("back", "cervicals"))]
        self.names = [*tail[::-1], "trunk", *front, "skull"]
        #: The joints between two pieces: their names, their places, the way across which the skin gives way, and over
        #: how many meters before and after. 0.7 times the distance to the next joint lets it bend evenly all along.
        self.joints = [*tail[::-1], *front, "skull"]
        at = np.array([bones[name].at for name in self.joints], float)
        gaps = np.linalg.norm(np.diff(at, axis=0), axis=1)
        self.half = 0.7 * (np.r_[gaps[0], gaps] + np.r_[gaps, gaps[-1]]) / 2
        lean = np.deg2rad([LEANS.get(name, 0) for name in self.joints])
        self.ways = np.column_stack([np.cos(lean), 0 * lean, np.sin(lean)])
        for i in range(len(tail)):  # The tail gives way straight across.
            self.ways[i] = joints.unit(at[min(i + 1, len(tail) - 1)] - at[max(i - 1, 0)])
        self.line = at
        back, self.half[-1] = NAPE
        self.at = np.vstack([at[:-1], at[-1] - back * self.ways[-1]])

    def shares(self, beyond):
        """How much goes with each piece, a column each, from how much lies beyond each joint."""
        beyond = np.minimum.accumulate(np.column_stack([np.ones(len(beyond)), beyond]), 1)
        return -np.diff(np.column_stack([beyond, np.zeros(len(beyond))]), axis=1)

    def flank(self, p):
        """The skin that follows the backbone itself."""
        return self.shares(
            np.stack([step((p - at) @ way, -h, h) for at, way, h in zip(self.at, self.ways, self.half)], 1)
        )

    def between(self, x, feet):
        """The skin of a row of feet, by its place along the body: a foot goes with one piece, and the joints between
        two feet share out the way from one to the next. feet holds the rear and the front end of each and its piece."""
        beyond = np.zeros((len(x), len(self.joints)))
        ends = [(None, None, 0), *sorted((a, b, self.names.index(name)) for a, b, name in feet)]
        for (_, start, one), (end, _, two) in zip(ends, [*ends[1:], (None, None, len(self.names) - 1)]):
            for i, joint in enumerate(range(one, two)):
                at, half = self.at[joint, 0], self.half[joint]
                if start is None:
                    at = min(at, end - half)
                elif end is None:
                    at = max(at, start + half)
                else:
                    each = (end - start) / (two - one)
                    at = start + (i + 0.5) * each
                    half = min(0.8 * each, at - start, end - at)
                # Where little skin has to give way, it does so all along.
                beyond[:, joint] = _ramp((x - at) / (2 * half) + 0.5, np.interp(half, (0.025, 0.075), (0.08, 0.25)))
        return self.shares(beyond)

    def height(self, x):
        """How high the backbone lies."""
        order = self.line[:, 0].argsort()
        return np.interp(x, *self.line[order][:, [0, 2]].T)


class Row:
    """The feet of the plates on one side."""

    def __init__(self, feet):
        """feet holds for each its name, its body, and the places where it stands in the skin."""
        self.feet, line = [], []
        for body, p in feet:
            low, high = p[:, 0].min(), p[:, 0].max()
            for x in np.linspace(low, high, max(2, int((high - low) / 0.05))):
                near = p[np.abs(p[:, 0] - x) < max(0.02, (high - low) / 10)]
                line.append((x, *near[:, 1:].mean(0), np.ptp(near[:, 1]) / 2))
            slides = min(SLIDES[0] * (high - low), SLIDES[1])
            self.feet.append((low + slides, high - slides, body))
        self.line = np.array(sorted(line))

    def away(self, p):
        """How far each place lies from the faces of the feet or from the line between them, and how high that is."""
        x = np.clip(p[:, 0], *self.line[[0, -1], 0])
        y, z, thick = (np.interp(x, self.line[:, 0], self.line[:, i]) for i in (1, 2, 3))
        return np.maximum(np.linalg.norm(p - np.stack([x, y, z], 1), axis=1) - thick, 0), x, z


def plate_rows(made, numbers):
    """The two rows of plates as they stand in the skin, and where the feet of the spikes begin and end, with the body that
    carries them."""
    carriers, skin = skeleton.carriers(), cKDTree(made["hide"][0])

    def foot(name, number):
        p = made[name][0][numbers[name] == number]
        return p[skin.query(p, distance_upper_bound=0.02)[0] < 0.02]

    rows = {1: [], -1: []}
    for row in SPEC["plates"]["rows"]:
        number = row["number"]
        rows[1 if row["side"] == "left" else -1].append((carriers[f"plate_{number:02d}"], foot("plates", number)))
    spikes = [(carriers[f"spikes_{name}"], foot("horn", number)) for name, number in (("front", 2), ("rear", 4))]
    return [Row(feet) for feet in rows.values()], [(p[:, 0].min(), p[:, 0].max(), body) for body, p in spikes]


def _backbone(p, bones, rows, spikes, more):
    """How much the skin of trunk, neck, head and tail goes with each piece of the backbone, and the names of these. more
    is how much all bones of the legs but the strongest pull at it."""
    spine = Backbone(bones)
    # At the end of the tail both pairs of spikes hold the skin all round, and it gives way between them.
    end = spine.between(p[:, 0], spikes)
    last = min(a for row in rows for a, *_ in row.feet)
    at_end = step(-p[:, 0], -last, -last + 0.04)[:, None]
    out = (1 - at_end) * spine.flank(p) + at_end * end
    away, x, z = (np.stack(values, 1) for values in zip(*(row.away(p) for row in rows)))
    # Between the two rows the share of each falls evenly from its own plates to those of the other.
    share = (away[:, ::-1] + 1e-5) / (away.sum(1, keepdims=True) + 2e-5)
    held = sum(share[:, [i]] * spine.between(p[:, 0], [*row.feet, *spikes]) for i, row in enumerate(rows))
    high = z.mean(1) - spine.height(x.mean(1))
    near = (1 - step(away.min(1) / high, 0.04, BESIDE))[:, None]
    out = (1 - near) * out + near * held
    # The same place along the backbone, but between two pieces: one in the middle moves about as they do on average.
    kept = [i for i, name in enumerate(spine.names) if name not in NARROW]
    at, two = out @ np.interp(np.arange(len(spine.names)), kept, np.arange(len(kept))), np.zeros_like(out)
    two[:, kept] = spine.shares(step(at[:, None] - np.arange(len(kept) - 1)))
    more = step(more, 0, MORE)[:, None]
    return spine.names, (1 - more) * out + more * two


def _blade(p):
    """How much the skin over a shoulder blade goes with it. It glides under the skin and takes it along by a little
    more than half its way."""
    p = joints.left(p)
    return 0.6 * (1 - step(joints.oval(p, (1.24, 1.08), 0.26, 0.24, 0.36, 0.36), 0.45, 1)) * step(p[:, 1], 0.10, 0.30)


def _off_the_lids(p, jaw):
    """How much the skin goes with the jaw, with nothing left at the eyes."""
    eye = SPEC["eye"]
    middle = head_frame()(np.array([eye["center"]], float))[0] / 1000
    away = np.linalg.norm(joints.left(p) - middle, axis=1) - eye["diameter"] / 2000
    return jaw * step(away, *LIDS)


def _few(table, bones):
    """The same weights with at most MOST bones for each place.

    Bones of one family move much alike: each leg, the jaw, and all the others. The smallest share in a family is the
    first to go and falls to its relatives. A whole family goes only where it hardly holds the skin at all. Every share
    shrinks by as much as the first one too many has. So each is down to 0 where it is dropped, and nothing jumps.
    """
    names = list(bones)
    kin = [[f"{side}_{name}" for name in leg] for side in ("left", "right") for leg in (HIND_LEG, FORE_LEG)]
    kin.append(["dentary"])
    legs = sum(kin, [])
    kin.append([name for name in names if name not in legs])
    families = [np.array([names.index(name) for name in own]) for own in kin]
    counts = np.array([LEG if name in legs else 1 for name in names])
    every, rest = np.arange(len(table)), table * counts
    whole, first = (np.empty((len(table), len(families)), kind) for kind in (float, int))
    for i, family in enumerate(families):
        first[:, i], whole[:, i] = family[table[:, family].argmax(1)], table[:, family].sum(1)
        rest[every, first[:, i]] = 0
    # In this row each family stands once as a whole, and its smaller members stand beside it.
    row = np.hstack([WHOLE * whole, rest])
    over = -np.partition(-row, MOST, axis=1)[:, [MOST]]
    out, whole = np.clip(table - over / counts, 0, None), np.clip(whole - over / WHOLE, 0, None)
    for i, family in enumerate(families):
        alone = np.flatnonzero(out[:, family].sum(1) == 0)
        out[alone, first[alone, i]] = 1
        out[:, family] *= whole[:, [i]] / out[:, family].sum(1, keepdims=True)
    return out / out.sum(1, keepdims=True)


def hide(p, jaw, bones, rows, spikes):
    """One row for each vertex of the hide and one column for each bone. jaw tells how much each goes with the jaw."""
    column = {name: i for i, name in enumerate(bones)}
    at = {name: np.asarray(bone.at, float) for name, bone in bones.items()}
    out, left = np.zeros((len(p), len(bones))), joints.left(p)
    legs = {kind: _root(p, kind, at[f"left_{kind}_upper"]) for kind in ROOTS}
    total = np.sum([share for pair in legs.values() for share in pair], 0)
    for kind, leg in (("hind", HIND_LEG), ("fore", FORE_LEG)):
        shares = _leg(left, [at[f"left_{name}"] for name in leg], kind) / np.maximum(total, 1)[:, None]
        for side, share in zip(("left", "right"), legs[kind]):
            out[:, [column[f"{side}_{name}"] for name in leg]] += share[:, None] * shares
    names, spine = _backbone(p, bones, rows, spikes, out.sum(1) - out.max(1))
    out[:, [column[name] for name in names]] = spine * np.clip(1 - total, 0, 1)[:, None]
    blade = _blade(p)
    for side, own in (("left", p[:, 1] > 0), ("right", p[:, 1] <= 0)):
        for name in ("back_3", "back_4", "back_5", "cervicals_1"):
            taken = out[:, column[name]] * blade * own
            out[:, column[name]] -= taken
            out[:, column[f"{side}_scapula"]] += taken
    jaw = _off_the_lids(p, jaw)
    out *= 1 - jaw[:, None]
    out[:, column["dentary"]] += jaw
    out = _few(out, bones)
    out[out < 2e-3] = 0
    return out / out.sum(1, keepdims=True)


def weights(made, shares, numbers, bones):
    """{mesh: one row per vertex, one column per bone}. made holds the meshes in meters, shares how much of them goes
    with the jaw, and numbers which plate and which horn each vertex belongs to, as animal.py saves them."""
    column, one = {name: i for i, name in enumerate(bones)}, np.eye(len(bones))
    out = {"hide": hide(made["hide"][0], np.asarray(shares["hide"], float), bones, *plate_rows(made, numbers))}
    out["hooves"] = rigid_weights(*made["hooves"], made["hide"][0], out["hide"])
    carriers = skeleton.carriers()
    out["plates"] = one[[column[carriers[f"plate_{number:02d}"]] for number in numbers["plates"]]]
    horns = ("skull", "dentary", *(carriers[f"spikes_{name}"] for name in ("front", "front", "rear", "rear")))
    out["horn"] = one[[column[horns[number]] for number in numbers["horn"]]]
    for name in ("mouth", "teeth", "eyes"):
        jaw = np.asarray(shares.get(name, np.zeros(len(made[name][0]))), float)
        out[name] = np.outer(1 - jaw, one[column["skull"]]) + np.outer(jaw, one[column["dentary"]])
    return out


def _owners(part, p, bones, spine):
    """The name of the bone that the flesh at each place moves with. part is a part of the body in check.py."""
    kinds = np.dtype("U24")
    if part == "head":
        jaw = mouth.mouth().share(head_frame().back(1000 * p))
        return np.where(jaw > 0.5, "dentary", "skull").astype(kinds)
    side, at = np.where(p[:, 1] > 0, "left_", "right_"), {name: np.array(bone.at) for name, bone in bones.items()}
    owner = np.array(spine.names, kinds)[spine.flank(p).argmax(1)]
    if part in ("neck", "trunk"):
        # The muscles on the outside of a shoulder blade go with it.
        high, low = (at[f"left_{name}"] for name in ("scapula", "fore_upper"))
        way = (low - high) * (1, 0, 1)
        along = np.clip((p - high) @ way / (way @ way), 0, 1)
        away = np.linalg.norm((p - high - along[:, None] * way) * (1, 0, 1), axis=1)
        on = (away < SPEC["movement"]["masses"]["on_blade"]) & (np.abs(p[:, 1]) > low[1])
        owner[on] = np.char.add(side, "scapula")[on]
    for kind, leg, here in (("hind", HIND_LEG, p[:, 0] < 0.65), ("fore", FORE_LEG, p[:, 0] >= 0.65)):
        if part == "limbs":
            shares = _leg(joints.left(p), [at[f"left_{name}"] for name in leg], kind)
            owner[here] = np.char.add(side, np.array(leg)[shares.argmax(1)])[here]
        elif part == "trunk":
            joint = at[f"left_{leg[0]}"]
            on = here & (p[:, 2] < joint[2]) & (np.abs(p[:, 1]) > BESIDE_RIBS[kind])
            on &= np.maximum(*_root(p, kind, joint)) > FLESH
            owner[on] = np.char.add(side, leg[0])[on]
    return owner


def loaded(made, numbers, bones):
    """The same bones with the weight of the flesh round them, measured in the finished animal. made is in meters.

    The skin is filled with small cells. Each goes with one bone and weighs as much as in check.py, which adds them up
    for the whole animal. Plates and spikes are bone and horn. What of them stands outside the flesh weighs on the
    vertebra that carries them, and so do the two halves of the beak on their jaws.
    """
    spine, cells, order = Backbone(bones), [], list(bones)
    for part, p in check.parts(masses.fill([_in_mm(made["hide"])], check.CELL)).items():
        weight = np.full(len(p), check.DENSITY[part] * (check.CELL / 1000) ** 3)
        cells.append((_owners(part, p / 1000, bones, spine), p / 1000, weight))
    carriers, outside = skeleton.carriers(), check.flesh()
    horns = ("skull", "dentary", *(carriers[f"spikes_{name}"] for name in ("front", "front", "rear", "rear")))
    for name, of in (("plates", lambda number: carriers[f"plate_{number:02d}"]), ("horn", lambda i: horns[i])):
        v, f = _in_mm(made[name])
        for number in np.unique(numbers[name]):
            p = masses.fill([(v, f[numbers[name][f[:, 0]] == number])], check.FINE)
            p = p[outside(p) > 0] / 1000
            weight = np.full(len(p), check.DENSITY["plates and spikes"] * (check.FINE / 1000) ** 3)
            cells.append((np.full(len(p), of(number), "U24"), p, weight))
    owner, places, weight = (np.concatenate(rows) for rows in zip(*cells))
    return masses.loaded(bones, np.array([order.index(name) for name in owner]), places, weight)


def _in_mm(part):
    v, f = part
    return 1000 * v, f


def tour(bones):
    """The joints that move at the same time when the model shows what it can do, {label: joints}: first the head, then
    neck, back and tail as a whole, then the legs in pairs."""
    alone = joints.together(bones)
    out = {name: alone.pop(name) for name in ("skull_pitch", "skull_yaw", "skull_roll", "dentary_open")}
    for part in ("cervicals", "back", "caudals"):
        for kind in ("pitch", "yaw", "roll"):
            row = [name for name in alone if name.startswith(part) and name.endswith(kind)]
            if row:
                out[f"{part}_{kind}"] = [joint for name in row for joint in alone.pop(name)]
    return out | alone


def beside(bones):
    """What moves with a group of the tour: a function of its label and of how far it has gone, from -1 to 1.

    Wrists and ankles tilt further in the rig than the animal could, so that stiff feet lie flat on their prints. The
    tour shows only what the animal could do. A thigh that goes far ahead bends its knee, and a leg makes room for the
    other one that goes inward: else the feet would run into each other. The neck rises when the back bends down, or the
    beak would go into the ground. Some joints stop before their limit.
    """
    limits, c = {name: (low, high) for bone in bones.values() for name, _, low, high in bone.joints}, TOUR

    def turns(label, amount):
        out, ahead = {}, max(-amount, 0)
        if label.endswith("_tilt"):
            for side, way in (("left", 1), ("right", -1)):
                low, high = limits[f"{side}_{label}"]
                out[f"{side}_{label}"] = amount * (way * c["tilt"] - (high if way * amount > 0 else -low) * way)
        elif label == "hind_upper_swing":
            out = {f"{side}_hind_lower_knee": ahead * c["knee"] for side in ("left", "right")}
        elif label.endswith("_upper_spread"):
            # Outward is positive on the left and negative on the right.
            side, rest = label.split("_", 1)
            other, way = ("right", -1) if side == "left" else ("left", 1)
            out[f"{other}_{rest}"] = way * max(way * amount, 0) * c["room"][rest.split("_")[0]]
        elif label == "back_pitch":
            neck = [name for name in limits if name.startswith("cervicals") and name.endswith("pitch")]
            out = {name: max(amount, 0) * c["neck"] * limits[name][0] for name in neck}
        elif label in c["holds"]:
            for side in ("left", "right"):
                name = f"{side}_{label}"
                out[name] = max(amount, 0) * (c["holds"][label] - limits[name][1])
        return {name: np.deg2rad(angle) for name, angle in out.items()}

    return turns
