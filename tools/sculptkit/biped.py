"""The walk of a heavy animal on two legs that stands on its toes, and the poses in which it rests.

It is the walk of walk.py with another foot under it. The feet roll over the skin that is really there, the load passes
from one to the other, the body falls away from the place where the ground pushes, and the softest swing carries each
leg to its next print. The numbers of the walk have the names, units and axes that walk.py gives them, without those of
the forelegs. order is {"left_hind": 0, "right_hind": 0.5}. These are new or mean something else:

hind: ahead: not given. The feet land so far ahead of the hips that both together bear the weight, see Walk.
    lands, flat: how steep all toes come down, less than 0 with raised tips, and when they lie flat.
    lean: rows of a time and by how many degrees the foot above the toes leans farther ahead than in the sculpture: less
        than 0 when it lands, and most when it leaves the ground. It takes the place of heel.
    roots, tips: when the first and the last bone of the leading toe begin to rise, when they would have finished, and
        by how many degrees. The last one has to begin later and rise less. The other toes follow by themselves.
    push: rows of a time and how far ahead of the root of the leading toe the ground pushes.
    fold: toes that curl in the air belong here too, {"toe_bend": 18}.
body: hip, bob: one number each. The hips are highest over the standing leg.
    pitch: by how many degrees the front goes down, and when in a step it does so most.
head: turns, steady: a heavy head goes along with a part of what the body does. 0.5 is a good start for each share.
    With 1 it stays nearly still in space, as that of a small quick animal. nod counts from the landing of a foot.
"""

from dataclasses import dataclass

import mujoco
import numpy as np
from scipy.interpolate import CubicSpline

from . import rig, surface, walk


@dataclass(frozen=True)
class Leg(walk.Leg):
    """The parts of a leg that stands on its toes, without their side.

    bones are thigh, shin and foot, and digits names the two bones of each toe. The toe that comes first in it leads: it
    leaves the ground last. Each bone of a toe has a joint BONE_bend, a hinge about y straight across the foot. effort
    is as in walk.Leg, and its last number holds for all joints of the toes. An ankle that costs less than a knee lets
    the foot fly up flat ahead of its landing.
    """

    digits: tuple

    @property
    def toes(self):
        return self.digits[0][0]


def _turned(way, pitch):
    """The way ahead and up between two places after a turn about the axis that points left."""
    ahead, up = way
    return ahead * np.cos(pitch) + up * np.sin(pitch), up * np.cos(pitch) - ahead * np.sin(pitch)


def _held(path, start, middle, skin, around):
    """A toe that stays in its print while its root goes along path, rows of a place ahead and a height. Three numbers
    for each row: that height, and the pitches of the first and of the last bone.

    start and middle are its joints in the sculpture and skin that of its last bone, which rolls over the ground. When
    the print gets out of its reach, the toe leaves it softly and points at it. Its pitch would jump where the claw
    takes over from the pad and where the toe is nearly straight. So it is averaged over as many rows on either side as
    around says.
    """
    way, pitch, sole = (middle - start)[[0, 2]], np.deg2rad(np.arange(0, 80, 0.05)), walk.Sole(skin, middle)
    claw = skin[_turned((skin - middle)[:, [0, 2]].T, np.pi / 4)[1].argmin()]  # On this it stands in the end.
    long, back = np.hypot(*way), path - (claw[0], 0)
    far, reach = np.hypot(*back.T), long + np.hypot(*(claw - middle)[[0, 2]])
    # The last 5 percent of its reach the toe straightens ever more slowly, but it begins flat, however straight it is.
    last, soon = np.maximum(far / reach - 0.95, 0), surface.ease(np.arange(len(path)) / around)
    goal = path - back * (soon * (last - 0.05 * (1 - np.exp(-last / 0.05))) * reach / far)[:, None]
    # The least pitch of the last bone for which the first one reaches from there to the middle joint.
    rolled, up = sole(pitch)
    gap = np.hypot(middle[0] + rolled - goal[:, :1], up - goal[:, 1:]) - long
    least = pitch[np.where((gap <= 0).any(1), (gap <= 0).argmax(1), gap.argmin(1))]
    window = np.hanning(2 * around + 3)[1:-1]
    least = soon * np.convolve(np.pad(least, around, mode="edge"), window / window.sum(), mode="valid")
    # A root that is too near for this pitch pushes the toe a little ahead, and one that is too far lifts it.
    rolled, high = sole(least)
    ahead, down = middle[0] + rolled - goal[:, 0], goal[:, 1] - high
    slope = np.where(np.hypot(ahead, down) < long, np.arcsin(np.clip(down / long, -1, 1)), np.arctan2(down, ahead))
    # Before all this the root may also lie a little too low.
    low = np.deg2rad(np.arange(-30, 0))
    rows = np.column_stack([path[:, 1], slope - np.arctan2(-way[1], way[0]), least])
    rows = np.vstack([np.column_stack([up[0] - _turned(way, low)[1], low, 0 * low]), rows])
    rows[:, 0] = np.maximum.accumulate(rows[:, 0])
    return rows


