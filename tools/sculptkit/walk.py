"""The walk of an animal on four legs, and the poses in which it rests.

The pattern is that of walking elephants: a hind foot lands first, then the hand of the same side, and two feet or more
are always down. The work goes from the ground up. First the prints, and the feet that roll over them. Then the load,
which passes from foot to foot, and with it the place where the ground pushes. This place decides the path of the body:
it falls away from it at every moment, and it has to sway just so much that the next foot catches it. The legs come
last. They connect the body with the feet. biped.py makes the walk of a heavy animal on two legs out of the same parts.

Times are in strides, places in meters with x ahead, y to the left and z up from the ground, angles in degrees until
they reach the joints. A positive turn about y lowers what lies ahead. The animal gives the names of its bones, its
feet, and the numbers of its walk as a dictionary, c in here. The times and shares of a foot are shares of its time on
the ground:

stride, strides, frames: how long a stride is, how many make the loop, and how many frames of rig.FPS each takes.
down: the share of a stride for which a foot stands, {"hind": ..., "fore": ...}.
order: when each foot lands, {"left_hind": 0, "left_fore": ...}.
hind, fore: ahead, aside: where the joint of the toes lands, from the joint of hip or shoulder and from the midline.
    lands, flat: how steep the foot lands, less than 0 with raised toes, and when it lies flat.
    heel, tips: when the heel or the toes begin to rise, when they would have finished, and by how many degrees.
    loads, unloads: how long the foot takes to take up its load and to give it away.
    push, push_inward: rows of a time and how far ahead of the joint of the toes the ground pushes, and how far inward.
    clear, fold: how high the sole passes over the ground, and joints that bend at least so far in the air, less than 0
        for one that bends to that side, such as the elbow.
    lag, stray: how far the toes may hang behind an even course and leave the line between two prints.
    lead: how far they may run ahead of it. Without this number a foot may be thrown forward and coast to its print.
    soft: two numbers, by how many degrees a joint that carries the foot should at most change its step from one frame
        to the next: within two frames of the landing, and within two of the take-off. Then the foot comes to rest
        before it lands. Without them one with little time in the air, as on two legs, flies in fast and stops dead.
        Such a leg takes some more than these numbers. It passes closer by the other one, so give more outward. These
        joints have to fold as far as fold asks only once, just before the middle of the air, and no farther than they
        can: a knee that is held bent to the end cannot stretch in time.
    outward: how far that line bends outward, for a foot that has to pass close by the other leg. It may be left out.
    blade: how far the shoulder blade swings to each side, for fore only.
body: hip, shoulder: the mean height of these joints. bob: half the way that each of them rises and falls in a step.
    yaw, roll: how far the body turns to the right and rolls to the left, and when in the stride it does so most.
head: look: how far it turns aside once in the loop. nod: how far, and how long after a hand has landed it is lowest.
    neck_nods: the share of the neck in this. steady: which share of the way of the body aside and up it takes back.
    turns: which share of the turns of the body it takes back. Without this number all of them.
tail: swing: for each piece how far it goes aside and up and how late. level: which share of the pitch of the body the
    tail takes back. lift: when it would bend up most without delay, and which share of the delay counts for this.
    drift: how far each piece wanders aside and up over the loop.
uneven: how unlike the strides are: tempo, body and lift as shares, prints in meters, own as a start for each foot.
    turn: by up to how many degrees a print turns outward or inward, {"hind": ..., "fore": ...}. It may be left out.
"""

from dataclasses import dataclass

import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from . import rig, surface

FPS, TURN = rig.FPS, 2 * np.pi
#: The price of a sole that is too low, in m, or a joint that is too far, in radians. It rises in steps, because a
#: search that is strict from the start gets stuck before it has found the softest motion.
HARD = (6, 20, 60)
#: What it costs that a joint changes its step too much, against one that is too far by as many degrees. It is little,
#: or a leg that has no time to land softly would be hurled through the middle of the air instead.
JOLT = 0.1
#: How far a joint in the air stays inside its limits, in radians.
ROOM = np.deg2rad(3)
#: How many meters off its place a foot counts that stands askew by one radian, and how far it may miss its place.
ASKEW, MISS = 0.3, 1e-3


