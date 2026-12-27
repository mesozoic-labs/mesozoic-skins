"""The walk of the adult and the poses in which it rests: what walk.py of the kit wants to know, and what it leaves out.

The kit knows no back that bends and only one course for all pieces of a neck. Here a wave runs through the back from
the hips to the shoulders, and the plates sway against each other by a few degrees. The neck takes back what the body
does, so that the head stays calm. Once in the loop the head looks aside, rests there and turns back.

The numbers are in the section "movement" of adult.json. How a stegosaur moved is estimated at best.
"""

from dataclasses import replace

import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from adult import SPEC
from rigging import FORE_LEG, HIND_LEG
from sculptkit import rig, walk
from sculptkit.surface import ease

WALK = SPEC["movement"]["walk"]
#: How far the whole walk goes, in meters.
WAY = WALK["stride"] * WALK["strides"]
#: What it costs to change the speed of the joints of a leg in the air. Thigh and upper arm are the heaviest.
EFFORT = (2, 2, 2, 1, 0.7, 1, 0.6)
NAMES = walk.Names(
    legs={
        kind: walk.Leg(bones, (*(f"{bones[0]}_{way}" for way in ("swing", "spread", "turn")), *lower), EFFORT)
        for kind, bones, lower in (
            ("hind", HIND_LEG, ("hind_lower_knee", "pes_ankle", "pes_tilt")),
            ("fore", FORE_LEG, ("fore_lower_elbow", "manus_wrist", "manus_tilt")),
        )
    },
    neck=tuple(f"cervicals_{i}" for i in range(1, 7)),
    tail=tuple(f"caudals_{i}" for i in range(1, 15)),
    head="skull",
    blade="scapula_swing",
)
BACK = tuple(f"back_{i}" for i in range(1, 6))
#: Where the left foot and the left hand of the sculpture stand: the lower and the upper corner of a box round each.
#: What lies below SOLE there can touch the ground.
BOX, SOLE = {"hind": ((-0.5, 0, -1), (0.6, 1, 0.30)), "fore": ((0.8, 0, -1), (1.7, 1, 0.28))}, 0.08
#: The hands carry a share of the weight between these.
HANDS = 0.15, 0.45
FULL = 2 * np.pi