class Foot:
    """A left foot that comes down on its toes and rolls off over their tips.

    One toe leads. While its last bone lies flat, the ground holds its middle joint. Then that bone rolls over the skin
    of its tip. Each of the other toes stays in its own print meanwhile and leaves it when it cannot reach it any
    longer. How far it has got follows from how high its root is, so it does not sink into the ground.

    The roots of the toes turn with the foot above them. So a toe that lies flat slides by a few mm if its root is
    higher than that of the leading one. Middle joints on one line across the foot let all toes roll off together.
    """

    def __init__(self, leg, at, skin, c):
        self.c, self.skin, self.joints = c, skin, tuple(f"{bone}_bend" for toe in leg.digits for bone in toe)
        rows, places = np.array(c["lean"], float), [[at[f"left_{bone}"] for bone in toe] for toe in leg.digits]
        self.lean = CubicSpline(rows[:, 0], np.deg2rad(rows[:, 1]))
        (root, knuckle), *others = places
        self.first, self.roll = (knuckle - root)[[0, 2]], walk.Sole(np.vstack([*skin.values()]), knuckle)
        # A foot that leans back presses its pad down. For each lean the root of the toes has to be at least so high.
        pad, leans = skin[leg.bones[2]] - root, np.deg2rad(np.arange(-60, 91))
        self.pad = leans, (pad[:, :1] * np.sin(leans) - pad[:, 2:] * np.cos(leans)).max(0)
        # The leading toe while the foot rolls off, and the others beside it.
        share = np.linspace(c["roots"][0], 1, 400)
        lean, bend, curl = self.lean(share), self._rising("roots", share), self._rising("tips", share)
        if (curl > bend + 1e-9).any():
            raise ValueError("The tips of the toes rise before their roots")
        ahead, high, _ = self._led(lean, bend, curl)
        self.others, flat = [], self.roll(0)[1] - self.first[1]
        around = round(0.08 * len(share) / (1 - share[0]))  # In all a sixth of the time on the ground.
        for (start, middle), (_, last) in zip(others, leg.digits[1:]):
            off = (start - root)[[0, 2]]
            x, z = _turned(off, lean)
            path = np.column_stack([root[0] + ahead + x, high + z])
            heights, *bends = _held(path, start, middle, skin[last], around).T
            self.others.append((off, heights - flat - off[1], *bends))

    def _rising(self, name, share):
        begins, ends, most = self.c[name]
        return np.deg2rad(most) * surface.ease((share - begins) / (ends - begins))

    def _led(self, lean, root, tip):
        """How far the root of the leading toe has come ahead, how high it is, and the pitch of the bone that begins
        there."""
        rolled, up = self.roll(tip)
        # The bone slopes down from its root as far as the pad behind it demands.
        needed = (np.interp(lean, *self.pad) - up) / np.hypot(*self.first)
        root = np.maximum(root, np.arcsin(np.clip(needed, -1, 1)) + np.arctan2(self.first[1], self.first[0]))
        ahead, high = _turned(self.first, root)
        return rolled + self.first[0] - ahead, up - high, root

    def __call__(self, share):
        """The foot after such shares of its time on the ground, see walk.Foot."""
        share = np.clip(share, 0, 1)
        flat = np.deg2rad(self.c["lands"]) * (1 - surface.ease(share / self.c["flat"]))
        return self.placed(self.lean(share), flat, *(flat + self._rising(name, share) for name in ("roots", "tips")))

    def placed(self, lean, flat=0.0, root=0.0, tip=0.0):
        """How far the root of the leading toe has come ahead, how high it is, its pitch, and the turns of all joints of
        the toes, {joint: radians}.

        lean is the pitch of the foot above the toes, flat that of the whole sole while it comes down, and root and tip
        are those of the two bones of the leading toe.
        """
        ahead, high, root = self._led(lean, root, tip)
        lying, pitches = self.roll(flat)[1] - _turned(self.first, flat)[1], [root, tip]
        for off, heights, *bends in self.others:
            # So much higher is its root than in a foot that lies flat.
            more = high - lying + _turned(off, lean)[1] - _turned(off, flat)[1]
            pitches += [flat + np.interp(more, heights, bend) for bend in bends]
        before = [x for first in pitches[::2] for x in (lean, first)]
        return ahead, high, root, {name: x - y for name, x, y in zip(self.joints, pitches, before)}