@dataclass(frozen=True)
class Leg:
    """What the parts of a leg are called, without their side: "left_" and "right_" stand before each name.

    bones are its four bones from the top down. joints carry the foot to its place, in the order of the leg. effort is
    what it costs to change the speed of each of them, and of the toes, in the air. The toes and the shoulder blade have
    a course of their own, by the joints TOES_bend and blade.
    """

    bones: tuple
    joints: tuple
    effort: tuple

    @property
    def toes(self):
        return self.bones[3]


@dataclass(frozen=True)
class Names:
    """What the bones of an animal are called in its rig.

    trunk is the root and stands at the height of the hips. neck and tail are pieces in a row, from the trunk outward.
    Each of them has the joints NAME_yaw and NAME_pitch, and the head also HEAD_roll.
    """

    legs: dict  # {"hind": Leg, "fore": Leg}
    neck: tuple
    tail: tuple
    head: str
    blade: str = ""  # The joint that swings a shoulder blade, without its side.
    trunk: str = "trunk"


def _saw(t, back):
    """Evenly from -1 at 0 to 1 at back and home to -1 at 1, with round corners."""
    fine, order = np.arange(2000) / 2000, np.arange(1, 13)
    y = np.where(fine < back, 2 * fine / back - 1, 1 - 2 * (fine - back) / (1 - back))
    waves = (y[:, None] * np.exp(-1j * TURN * fine[:, None] * order)).mean(0) * np.exp(-0.5 * (0.28 * order) ** 2)

    def curve(t):
        return np.real(np.exp(1j * TURN * t[..., None] * order) @ waves)

    return curve(np.asarray(t, float)) / curve(fine).max()


def _quick(stiff, pull, rows, short, hard):
    """The move with the lowest price: solve for the rules that are broken, until these stay the same. Now and then that
    goes in circles, and then the last move has to do. The finished animals walk with it."""
    broken = short > 0
    for _ in range(20):
        a, e = rows[broken], short[broken]
        move = np.linalg.solve(stiff + hard**2 * a.T @ a, pull + hard**2 * a.T @ e)
        before, broken = broken, short > rows @ move
        if (broken == before).all():
            break
    return move


def _sure(stiff, pull, rows, short, hard):
    """The same move, but no step goes farther than the price falls. So it cannot go in circles."""
    move, over = np.zeros(len(pull)), short
    for _ in range(60):
        broken = over > 0
        a, e = rows[broken], short[broken]
        way = np.linalg.solve(stiff + hard**2 * a.T @ a, pull + hard**2 * a.T @ e) - move
        less = rows @ way
        # The slope of the price rises along the way, and faster or slower where a rule begins or ceases to be broken.
        turns = np.flatnonzero(broken != (over > less))
        turns = turns[np.argsort(over[turns] / less[turns])]
        at, bend = np.r_[0, over[turns] / less[turns], 1], np.where(broken, -1, 1)[turns] * (hard * less[turns]) ** 2
        first = way @ stiff @ way + ((hard * less[broken]) ** 2).sum()
        slope = np.cumsum(np.r_[-first, (first + np.cumsum(np.r_[0, bend])) * np.diff(at)])
        part = np.interp(0, slope, at)
        move, over = move + part * way, over - part * less
        if not len(turns):
            break
    return move


def _softest(y, judge, effort, rounds=60, find=_quick):
    """The motion with the smallest changes of speed that keeps to the rules, a row of joints for each frame. The first
    and the last three frames stay as they are.

    judge(y) gives the rules at a motion and what is short of them. A rule is a row with a number for each joint of each
    free frame: its product with their changes should be what is short. effort is the price of each joint, and find the
    search for each move, _quick or _sure.
    """
    free = slice(3, -3)
    # What a motion costs: the changes of speed, and the changes of these.
    bends = np.vstack([np.diff(np.eye(len(y)), k, axis=0) for k in (2, 3)])
    stiff = np.kron(bends[:, free].T @ bends[:, free], np.diag(effort**2))

    def price(y, short, hard):
        return ((bends @ y * effort) ** 2).sum() + hard**2 * (np.clip(short, 0, None) ** 2).sum()

    rows, short = judge(y)
    for hard in HARD:
        for _ in range(rounds):
            move = find(stiff, -(bends[:, free].T @ (bends @ y) * effort**2).ravel(), rows, short, hard)
            # A rule is a straight line where the foot goes in a curve. Take only as much of the step as helps.
            now = price(y, short, hard)
            for part in 0.5 ** np.arange(12):
                tried = y.copy()
                tried[free] += part * move.reshape(tried[free].shape)
                found = judge(tried)
                gain = now - price(tried, found[1], hard)
                if gain > 0:
                    break
            else:
                break
            y, (rows, short) = tried, found
            if gain < 1e-5 * now:
                break
    return y