class Walk(walk.Walk):
    """The walk of the kit with a back that bends and a neck whose pieces do not all turn alike."""

    def upper(self):
        super().upper()
        self.bend_back()
        self.hold_tail()

    def bend_back(self):
        """The turns of the back. Hips and shoulders turn to the side and roll with the legs that they carry, the
        shoulders later than the hips. Every place between them is a little later than the one behind it."""
        (yaw, when), (roll, lag) = self.c["body"]["yaw"], self.c["body"]["roll"]
        c, lively = self.c["back"], self.lively
        far = np.linspace(0, 1, len(BACK) + 1)
        for way, (most, at), (most_ahead, at_ahead) in (
            ("yaw", (yaw, when), c["yaw"]),
            ("roll", (roll, lag), c["roll"]),
        ):
            turned = [
                -np.deg2rad(most + share * (most_ahead - most))
                * lively
                * np.cos(FULL * (self.t - at - share * (at_ahead - at)))
                for share in far
            ]
            self.turns |= {f"{name}_{way}": b - a for name, a, b in zip(BACK, turned, turned[1:])}

    def hold_tail(self):
        """The first pieces of the tail take back what the trunk pitches, by the share that adult.json gives in holds.
        So the rest of this long and heavy beam stays level while the hips go up and down."""
        share, pieces, late = self.c["tail"]["holds"]
        part = ease(np.arange(1, pieces + 1) / (pieces + 1)) * (1 - ease(np.arange(pieces) / pieces))
        pitch = self.angles[:, 1] - self.angles[:, 1].mean()
        for name, own in zip(self.names.tail, part / part.sum()):
            self.turns[f"{name}_pitch"] = self.turns[f"{name}_pitch"] - share * own * self.late(pitch, late)

    def _shoulders(self, at):
        """Where the root of the neck is while the trunk goes through these places, and how it is turned in radians:
        to the side, down and over."""
        names, first = [*(f"{name}_{way}" for name in BACK for way in ("yaw", "roll"))], self.names.neck[0]
        place, turned = np.empty((len(at), 3)), np.empty((len(at), 3, 3))
        root, last = self.model.body(first).id, self.model.body(BACK[-1]).id
        for i, there in enumerate(at):
            self.data.qpos[:] = rig.pose(self.model, {n: self.turns[n][i] for n in names}, there, self.turned[i])
            mujoco.mj_kinematics(self.model, self.data)
            place[i], turned[i] = self.data.xpos[root], self.data.xmat[last].reshape(3, 3)
        return place, Rotation.from_matrix(turned).as_euler("ZYX")

    def neck(self, at):
        """The turns of neck and head while the trunk goes through these places.

        The further out a piece of the neck, the less it turns with the shoulders. The whole neck swings against a part
        of the way that the shoulders go aside and up. So the head moves less than the body, but it is never fixed: it
        is lowest while one hand stands alone, as in walking hoofed animals. The skull begins to look aside, the neck
        follows from the front to the rear, and both come back the same way.
        """
        c, pieces, loop = self.c["head"], [*self.names.neck, self.names.head], self.t / self.c["strides"]
        place, turned = self._shoulders(np.asarray(at))
        turned, way = turned - turned.mean(0), (place - place.mean(0))[:, 1:]
        joints = np.array([self.at[name] for name in pieces])
        reach = np.linalg.norm(joints[-1] - joints[0])
        aside, up = (way * c["steady"] / reach).T
        beat = 2 * FULL * (self.t - self.order["left_fore"] - c["nod"][1])
        nod = np.cos(beat) + 0.4 * np.cos(FULL * loop + 2)
        nod = np.deg2rad(c["nod"][0]) * (nod - nod.mean())
        most, lifts, *times = c["look"]

        def look(late):
            begins, there, leaves, back = times
            t = (loop - late) % 1
            return ease((t - begins) / (there - begins)) * (1 - ease((t - leaves) / (back - leaves)))

        #: How much each piece takes part: in the turns that are taken back, in the swing of the neck, and in the look.
        far = np.arange(1, 8) / 7
        swing, looks = np.array((0.3, 0.6, 0.85, 1, 1, 0.85, 0.15)), np.array((0.05, 0.13, 0.24, 0.36, 0.5, 0.68, 1))
        out, last = {}, turned.T[:2]
        for name, share, bend, part, low in zip(pieces, far, swing, looks, np.cumsum(c["carried"]), strict=True):
            seen = part * look(c["follows"] * (1 - share))
            yaw, pitch = ((1 - share) * self.late(x, c["late"] * share) for x in turned.T[:2])
            now = np.stack([
                yaw - bend * self.late(aside, c["late"]) + np.deg2rad(most) * seen,
                pitch
                + bend * (self.late(up, c["late"]) + nod)
                + 0.35 * share * nod
                + np.deg2rad(low - lifts * seen),
            ])  # fmt: skip
            for kind, x in zip(("yaw", "pitch"), now - last, strict=True):
                out[f"{name}_{kind}"] = x
            last = now
        # The neck has no joints that roll. The skull takes back what the shoulders roll, a little late.
        out[f"{pieces[-1]}_roll"] = -0.8 * self.late(turned[:, 2], 2 * c["late"])
        return out


def walking(model, bones, made, say=print):
    """One pose for each frame of the walk. made holds the meshes of the finished animal in meters."""
    v = np.vstack([made["hide"][0], made["hooves"][0]])
    soles = {kind: v[((v > low) & (v < high)).all(1)] for kind, (low, high) in BOX.items()}
    return Walk(model, bones, NAMES, WALK, soles, SOLE)(HANDS, say=say)


def still(model, bones, name):
    """A pose at rest by its name in the section "movement". moves tells how far the body stands ahead of its place in
    the sculpture and to the left of it, in meters."""
    c = SPEC["movement"][name]
    aside, down = (sum(c["turns"].get(f"{piece}_{way}", 0) for piece in NAMES.neck) for way in ("yaw", "pitch"))
    most_aside, most_up = SPEC["movement"]["neck_rule"]
    if abs(aside) / most_aside - down / most_up > 1.001:
        raise SystemExit(
            f"In the pose {name} the neck goes too far up and to one side at once: see neck_rule in adult.json"
        )
    trunk = replace(bones["trunk"], at=tuple(np.add(bones["trunk"].at, (*c.get("moves", (0, 0)), 0))))
    return walk.still(model, bones | {"trunk": trunk}, NAMES, c)
