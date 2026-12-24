"""How it swims: mantle first, with slow strokes of both fins, while arms and web trail behind like a pleated cape.

Nobody has seen this animal move. The strokes are timed on small living finned octopuses and slowed down for its size,
all of it under "movement" in adult.json. A loop is two strokes long, because the arms are slower than the fins and no
two strokes are quite alike.
"""

import mujoco
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

import adult
import fins
import rigging
import skeleton
from sculptkit import rig
from sculptkit.surface import step

STROKES = 2
#: No two arms move alike: how much later than the others each one answers, as a share of a stroke, how far it moves
#: compared with them, and where in the loop its own slow drift begins, outward and to the side. Neighbors are never far
#: apart, because the web ties them together.
OWN = {
    "left_1": (0.00, 1.05, 0.05, 0.40), "left_2": (0.03, 0.90, 0.17, 0.55), "left_3": (0.06, 1.10, 0.30, 0.66),
    "left_4": (0.04, 1.00, 0.43, 0.83), "right_4": (0.01, 1.10, 0.56, 0.95), "right_3": (-0.03, 0.85, 0.69, 0.06),
    "right_2": (-0.05, 1.10, 0.79, 0.17), "right_1": (-0.02, 0.95, 0.93, 0.31),
}  # fmt: skip
#: The tips of two arms curl and uncurl once in a loop: the middle of it and how long it takes, as shares of the loop,
#: and how far the last sections turn, in degrees. Outward is below zero, as it is in their joints.
CURLS = {
    "left_3": (0.34, 0.66, {"4d": 42, "4c": 32, "4b": 14}),
    "right_3": (0.84, 0.58, {"4d": -34, "4c": -26, "4b": -12}),
}
#: The head swings a little less than the body, by this share.
HEAD = 0.7
#: Cameras that follow it: one sees all of it from its left, the other looks from behind and below into the open end of
#: the web.
CAMERAS = (
    'name="beside" mode="track" pos="-1.6 9.7 -0.9" xyaxes="-1 0 0 0 0 1" fovy="38"',
    'name="crown" mode="track" pos="-9.72 4.18 -3.23" xyaxes="-0.53 -0.848 0 -0.234 0.146 0.961" fovy="38"',
)
UP, LEFT = skeleton.UP, skeleton.LEFT


class Cycle:
    """A curve that closes after one stroke and has no corners: the first few harmonics of a line through some of its
    moments."""

    def __init__(self, moments, values, harmonics=7):
        moments, values = np.asarray(moments, float), np.asarray(values, float)
        line = PchipInterpolator(np.concatenate([moments - 1, moments, moments + 1]), np.tile(values, 3))
        many = np.arange(harmonics + 1)
        self.order = 2j * np.pi * many
        size = np.fft.rfft(line(np.arange(512) / 512))[: harmonics + 1] / 256
        size[0] /= 2
        self.size = size * np.exp(-0.7 * (many / harmonics) ** 2)

    def __call__(self, phase, slope=0):
        """Its value at a phase, or its slope (1), or the area below it, not counting its mean (-1)."""
        order, size = (table[0 if slope >= 0 else 1 :] for table in (self.order, self.size))
        return (size * order**slope * np.exp(np.multiply.outer(phase, order))).real.sum(-1)


def _number(name):
    return adult.value("movement", name)


def _table(name):
    return Cycle(*_number(name).T)


def _wave(way, times, start):
    """A swing that closes with the loop."""
    return np.cos(2 * np.pi * (times * way - start))


def clock(count=None):
    """The moments of one loop in seconds, one for every pose."""
    long = STROKES * _number("stroke")
    count = count or round(long * rig.FPS)
    return np.arange(count) * long / count


class Moment:
    """What all parts of the animal have in common at some moments: the way through the loop from 0 to 1, how far the
    stroke is, and how the body answers the fins."""

    def __init__(self, t):
        self.way = np.asarray(t, float) / (STROKES * _number("stroke"))
        # One stroke takes a little longer than the other.
        self.phase = STROKES * self.way + 0.012 * _wave(self.way, 1, 0.3)
        self.heave, self.swing, raised = _table("heave"), _table("body_swing"), _table("elevation")
        # Its weight makes it answer late: it is highest and most nose-up while the fins press it down hardest.
        self.height = self.heave(self.phase)
        self.nose = self.swing(self.phase)
        self.yaw, self.roll = (_number("waver") * _wave(self.way, 1, start) for start in (0.62, 0.15))
        # Both halves of a stroke push it forward.
        ring = np.arange(64) / 64
        push = Cycle(ring, np.abs(raised(ring - _number("push_late"), 1)), 4)
        most = np.ptp(push(ring)) / 2
        self.faster = lambda phase: (push(phase) - push.size[0].real) / most
        surge = _number("surge") * push(self.phase, -1) / most
        self.forward = _number("speed") * _number("stroke") * (STROKES * self.way + surge)


