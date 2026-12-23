"""The adult's numbers, and the skeleton they add up to: where every joint lies in the rest pose.

adult.json holds each measurement with its source. This module only does the geometry. Lengths are millimetres.
"""

import json
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "adult.json").read_text())


def number(part, name):
    """One value from adult.json, as a float, an array or a dictionary."""
    value = SPEC[part][name]["value"]
    return np.array(value, float) if isinstance(value, list) else value


def way(degrees, outward=0.0):
    """A unit vector in the animal's side view: 0 points forward, 90 up, 180 back. outward turns it to the left."""
    a, b = np.deg2rad(degrees), np.deg2rad(outward)
    return np.array([np.cos(a) * np.cos(b), np.sin(b), np.sin(a) * np.cos(b)])


def along(a, b):
    v = np.asarray(b, float) - np.asarray(a, float)
    return v / np.linalg.norm(v)


class Spine:
    """The line through the middle of the vertebrae, by its length from above the hips: forward positive, back negative."""

    def __init__(self):
        self.joints = {part: number("spine", part) for part in ("neck", "trunk", "sacrum", "tail")}
        rows = [self.joints["neck"][::-1], self.joints["trunk"][1:], self.joints["sacrum"][1:], self.joints["tail"][1:]]
        points = np.vstack(rows)[::-1]
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
        fine = np.arange(0, length[-1] + 0.5, 0.5)
        path = CubicSpline(length, points)(fine)
        self.u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        self.u -= np.interp(0, path[:, 0], self.u)
        self.path = path
        step = np.gradient(path, axis=0)
        self.slope = np.rad2deg(np.arctan2(step[:, 1], step[:, 0]))
        self.head, self.tail_tip = self.u[-1], self.u[0]
        self.neck_base, self.tail_base = (self.at(self.joints[k][0, 0]) for k in ("neck", "tail"))

    def at(self, x):
        """How far along the spine a place x ahead of the hips lies."""
        return np.interp(x, self.path[:, 0], self.u)

    def __call__(self, u, up=0.0, out=0.0):
        """Places along the spine, shifted up at right angles to it and out to the left."""
        u, up, out = np.broadcast_arrays(np.asarray(u, float), np.asarray(up, float), np.asarray(out, float))
        x, z, a = (np.interp(u, self.u, c) for c in (*self.path.T, np.deg2rad(self.slope)))
        past = u - np.clip(u, self.u[0], self.u[-1])  # Beyond either end the line runs straight on.
        return np.stack([x + past * np.cos(a) - up * np.sin(a), out, z + past * np.sin(a) + up * np.cos(a)], -1)

    def angle(self, u):
        return np.interp(u, self.u, self.slope)


class Frame:
    """A place with its own axes: forward, left and up, as rows."""

    def __init__(self, origin, axes):
        self.origin, self.axes = np.asarray(origin, float), np.asarray(axes, float)

    def __call__(self, points):
        """From the frame's own coordinates to the animal's."""
        return self.origin + np.asarray(points, float) @ self.axes

    def local(self, points):
        return (np.asarray(points, float) - self.origin) @ self.axes.T