def underfoot(places, table, bones, leg):
    """The skin of the left foot as Walk() wants it: {bone: places} for the foot and every bone of its toes.

    places are those of the skin and the claws in meters, and table holds their weights, a column for each of the bones.
    Each place goes to the bone that moves it most.
    """
    names, most = list(bones), table.argmax(1)
    return {bone: places[most == names.index(f"left_{bone}")] for bone in (leg.bones[2], *sum(leg.digits, ()))}


class Walk(walk.Walk):
    """The whole walk of a model on two legs.

    names holds one Leg, as "hind", and no blade. skin is that of the left foot, as underfoot() gives it. What lies less
    than sole over the ground in it can touch the ground. Arms and a jaw have no course in here: add theirs to turns.

    With a seventh joint, such as a turn of the foot against the shin, a leg can hold its foot in many ways. It stays
    near the turns that turns gives its joints, here and in still(). So they decide how far outside the knee passes.

    An animal on two legs has no hands that could take a part of the weight. So the place where a foot lands is not
    free: on average the ground has to push right under the center of mass. A foot lands farther ahead the farther ahead
    of the hips the weight lies, the longer the stride is and the longer a foot stays down.
    """

    FOOT, BEAT = Foot, "left_hind"

    def __init__(self, model, bones, names, c, skin, sole):
        if not 0.5 < c["down"]["hind"] < 1:
            raise ValueError("In a walk each foot is down for more than half of a stride and for less than all of it")
        super().__init__(model, bones, names, c | {"hind": c["hind"] | {"ahead": 0.0}}, {"hind": skin}, sole)
        weight = self.center(model.qpos0)[0] - model.qpos0[0]
        self.c["hind"]["ahead"] = weight - (self.push(0) - self.way)[:, 0].mean()
        self.courses = {foot: self.step(foot, after) for foot, after in self.order.items()}

    def center(self, pose):
        """Where the center of mass is in a pose."""
        self.data.qpos[:] = pose
        mujoco.mj_kinematics(self.model, self.data)
        mujoco.mj_comPos(self.model, self.data)
        return self.data.subtree_com[1].copy()

    def trunk(self):
        """The height of the hips, and by how many degrees the front of the trunk goes down."""
        c, (most, when) = self.c["body"], self.c["body"]["pitch"]
        return self.rise("hind", c["hip"], c["bob"]), most * self.lively * np.cos(2 * walk.TURN * (self.t - when))

    def __call__(self, rounds=6, say=print):
        """One pose for each frame of the loop."""
        _, middle = self.balance(self.poses(np.column_stack([self.way, self.height]))[0])
        lands = self.c["hind"]["ahead"]
        leaves = self.c["stride"] * self.down["hind"] - lands
        told = f"a foot lands {lands:.2f} m ahead of the hips and leaves the ground {leaves:.2f} m behind them"
        return self.settle(self.push(0), middle, rounds, say, told)

    def still(self, c):
        """A pose at rest, with flat toes and the weight over both feet.

        c holds feet, {"left_hind": (ahead, out, turned, lean), "right_hind": ...}: how far ahead of its place in the
        sculpture and outward of it each foot stands, in meters, and by how many degrees it is turned outward and leans
        farther ahead over its toes. weight is the share that the left foot carries, and push how many meters ahead of
        the roots of the leading toes the ground bears it. lower is how many meters the body sinks, pitch how many
        degrees its front goes down, and turns are the other joints: {name: degrees}.
        """
        leg, foot = self.legs["hind"], self.feet["hind"]
        turns, goals, bears = {joint: np.deg2rad(x) for joint, x in c["turns"].items()}, {}, 0
        for name, (ahead, out, turned, lean) in c["feet"].items():
            side, share = name.split("_")[0], c["weight"] if name == "left_hind" else 1 - c["weight"]
            way, body = 1 if side == "left" else -1, f"{side}_{leg.toes}"
            _, high, pitch, toes = foot.placed(np.deg2rad(lean))
            turns |= {f"{side}_{joint}": float(x) for joint, x in toes.items()}
            place, axes = np.array((*(self.at[body][:2] + (ahead, way * out)), high)), rig.turn("z", way * turned)
            sloped = axes @ rig.turn("y", np.degrees(pitch))
            ways = [(body, axis, sloped @ axis, walk.ASKEW) for axis in np.eye(3)[:2]]
            goals[name] = [f"{side}_{joint}" for joint in leg.joints], [(body, (0, 0, 0), place, 1)], ways
            bears = bears + share * (place + axes @ (c["push"], 0, 0))[:2]
        at, pose = self.at[self.names.trunk] - (0, 0, c["lower"]), None
        for _ in range(8):
            pose = walk.stand(self.model, rig.pose(self.model, turns, at, rig.turn("y", c["pitch"]), pose), goals)
            at[:2] += bears - self.center(pose)[:2]
        return pose