def _fin(now, side):
    """The joints of one fin in degrees. From the root to the tip and from the front edge to the rear edge every part
    follows the one before it."""
    # The two fins beat together, but nothing alive is a mirror image.
    name, phase = "left" if side > 0 else "right", now.phase + 0.004 * side * _wave(now.way, 1, 0.15)
    size = 1 + 0.02 * _wave(now.way, 1, 0.45 + 0.08 * side)
    raised, pitch, late = _table("elevation"), _table("pitch"), _number("tip_late")
    at = fins.raised(side, rigging.FIN)
    at[0] = rigging.FIN[0, 0], side * rigging.FIN[0, 1], adult.mm("fin", "root_height")
    rest = np.degrees(np.arctan2(np.diff(at[:, 2]), np.abs(np.diff(at[:, 1]))))
    # The water holds the soft tip back a little more than the wave alone.
    speed = raised(phase - late, 1) / np.abs(raised(np.arange(64) / 64, 1)).max()
    root, middle, tip = (size * raised(phase - x * late) for x in (0, 0.3, 1))
    tip = tip - _number("tip_bend") * speed
    out = {f"{name}_flap": root - rest[0]}
    out[f"{name}_fin_middle_flap"] = middle - rest[1] - (root - rest[0])
    out[f"{name}_fin_outer_flap"] = tip - rest[2] - (middle - rest[1])
    # A positive turn lowers the front edge.
    for joint, share, x in (("pitch", 0.62, 0), ("fin_middle_twist", 0.2, 0.3), ("fin_outer_twist", 0.18, 1)):
        out[f"{name}_{joint}"] = -size * share * pitch(phase - x * late)
    for part, front, x in (("middle", 0.82, 0.3), ("outer", 1, 1)):
        rear = _number("rear_bend") * pitch(phase - x * late - _number("rear_late"))
        out[f"{name}_fin_{part}_rear_lift"] = size * (front * pitch(phase - x * late) - rear)
    return out


def _moved(now, name, share, reach):
    """How far places of an arm, at these shares of its length, have moved from where they are sculpted, in meters. The
    mouth lies reach meters ahead of the center of mass, around which the body swings."""
    arm, (late, size, outward, aside) = skeleton.arms()[name], OWN[name]
    out, side = (arm.at(share * arm.length, what) for what in ("out", "side"))
    way, phase = now.way[:, None], now.phase[:, None] - late * share

    def mouth(phase):
        return now.heave(phase) + np.radians(now.swing(phase)) * reach

    # The head carries the first part of the arm along. What it does runs on toward the tip as a slow wave.
    carried = mouth(now.phase)[:, None] - np.radians(HEAD * now.nose)[:, None] * share * arm.length / 1000
    most = np.abs(mouth(np.arange(64) / 64)).max()
    height = most * (1 - share) + size * _number("arm_wave") * share
    wave = height * mouth(phase - _number("arm_wave_late") * share) / most
    rise = carried + step(share, 0.0, 0.5) * (wave - carried)
    # The whole cape sways from side to side, once in a loop.
    sway = _number("sway") * share**1.5 * _wave(way - 0.2 * share, 1, 0.2)
    # Its open end closes when the animal speeds up. Each arm also drifts a little on its own.
    own = _number("drift") * size * share**2
    breath = -_number("web_breath") * step(share, 0.25, 0.95) * now.faster(phase - 0.12 * share)
    breath += own * (0.7 * _wave(way - 0.25 * share, 1, outward) + 0.4 * _wave(way - 0.2 * share, 2, 2.3 * outward))
    along = own * (0.7 * _wave(way - 0.25 * share, 1, aside) + 0.4 * _wave(way - 0.2 * share, 3, 1.7 * aside))
    return rise[..., None] * UP + sway[..., None] * LEFT + breath[..., None] * out + along[..., None] * side


def _arm(now, name, reach):
    """The joints of one arm in degrees."""
    arm, share = skeleton.arms()[name], np.append([start for start, *_ in rigging.SECTIONS.values()], 1.0)
    # How far each section turns to lie along its new way, as a vector along the axis of the turn.
    ahead = np.diff(arm.at(share * arm.length), axis=0) / 1000
    long = np.linalg.norm(ahead, axis=1)[:, None]
    turn = np.cross(ahead / long, np.diff(_moved(now, name, share, reach), axis=1) / long)
    # A joint adds what the head or the section before it has not turned yet.
    head = -np.radians(HEAD * now.nose)[:, None, None] * LEFT
    turn = np.degrees(np.diff(np.concatenate([head, turn], 1), axis=1))
    joints = {}
    for i, section in enumerate(rigging.SECTIONS):
        for way, axis in (("lateral", "side"), ("vertical", "out")):
            joints[rigging.joint(name, section, way)] = turn[:, i] @ arm.at(share[i] * arm.length, axis)
    if name in CURLS:
        middle, lasts, angles = CURLS[name]
        for i, (section, angle) in enumerate(angles.items()):
            # The very tip goes first.
            gap = np.mod(now.way - middle - 0.02 * i + 0.5, 1) - 0.5
            curl = angle * np.cos(np.pi * np.clip(gap / lasts, -0.5, 0.5)) ** 4
            joints[rigging.joint(name, section, "lateral")] += curl
    return joints