class Sole:
    """Where the joint of the toes is while the foot rolls over the ground without sliding, for every pitch of the toes.

    The skin decides it: places all over the foot, and the joint. Toes up, the foot stands on the edge of its heel, toes
    down on the tips of its hooves.
    """

    def __init__(self, skin, joint):
        self.pitch = np.deg2rad(np.arange(-30, 80.01, 0.25))
        sole, touch = skin - joint, []
        for a in self.pitch:
            own = sole if a <= 0 else sole[sole[:, 0] > 0]  # The heel has left the ground before the toes turn.
            height = own[:, 2] * np.cos(a) - own[:, 0] * np.sin(a)
            touch.append([-height.min(), *own[height < height.min() + 1e-3][:, [0, 2]].mean(0)])
        self.up, *edge = np.array(touch).T
        # From one pitch to the next the foot turns about the place that touches.
        x, z = ((e[1:] + e[:-1]) / 2 for e in edge)
        a, b = self.pitch[:-1], self.pitch[1:]
        self.ahead = np.r_[0, np.cumsum(x * (np.cos(a) - np.cos(b)) + z * (np.sin(a) - np.sin(b)))]
        self.ahead -= np.interp(0, self.pitch, self.ahead)

    def __call__(self, pitch):
        return np.interp(pitch, self.pitch, self.ahead), np.interp(pitch, self.pitch, self.up)


class Foot:
    """A left foot that rolls from its heel over the tips of its hooves, with all toes in one piece.

    leg is its Leg, at tells where the joints of the sculpture are, skin holds places of the sculpture all over the
    foot, and c the numbers of the foot in the walk. joints are those of the toes, and skin tells what goes with each
    bone.
    """

    def __init__(self, leg, at, skin, c):
        self.c, self.joints = c, (f"{leg.toes}_bend",)
        joint = at[f"left_{leg.toes}"]
        front, self.roll = skin[:, 0] > joint[0], Sole(skin, joint)
        self.skin = {leg.bones[2]: skin[~front], leg.toes: skin[front]}

    def __call__(self, share):
        """The foot after such shares of its time on the ground: how far the joint of the toes has come ahead, how high
        it is, the pitch of the toes in radians, and the turns of the joints of the toes.

        It comes down softly on the edge of its heel, lies flat, lifts the heel and rolls over the tips of its hooves.
        """
        c = self.c
        lands = c["lands"] * (1 - surface.ease(share / c["flat"]))
        pitch, toes = (
            np.deg2rad(lands + most * surface.ease((share - leaves) / (rests - leaves)))
            for leaves, rests, most in (c["heel"], c["tips"])
        )
        return *self.roll(toes), toes, {self.joints[0]: toes - pitch}


def _missed(foot, miss):
    """What to say when a foot cannot reach its place. miss is in m, as Reach returns it."""
    off = f"{1000 * miss:.1f} mm, or stands askew by {np.degrees(miss / ASKEW):.1f} degrees"
    return f"{foot} misses its place by {off}. Is one of its joints at a limit?"