def pitched(origin, degrees):
    a = np.deg2rad(degrees)
    return Frame(origin, [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


SPINE = Spine()
PELVIS = pitched((0, 0, number("leg", "hip_height")), 0.0)


def _head():
    """The skull's own frame: origin at the jaw joint, x along the tooth row, z up."""
    condyle = number("head", "condyle")
    frame = pitched((0, 0, 0), number("head", "pitch"))
    return Frame(SPINE(SPINE.head) - frame([condyle[0], 0, condyle[1]]), frame.axes)


HEAD = _head()


def _leg():
    hip = np.array([0.0, number("leg", "hip_half_width"), number("leg", "hip_height")])
    knee = hip + number("leg", "hip_to_knee") * way(-number("leg", "femur_below_level"), number("leg", "femur_outward"))
    foot = number("leg", "ankle_to_toes") * way(
        -90 + number("leg", "metatarsus_from_upright"), -number("leg", "metatarsus_inward")
    )
    # The shank leans back as far as it must for the toes to reach the ground.
    drop = knee[2] + foot[2] - number("leg", "toe_base_height")
    inward = number("leg", "shank_inward")
    length = number("leg", "knee_to_ankle") * np.cos(np.deg2rad(inward))
    ankle = knee + number("leg", "knee_to_ankle") * way(180 + np.rad2deg(np.arcsin(drop / length)), -inward)
    return {"hip": hip, "knee": knee, "ankle": ankle, "toes": ankle + foot}


def _arm():
    shoulder = number("arm", "shoulder")
    blade = 180 - number("arm", "scapula_above_level")
    upper = blade + number("arm", "shoulder_inside")
    lower = upper - 180 - number("arm", "elbow_inside")
    hand = lower + 180 + number("arm", "wrist_inside")
    elbow = shoulder + number("arm", "humerus") * way(upper, number("arm", "elbow_outward"))
    wrist = elbow + number("arm", "radius") * way(lower, -number("arm", "wrist_inward"))
    return {"shoulder": shoulder, "elbow": elbow, "wrist": wrist}, {
        "blade": blade,
        "upper": upper,
        "lower": lower,
        "hand": hand,
    }


JOINTS = _leg()
_joints, ANGLES = _arm()
JOINTS |= _joints
JOINTS |= {"head": SPINE(SPINE.head), "jaw": HEAD([0, 0, 0]), "snout": HEAD([211.4, 0, 10]),
           "neck_base": SPINE(SPINE.neck_base), "tail_base": SPINE(SPINE.tail_base), "tail_tip": SPINE(SPINE.tail_tip)}  # fmt: skip


class Segment:
    """A limb segment with places given as a share of its length, forward of its axis and out from it."""

    def __init__(self, a, b, forward=(1, 0, 0)):
        self.a, self.b = np.asarray(a, float), np.asarray(b, float)
        self.axis = along(self.a, self.b)
        self.length = np.linalg.norm(self.b - self.a)
        out = np.cross(self.axis, forward)
        self.out = out / np.linalg.norm(out) * np.sign(out[1])
        front = np.cross(self.out, self.axis)
        self.front = front * np.sign(front @ np.asarray(forward, float))

    def __call__(self, t, front=0.0, out=0.0):
        t, front, out = (np.asarray(c, float)[..., None] for c in np.broadcast_arrays(t, front, out))
        return self.a + t * self.length * self.axis + front * self.front + out * self.out

    def share(self, points):
        """How far along the segment places lie, as a share of its length."""
        return (np.asarray(points, float) - self.a) @ self.axis / self.length


THIGH = Segment(JOINTS["hip"], JOINTS["knee"])
SHANK = Segment(JOINTS["knee"], JOINTS["ankle"])
FOOT = Segment(JOINTS["ankle"], JOINTS["toes"])
#: In the arm, front is the side of the first finger. With the arm folded it faces up.
UPPER_ARM = Segment(JOINTS["shoulder"], JOINTS["elbow"], forward=(0, 0, 1))
FOREARM = Segment(JOINTS["elbow"], JOINTS["wrist"], forward=(0, 0, 1))


def _toes():
    """For toes 1 to 4: every joint from the base to the root of the claw, then the tip of the claw's bone."""
    out = {}
    for toe, yaw in enumerate(np.deg2rad(number("foot", "yaws")), 1):
        up, side, front = number("foot", f"base_{toe}") if toe != 3 else (0.0, 0.0, 0.0)
        places = [JOINTS["toes"] - up * FOOT.axis + side * FOOT.out + front * FOOT.front]
        for length, slope in zip(number("foot", f"toe_{toe}"), number("foot", f"slopes_{toe}")):
            flat = way(slope)
            places.append(places[-1] + length * np.array([flat[0] * np.cos(yaw), flat[0] * np.sin(yaw), flat[2]]))
        out[toe] = np.array(places)
    return out


TOES = _toes()


class Hand:
    """The hand's own axes: along the second metacarpal, to the thumb's side, and in toward the palm."""

    def __init__(self):
        self.origin = JOINTS["wrist"]
        self.along = way(ANGLES["hand"], 0)
        self.front = way(ANGLES["hand"] + 90)
        self.palm = np.array([0.0, -1.0, 0.0])

    def __call__(self, points):
        """From along, front and palm to the animal's axes."""
        return self.origin + np.asarray(points, float) @ np.array([self.along, self.front, self.palm])


HAND = Hand()

#: Where each metacarpal begins at the wrist and ends at its knuckle, toward the thumb and toward the palm.
_KNUCKLES = {1: ((4.0, 7.5, 2.0), (11.0, 3.0)), 2: ((0.0, 0.0, 0.0), (0.0, 0.0)), 3: ((4.0, -8.5, 1.0), (-9.5, 2.0))}


def _fingers():
    """For fingers 1 to 3: wrist end of the metacarpal, every joint, and the tip of the claw's bone, in the hand's axes."""
    out = {}
    for (finger, (start, end)), length in zip(_KNUCKLES.items(), number("arm", "metacarpals")):
        places = [np.array(start), np.array([length, *end])]
        aside = np.deg2rad({1: number("hand", "thumb_apart"), 2: 1.0, 3: -1.0}[finger])
        for bone, curl in zip(number("arm", f"finger_{finger}"), np.deg2rad(number("hand", f"curl_{finger}"))):
            step = [np.cos(curl) * np.cos(aside), np.cos(curl) * np.sin(aside), np.sin(curl)]
            places.append(places[-1] + bone * np.array(step))
        out[finger] = np.array(places)
    return out


FINGERS = _fingers()

if __name__ == "__main__":
    for name, place in JOINTS.items():
        print(f"{name:10s}", np.round(place, 1))
    print({k: round(float(v), 1) for k, v in ANGLES.items()}, "neck", round(SPINE.head - SPINE.neck_base, 1))
    for name, rows in (("toe", TOES), ("finger", {k: HAND(v) for k, v in FINGERS.items()})):
        for k, places in rows.items():
            print(name, k, " ".join(str(tuple(np.round(p, 1).tolist())) for p in places))
