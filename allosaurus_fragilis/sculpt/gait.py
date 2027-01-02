"""The walk of the adult and the poses in which it rests: what biped.py of the kit wants to know, and what it leaves out.

The kit moves hips, legs, neck and tail. Here the back takes back a part of what the hips turn, the arms hang down and
swing a little, the mouth opens and shuts by a hair's breadth, and two toes close while the foot is in the air.

The numbers are in the section "movement" of adult.json. How an allosaur moved is estimated at best.
"""

import numpy as np
from scipy.spatial.transform import Rotation

from adult import SIDES, SPEC
from rigging import BACK, LEG, NECK, TAIL, TOES
from sculptkit import biped, rig, walk

MOVES = SPEC["movement"]
WALK = MOVES["walk"]
#: How far the whole walk goes, in meters.
WAY = WALK["stride"] * WALK["strides"]
#: The leg with its seven joints. The third toe leads: it leaves the ground last. The numbers say what it costs to change
#: the speed of each joint in the air. The thigh is the heaviest part.
HIND = biped.Leg(
    LEG,
    ("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt", "foot_turn"),
    (2, 2, 2, 1, 1.5, 1, 1, 0.6),
    (TOES["III"], TOES["II"], TOES["IV"]),
)
NAMES = walk.Names(legs={"hind": HIND}, neck=NECK, tail=TAIL, head="skull")
#: Skin of the foot that lies lower than this can touch the ground, in meters.
SOLE = 0.03
FULL = 2 * np.pi


def _both(turns):
    """Turns of the joints on both sides, from those of the left: {name without side: degrees}."""
    return {
        f"{side}_{name}": x if name.endswith(("swing", "elbow", "wrist", "bend", "curl")) else sign * x
        for name, x in turns.items()
        for sign, side in SIDES
    }


class Walk(biped.Walk):
    """The walk of the kit with a back, arms and a jaw that go along."""

    def upper(self):
        super().upper()
        c, t, loop = self.c, self.t, FULL * self.t / self.c["strides"]
        self.turns |= {name: np.full_like(t, np.deg2rad(x)) for name, x in _both(c["hind"]["way"]).items()}
        # The chest points almost straight ahead, whatever the hips do. Each piece of the back follows the one behind it.
        for kind, turned in zip(("yaw", "roll"), (self.angles - self.angles.mean(0)).T[[0, 2]]):
            for i, name in enumerate(BACK):
                self.turns[f"{name}_{kind}"] = -c["back"][kind] / len(BACK) * self.late(turned, c["back"]["late"] * i)
        # An arm swings against the leg of its own side and a little late, because it only hangs there.
        for sign, side in SIDES:
            after = self.order[f"{'right' if sign > 0 else 'left'}_hind"]
            for name, (most, late) in (("upper_arm_swing", c["arms"]["swing"]), ("forearm_elbow", c["arms"]["elbow"])):
                self.turns[f"{side}_{name}"] = np.deg2rad(most) * np.cos(FULL * (t - after - late))
            # In the air the toes of a bird close. They have opened again before the foot lands.
            foot = f"{side}_hind"
            air = np.clip(
                (t - self.order[foot] - self.number(foot) - self.down["hind"]) / (1 - self.down["hind"]), 0, 1
            )
            shut = np.sin(np.pi * air) ** 2
            for name, most in c["hind"]["closes"].items():
                self.turns[f"{side}_{name}"] = sign * np.deg2rad(most) * shut
        open_, more = c["head"]["jaw"]
        self.turns["jaw_open"] = np.deg2rad(open_ + more * np.cos(2 * loop + 0.6))

    def neck(self, at):
        """The neck begins at the chest, and that turns less than the hips. The head of the sculpture is held almost level,
        but in the walk the snout points down a little farther."""
        hips, turned = self.angles, self.turned
        yaw, roll = (sum(self.turns[f"{name}_{kind}"] for name in BACK) for kind in ("yaw", "roll"))
        self.angles = hips + np.stack([yaw, 0 * yaw, roll], 1)
        self.turned = Rotation.from_euler("ZYX", self.angles).as_matrix()
        # The kit takes the trunk for one stiff piece. Here it bends in the middle of the back.
        middle = self.at[BACK[1]] - self.at[NAMES.trunk]
        out = super().neck(at + (turned - self.turned) @ middle)
        self.angles, self.turned = hips, turned
        for name, down in self.c["head"]["carried"].items():
            out[f"{name}_pitch"] = out[f"{name}_pitch"] + np.deg2rad(down)
        return out


def _foot(made, weights, bones):
    """The skin and the claws of the left foot, each place with the bone that moves it most."""
    places = np.vstack([made[name][0] for name in ("hide", "claws")])
    table = np.vstack([weights[name] for name in ("hide", "claws")])
    left = places[:, 1] > 0
    return biped.underfoot(places[left], table[left], bones, HIND)


def prepared(model, bones, made, weights, c=WALK):
    """The walk before its first step. made holds the meshes of the finished animal in meters."""
    return Walk(model, bones, NAMES, c, _foot(made, weights, bones), SOLE)


def _lying(walked, c):
    """A pose at rest on the seat and on both feet down to the heels. There the body has its place, so only the legs have to
    be found. c is what Walk.still() wants, without weight and push."""
    turns, goals = {joint: np.deg2rad(x) for joint, x in c["turns"].items()}, {}
    for sign, side in SIDES:
        ahead, out, turned, lean = c["feet"][f"{side}_hind"]
        # The toes lie flat, and the weight presses the pad behind them flat. In a foot that lies so low the roots of the
        # outer toes come down a little farther than that of the middle one, so it lies higher than in the sculpture.
        turns |= {f"{side}_{toe}_bend": np.deg2rad(-lean) for toe, _ in TOES.values()}
        body, axes = f"{side}_{HIND.toes}", rig.turn("z", sign * turned)
        place = walked.at[body] + (ahead, sign * out, 0.012)
        ways = [(body, axis, axes @ axis, walk.ASKEW) for axis in np.eye(3)[:2]]
        goals[side] = [f"{side}_{joint}" for joint in HIND.joints], [(body, (0, 0, 0), place, 1)], ways
    at = walked.at[NAMES.trunk] - (0, 0, c["lower"])
    return walk.stand(walked.model, rig.pose(walked.model, turns, at, rig.turn("y", c["pitch"])), goals)


def stills(walked):
    """The poses at rest by their names."""
    out = {}
    for name, pose in MOVES.items():
        if isinstance(pose, dict) and "feet" in pose:
            turns = _both({"thigh_spread": 0, "thigh_turn": 3, "foot_turn": 0}) | pose["turns"]
            out[name] = (walked.still if "weight" in pose else lambda c: _lying(walked, c))(pose | {"turns": turns})
    return out