def _rim(now):
    """The rim of the web in degrees: it billows between the arms, later than they move and everywhere at another
    time."""
    out, names = {}, list(skeleton.arms())
    for k, name in enumerate(names):
        lift = 0.7 * now.faster(now.phase - 0.22 - 0.02 * k)
        lift += 0.55 * _wave(now.way, 2, 0.37 * k) + 0.35 * _wave(now.way, 3, 0.21 * k)
        for owner, way in ((name, "next"), (names[(k + 1) % 8], "last")):
            out[rigging.flap(owner, way, "_lift")] = _number("rim") * lift
    return out


def turns(now, reach):
    """Every joint in degrees at some moments. reach is how far the mouth lies ahead of the center of mass, in
    meters."""
    slow = _wave(now.way, round(STROKES * _number("stroke") / _number("breath")), 0.1)
    out = {
        "head_lift": (1 - HEAD) * now.nose, "head_swing": 0.5 * _wave(now.way, 1, 0.35),
        # The soft end lags behind the swing of the body and gives way a little with every breath.
        "mantle_end_lift": 0.35 * now.swing(now.phase - 0.12) + 0.5 * slow,
        "mantle_end_swing": 0.8 * _wave(now.way, 1, 0.6),
        "funnel_lift": 1.5 * slow + 0.4 * _wave(now.way, 1, 0.8) - 0.5, "funnel_swing": 1.5 * _wave(now.way, 1, 0.25),
    }  # fmt: skip
    out |= _fin(now, 1) | _fin(now, -1) | _rim(now)
    for name in rigging.NAMES:
        out |= _arm(now, name, reach)
    return out


def motion(model, t=None):
    """One loop of swimming: a row of joint positions for every moment. One more would be the first again, a loop's way
    ahead."""
    now = Moment(clock() if t is None else t)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    # The body swings around its center of mass.
    middle = data.subtree_com[1] * (1, 0, 1)
    joints = turns(now, skeleton.MOUTH[0] / 1000 - middle[0])
    out = []
    for i, (nose, yaw, roll) in enumerate(zip(now.nose, now.yaw, now.roll)):
        turned = rig.turn("z", yaw) @ rig.turn("y", -_number("body_pitch") - nose) @ rig.turn("x", roll)
        at = np.array([now.forward[i], 0, now.height[i]]) + middle - turned @ middle
        out.append(rig.pose(model, {name: np.radians(angle[i]) for name, angle in joints.items()}, at, turned))
    return np.array(out)


def umbrella(share=1.0):
    """The joints in degrees when the web stands open like an umbrella, or a share of the way there from the sculpted
    pose. The fins stay spread as they are sculpted, and the free arm tips keep their hooks: living ones hook them
    outward in this pose."""
    lean = adult.curve(_number("umbrella"))
    starts = np.append([start for start, *_ in rigging.SECTIONS.values()], 1.0)
    out = {}
    for name, arm in skeleton.arms().items():
        # In the pose the arms do not quite spread evenly round the body. Here they do.
        turn = np.radians(adult.SPEC["pose"]["arms"][name]["angle"][0][1])
        away, held = np.cos(turn) * LEFT + np.sin(turn) * UP, np.eye(3)
        points = arm.at(starts * arm.length)
        for i, (section, (start, outward, inward, aside)) in enumerate(rigging.SECTIONS.items()):
            if start >= adult.value("web", "attached") - 0.02:
                break
            side, back = (arm.at(start * arm.length, what) for what in ("side", "out"))
            now = points[i + 1] - points[i]
            now /= np.linalg.norm(now)
            angle = np.radians(lean(np.linspace(start, starts[i + 1], 9)).mean())
            goal = share * (np.sin(angle) * away - np.cos(angle) * np.array([1.0, 0, 0])) + (1 - share) * now
            # Seen from the arm: a turn about its back and then one about its side, until the section points there.
            frame = np.stack([side, back, np.cross(side, back)])
            (a, b, c), (x, y, z) = frame @ now, frame @ held.T @ (goal / np.linalg.norm(goal))
            second = np.arcsin(np.clip(x / np.hypot(a, c), -1, 1)) - np.arctan2(a, c)
            second = np.clip(second, *np.radians([1 - aside, aside - 1]))
            first = np.arctan2(z, y) - np.arctan2(c * np.cos(second) - a * np.sin(second), b)
            first = np.clip(np.mod(first + np.pi, 2 * np.pi) - np.pi, *np.radians([1 - outward, inward - 1]))
            for turned in (first * side, second * back):
                held = held @ Rotation.from_rotvec(turned).as_matrix()
            out[rigging.joint(name, section, "lateral")] = np.degrees(first)
            out[rigging.joint(name, section, "vertical")] = np.degrees(second)
    return out


def stills(model):
    """The named poses of the display model, both with the nose up as it swims: gliding, as it is sculpted, and with the
    web open."""
    turned = rig.turn("y", -_number("body_pitch"))
    poses = {"gliding": {}, "umbrella": umbrella()}
    return [
        (name, rig.pose(model, {joint: np.radians(angle) for joint, angle in pose.items()}, turned=turned))
        for name, pose in poses.items()
    ]