class Walk:
    """The whole walk of a model.

    model holds the bones with their masses, and bones is what it was written from. skin is the skin and the hooves of
    the left foot and the left hand of the sculpture, {"hind": places, "fore": places}. What lies less than sole over
    the ground in it can touch the ground.

    turns has the course of each joint that does not carry a foot, {name: radians for each frame}. A back that bends has
    joints that this module does not know. Add their course there before calling the Walk, and the legs follow.
    """

    #: What a foot of this animal does on the ground, and the foot after whose landing the head nods.
    FOOT, BEAT = Foot, "left_fore"

    def __init__(self, model, bones, names, c, skin, sole):
        self.model, self.data, self.names, self.c = model, mujoco.MjData(model), names, c
        self.legs, self.order, self.down = names.legs, c["order"], c["down"]
        if any(c[name] < 1 or c[name] % 1 for name in ("strides", "frames")):
            raise ValueError("strides and frames have to be whole numbers above 0, or the walk does not close")
        #: How far the whole walk goes.
        self.along = c["stride"] * c["strides"]
        # Some strides take a little longer than others.
        t, slow = np.arange(c["strides"] * c["frames"]) / c["frames"], c["uneven"]["tempo"] * c["strides"] / TURN
        self.t = t + slow * (np.sin(TURN * t / c["strides"] + 1) - np.sin(1))
        self.at = {name: np.asarray(bone.at, float) for name, bone in bones.items()}
        self.feet = {kind: self.FOOT(self.legs[kind], self.at, places, c[kind]) for kind, places in skin.items()}
        self.lowest = {foot: self.underside(foot, sole) for foot in self.order}
        self.way = np.outer(c["stride"] * self.t, (1, 0))
        self.courses = {foot: self.step(foot, after) for foot, after in self.order.items()}
        self.upper()

    def underside(self, foot, sole):
        """The outermost points of the sole in all directions in which it can meet the ground, seen from the joint of
        the bone that they move with: the number of its body and the points, for each bone that has any."""
        side, kind = foot.split("_")
        pitch, roll = np.deg2rad(np.meshgrid(np.arange(-40, 111, 10), np.arange(-30, 31, 10))).reshape(2, -1)
        down = np.stack([np.sin(pitch) * np.cos(roll), np.sin(roll), -np.cos(pitch) * np.cos(roll)])
        parts = []
        for name, points in self.feet[kind].skin.items():
            body, points = f"{side}_{name}", points[points[:, 2] < sole] * (1, 1 if side == "left" else -1, 1)
            if len(points):
                parts.append((self.model.body(body).id, points[np.unique((points @ down).argmax(0))] - self.at[body]))
        return parts

    def number(self, foot):
        """For each frame the number of the print in which this foot stands or stood last."""
        return np.floor(self.t - self.order[foot] + 1e-9)

    def prints(self, foot, count):
        """Where the joint of the toes stands in the print with this number, x and y. No two prints are quite alike."""
        side, kind = foot.split("_")
        c, uneven = self.c[kind], self.c["uneven"]
        a = TURN * (count / self.c["strides"] + uneven["own"][foot])
        x = self.at[f"left_{self.legs[kind].bones[0]}"][0] + c["ahead"] + self.c["stride"] * (self.order[foot] + count)
        y = c["aside"] + 0.7 * uneven["prints"] * np.cos(a + 1)
        return np.stack([x + uneven["prints"] * np.sin(a), y if side == "left" else -y], -1)

    def heading(self, foot, count):
        """By how many radians the foot in the print with this number is turned to the left, against the sculpture."""
        side, kind = foot.split("_")
        most = self.c["uneven"].get("turn", {}).get(kind, 0)
        a = TURN * (count / self.c["strides"] + self.c["uneven"]["own"][foot])
        return np.deg2rad(most if side == "left" else -most) * np.sin(a + 2.3)

    def within(self, foot, ahead, aside=0.0):
        """A place in the print of each frame, so far ahead of the joint of the toes and to its left: x and y."""
        count = self.number(foot)
        turned = self.heading(foot, count)
        x, y = ahead * np.cos(turned) - aside * np.sin(turned), ahead * np.sin(turned) + aside * np.cos(turned)
        return self.prints(foot, count) + np.column_stack([x, y])

    def step(self, foot, after):
        """The course of a foot while it stands: the joint of its toes, the pitch of the toes in radians, the turns of
        their joints, and in which frames it does."""
        kind = foot.split("_")[1]
        share = (self.t - after - self.number(foot)) / self.down[kind]
        ahead, up, toes, turns = self.feet[kind](share)
        return np.column_stack([self.within(foot, ahead), up]), toes, turns, share <= 1

    def push(self, share):
        """Where the ground pushes, x and y, when the hands carry this share of the weight."""
        total, moment = 0, 0
        for foot, after in self.order.items():
            side, kind = foot.split("_")
            c = self.c[kind]
            s = (self.t - after - self.number(foot)) / self.down[kind]
            load = np.where((s > 0) & (s < 1), surface.ease(s / c["loads"]) * surface.ease((1 - s) / c["unloads"]), 0)
            load = load * (share if kind == "fore" else 1 - share)
            inward = c["push_inward"] * (-1 if side == "left" else 1)
            here = self.within(foot, np.interp(s, *np.array(c["push"], float).T), inward)
            total, moment = total + load, moment + load[:, None] * here
        return moment / total[:, None]

    def late(self, x, by):
        """The same curve by some part of a stride later."""
        t = self.t
        return np.interp(t - by, np.r_[t - self.c["strides"], t, t + self.c["strides"]], np.r_[x, x, x])

    def rise(self, kind, mean, bob):
        """The height of the hips or the shoulders. They are lowest while both of their legs carry them."""
        when = self.t - self.order[f"left_{kind}"] - (self.down[kind] - 0.5) / 2
        return mean - self.lively * bob * np.cos(2 * TURN * when)

    def trunk(self):
        """The height of the hips, and by how many degrees the front of the trunk goes down because the shoulders have a
        height of their own."""
        c = self.c["body"]
        height, high = (
            self.rise(kind, c[k], bob) for k, kind, bob in zip(("hip", "shoulder"), ("hind", "fore"), c["bob"])
        )
        hip, shoulder = (self.at[f"left_{self.legs[kind].bones[0]}"] for kind in ("hind", "fore"))
        apart = (shoulder - hip)[[0, 2]]
        return height, np.degrees(np.arctan2(apart[1], apart[0]) - np.arcsin((high - height) / np.hypot(*apart)))

    def upper(self):
        """How the trunk turns, and the tail, the blades and the toes."""
        t, c, loop = self.t, self.c["body"], TURN * self.t / self.c["strides"]
        #: How far the body goes in each frame, as a share of the usual: no two strides are quite alike.
        self.lively = lively = 1 + self.c["uneven"]["body"] * np.cos(loop + 2.2)
        self.height, pitch = self.trunk()
        yaw, roll = (-most * lively * np.cos(TURN * (t - when)) for most, when in (c["yaw"], c["roll"]))
        self.angles = np.deg2rad(np.stack([yaw, pitch, roll], 1))
        self.turned = Rotation.from_euler("ZYX", self.angles).as_matrix()
        # The tail swings from its root against the hips. It hangs behind the heavy body and is not pumped by it: each
        # piece follows the one before, and together they take back most of what the trunk pitches.
        a, tail, pieces = {}, self.c["tail"], self.names.tail
        top, share = tail["lift"]
        for i, (name, (aside, up, by)) in enumerate(zip(pieces, tail["swing"], strict=True), 1):
            far = 3 * i / len(pieces)
            slow = np.sin(loop + 0.8 - 0.5 * far), np.sin(loop + 1.9 - 0.4 * far)
            a[f"{name}_yaw"] = aside * np.cos(TURN * (t - c["yaw"][1] - by)) + tail["drift"][0] * slow[0]
            lift = up * np.cos(2 * TURN * (t - top - share * by)) + tail["drift"][1] * slow[1]
            a[f"{name}_pitch"] = lift - tail["level"] / len(pieces) * self.late(pitch - pitch.mean(), share * by)
        for foot, after in self.order.items():
            side, kind = foot.split("_")
            if kind == "fore":
                a[f"{side}_{self.names.blade}"] = self.c[kind]["blade"] * _saw(t - after, self.down[kind])
        self.turns = {name: np.deg2rad(x) for name, x in a.items()}
        for foot, (_, _, toes, _) in self.courses.items():
            self.turns |= {f"{foot.split('_')[0]}_{joint}": x for joint, x in toes.items()}

    def neck(self, at):
        """The turns of neck and head while the trunk goes through these places.

        They undo the turns of the trunk and a part of its way aside and up, a little late, so that the head moves less
        than the body. The head is lowest while one hand stands alone and highest while both stand, as in walking hoofed
        animals. So it weighs less while the load passes from one hand to the other. It looks aside once in a loop. All
        pieces of the neck turn alike.
        """
        c, loop, head, pieces = self.c["head"], TURN * self.t / self.c["strides"], self.names.head, self.names.neck
        yaw, pitch, roll = (self.angles - self.angles.mean(0)).T * c.get("turns", 1)
        root, count = self.at[pieces[0]], len(pieces)
        way = (at + self.turned @ (root - self.at[self.names.trunk]))[:, 1:]
        # So far the head goes aside for each radian by which the whole neck bends.
        reach = np.linalg.norm(self.at[head] - root) * (count + 1) / (2 * count)
        aside, up = (way - way.mean(0)).T * np.array(c["steady"])[:, None] / reach
        most, after = c["nod"]
        nod = np.cos(2 * TURN * (self.t - self.order[self.BEAT] - after)) + 0.55 * np.cos(loop + 2)
        look, nod = np.deg2rad(c["look"]) * (1 - np.cos(loop + 0.3)) / 2, np.deg2rad(most) * nod
        bends = 0.5 * look - self.late(yaw + aside, 0.02), c["neck_nods"] * nod - self.late(pitch - up, 0.02)
        turns = {f"{name}_{way}": x / count for name in pieces for way, x in zip(("yaw", "pitch"), bends)}
        return turns | {
            f"{head}_yaw": 0.5 * self.late(look, 0.10) + self.late(aside, 0.04),
            f"{head}_pitch": (1 - c["neck_nods"]) * self.late(nod, 0.05) - self.late(up, 0.04),
            f"{head}_roll": -0.7 * self.late(roll, 0.04),
        }

    def poses(self, at, start=None):
        """The poses with the trunk at these places and every foot that stands in its print, and by how many meters each
        foot misses it at worst."""
        turns = self.turns | self.neck(np.asarray(at))
        start = [None] * len(at) if start is None else start
        q = [
            rig.pose(self.model, {name: x[i] for name, x in turns.items()}, at[i], self.turned[i], start[i])
            for i in range(len(at))
        ]
        q, worst = np.array(q), dict.fromkeys(self.courses, 0)
        for foot, (course, toes, _, down) in self.courses.items():
            side, kind = foot.split("_")
            leg, turned = self.legs[kind], self.heading(foot, self.number(foot))
            body, reach = f"{side}_{leg.toes}", rig.Reach(self.model, [f"{side}_{name}" for name in leg.joints])
            for i in np.flatnonzero(down):
                along = np.cos(toes[i]) * np.cos(turned[i]), np.cos(toes[i]) * np.sin(turned[i]), -np.sin(toes[i])
                across = -np.sin(turned[i]), np.cos(turned[i]), 0
                ways = [(body, (1, 0, 0), along, ASKEW), (body, (0, 1, 0), across, ASKEW)]
                q[i], miss = reach(q[i], [(body, (0, 0, 0), course[i], 1)], ways)
                worst[foot] = max(worst[foot], miss)
            self.swing(foot, q)
        return q, worst

    def swing(self, foot, q):
        """Carry a leg through the air: the softest motion of its joints that goes on from the ground and comes back to
        it, while the sole stays above an arch and some joints fold at least so far. The toes stay near the line between
        two prints, and they keep up with a course that ends at rest. With soft the joints end their way at rest too."""
        side, kind = foot.split("_")
        m, d, down, c, uneven = self.model, self.data, self.courses[foot][3], self.c[kind], self.c["uneven"]
        leg = self.legs[kind]
        names = [*leg.joints, *self.feet[kind].joints]
        ids = [m.joint(f"{side}_{name}").id for name in names]
        toes, loop = m.body(f"{side}_{leg.toes}").id, np.array((self.along, 0))
        columns, (low, high) = m.jnt_qposadr[ids], m.jnt_range[ids].T
        low, high, hinges = low + ROOM, high - ROOM, len(ids)
        for step, first in enumerate(np.flatnonzero(~down & np.roll(down, 1))):
            frames = int(np.argmax(np.roll(down, -first)))
            around, window = np.divmod(first - 3 + np.arange(frames + 6), len(q))
            air = slice(3, 3 + frames)
            arch = np.sin(np.pi * np.arange(1, frames + 1) / (frames + 1)) ** 1.6
            clear = c["clear"] * (
                1 + uneven["lift"] * np.sin(TURN * (step / self.c["strides"] + uneven["own"][foot] + 0.1))
            )
            part, least, most = np.arange(1, frames + 1) / (frames + 1), *(np.tile(x, (frames, 1)) for x in (low, high))
            for name, fold in c["fold"].items():  # A knee folds to angles above 0, an elbow to angles below 0.
                i, way = names.index(name), np.sign(fold)
                if "soft" in c and name in leg.joints:
                    (least if fold > 0 else most)[frames // 2 - 1, i] = np.clip(np.deg2rad(fold), low[i], high[i])
                    continue
                # A toe is still bent the other way when it leaves the ground. It has half of the time to get over that.
                leaves, lands = (way * min(way * x, 0) for x in q[window[[2, -3]], columns[i]])
                other = leaves * (1 - surface.ease(2 * part)) + lands * surface.ease(2 * part - 1)
                (least if fold > 0 else most)[:, i] = np.deg2rad(fold) * arch + other
            course = self.courses[foot][0][window, :2] + around[:, None] * loop
            share = surface.ease(part)[:, None]
            x, y = ((1 - share) * course[2] + share * course[-3] - around[air, None] * loop).T
            if "outward" in c:
                y = y + (1 if side == "left" else -1) * c["outward"] * arch
            # Each rule: a body, places on it, a direction, and how far these have to be at least in this direction.
            rules = [(body, points, (0, 0, 1), clear * arch) for body, points in self.lowest[foot]]
            near = [((1, 0, 0), x - c["lag"]), ((0, 1, 0), y - c["stray"]), ((0, -1, 0), -y - c["stray"])]
            if "lead" in c:
                near.append(((-1, 0, 0), -x - c["lead"]))
            rules += [(toes, np.zeros((1, 3)), way, goal) for way, goal in near]
            carries = {body: [self.above(body, joint) for joint in m.jnt_bodyid[ids]] for body, *_ in rules}
            if "soft" in c:
                # Rows for the frames within two of the take-off and of the landing that a change in the air can reach:
                # what each frame does to the change of a step there, for each joint that carries the foot.
                legs, bends = len(leg.joints), np.diff(np.eye(frames + 6), 2, axis=0)[[1, 2, 3, 4, -4, -3, -2]]
                jolts = JOLT * np.kron(bends[:, air], np.eye(hinges)[:legs])
                gentle = JOLT * np.deg2rad(np.repeat(c["soft"][::-1], [4 * legs, 3 * legs]))

            def judge(y):
                rows, short = [np.eye(frames * hinges), -np.eye(frames * hinges)], [least - y[air], y[air] - most]
                for i in range(frames):
                    d.qpos[:] = q[window[3 + i]]
                    d.qpos[columns] = y[3 + i]
                    mujoco.mj_kinematics(m, d)
                    for body, points, way, goal in rules:
                        place = d.xpos[body] + points @ d.xmat[body].reshape(3, 3).T
                        row = np.zeros((len(points), frames, hinges))
                        row[:, i] = np.cross(d.xaxis[ids], place[:, None] - d.xanchor[ids]) @ way
                        row[:, i] *= carries[body]
                        rows.append(row.reshape(len(points), -1)), short.append(goal[i] - place @ way)
                if "soft" in c:
                    change = JOLT * (bends @ y[:, :legs]).ravel()
                    rows += [-jolts, jolts]
                    short += [change - gentle, -change - gentle]
                return np.vstack(rows), np.hstack([np.ravel(x) for x in short])

            effort = [*leg.effort[: len(leg.joints)], *leg.effort[-1:] * len(self.feet[kind].joints)]
            find = _sure if "soft" in c else _quick
            q[np.ix_(window, columns)] = _softest(q[np.ix_(window, columns)], judge, np.array(effort, float), find=find)

    def above(self, body, other):
        """Whether a body moves with another one: that is itself or carries it."""
        while body > other:
            body = self.model.body_parentid[body]
        return body == other

    def balance(self, poses):
        """Where the ground has to push so that the body moves like this, and the path of the center of mass."""
        return rig.push(self.model, poses, (self.along, 0, 0), 1 / FPS)

    def carried(self, push, height):
        """The path of a mass at this height over a ground that pushes at these places: push = x - height / g * x''."""
        wave = TURN * np.fft.fftfreq(len(push), 1 / FPS)[:, None]
        return np.real(np.fft.ifft(np.fft.fft(push, axis=0) / (1 + height / rig.GRAVITY * wave**2), axis=0))

    def __call__(self, hands, rounds=6, say=print):
        """One pose for each frame of the loop. The hands carry a share of the weight between these two numbers."""
        _, middle = self.balance(self.poses(np.column_stack([self.way, self.height]))[0])
        ahead = (middle[:, 0] - self.way[:, 0]).mean()
        # They carry as much as they must for the push to lie under the weight on average.
        low, high = hands
        for _ in range(30):
            share = (low + high) / 2
            low, high = (share, high) if (self.push(share) - self.way)[:, 0].mean() < ahead else (low, share)
        if not hands[0] + 1e-6 < share < hands[1] - 1e-6:
            raise ValueError(
                f"The weight lies {ahead:.2f} m ahead of the hips. No share on the hands from {hands} bears it"
            )
        return self.settle(self.push(share), middle, rounds, say, f"the hands carry {share:.0%} of the weight")

    def settle(self, goal, middle, rounds, say, told):
        """Move the body until the ground pushes where it should, round by round, and return the poses of the best
        round. That is not always the last: now and then the search for a swing ends a little off the softest one.

        goal is where it should push in each frame, and middle the path of the center of mass while the body goes evenly
        straight ahead. told is the first half of what is said at the end.
        """
        path, done = self.way + self.carried(goal - self.way, middle[:, 2].mean()) - (middle[:, :2] - self.way), []
        for _ in range(rounds):
            poses, misses = self.poses(np.column_stack([path, self.height]), done[-1][1] if done else None)
            push, middle = self.balance(poses)
            done.append((np.abs(goal - push).max(), poses, misses, np.ptp(middle[:, 1])))
            path = path + self.carried(goal - push, middle[:, 2].mean())
        off, poses, misses, sway = min(done, key=lambda row: row[0])
        foot, miss = max(misses.items(), key=lambda row: row[1])
        if miss > MISS:
            raise ValueError(_missed(foot, miss))
        say(f"{told}, and the body sways by {1000 * sway:.0f} mm")
        say(f"feet within {1000 * miss:.2f} mm of their places, push within {1000 * off:.0f} mm of the load")
        return poses


def stand(model, start, goals):
    """The pose with every foot in its place. goals has for each foot the joints that carry it there, and the points and
    directions that rig.Reach wants."""
    joints, points, ways = (sum(rows, []) for rows in zip(*goals.values()))
    pose, miss = rig.Reach(model, joints)(start, points, ways)
    if miss > MISS:
        alone = {foot: rig.Reach(model, own)(pose, *goal)[1] for foot, (own, *goal) in goals.items()}
        raise ValueError(_missed(*max(alone.items(), key=lambda row: row[1])))
    return pose


def still(model, bones, names, c):
    """A pose at rest. The trunk and the free joints are set, and the legs reach the ground.

    c holds in meters lower, how far the body sinks, and feet, how far ahead of its place in the sculpture and outward
    of it each foot stands, and in degrees pitch, how far the front goes down, and turns, the joints: {name: angle}.
    """
    turns, goals = {joint: np.deg2rad(x) for joint, x in c["turns"].items()}, {}
    for foot, (ahead, out) in c["feet"].items():
        side, kind = foot.split("_")
        body = f"{side}_{names.legs[kind].toes}"
        place = np.asarray(bones[body].at) + (ahead, out if side == "left" else -out, 0)
        ways = [(body, (1, 0, 0), (1, 0, 0), ASKEW), (body, (0, 1, 0), (0, 1, 0), ASKEW)]
        goals[foot] = [f"{side}_{joint}" for joint in names.legs[kind].joints], [(body, (0, 0, 0), place, 1)], ways
    start = rig.pose(model, turns, np.asarray(bones[names.trunk].at) - (0, 0, c["lower"]), rig.turn("y", c["pitch"]))
    return stand(model, start, goals)
