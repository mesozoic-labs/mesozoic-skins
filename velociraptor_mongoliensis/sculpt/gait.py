"""How the animal moves: the loop of its walk, a standing pose and the open wings.

Nobody has seen it walk. Timing, stride and the poses of the leg follow living ground birds, the narrow track follows
the footprints of its relatives: see movement in adult.json. The rest is worked out here from the ground up. The skin
of the sole decides where a foot stands and how it rolls off its toes, the hips move so that the ground pushes inside
the toes that touch it, and head, tail and wings follow the hips.

Places are in meters, angles in degrees and times in strides, each counted from the landing of the left foot.
"""

import mujoco
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from adult import FOOT, SPEC, TOES, number
from sculptkit import rig
from skeleton import TOE_BONES

GRAVITY = 9.81
CARRY = (3, 4)  # Only these toes stand on the ground.
LEG = ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle", "ankle_roll")
NECK = [f"{part}_{way}" for part in ("neck", "neck_2", "neck_3") for way in ("pitch", "yaw")]
NECK += ["head_pitch", "head_yaw", "head_roll"]
PAIRED = ("shoulder", "elbow", "wrist", "thumb", "fingers")


def _movement(name):
    return number("movement", name)


def _waves(rows, t):
    """A sum of waves that fit into the loop: how often each of them comes in it, its size and where in the wave its
    peak lies, from 0 to 1. One that comes 0 times is a constant."""
    return sum(size * np.cos(2 * np.pi * (often * t / _movement("strides") - peak)) for often, size, peak in rows)


def _ease(x):
    """From 0 to 1 while x goes from 0 to 1, starting and ending gently."""
    x = np.clip(x, 0, 1)
    return x**3 * (10 - 15 * x + 6 * x * x)


def _looks(t):
    """How far the looks aside turn each joint, as {joint: degrees}.

    Every joint starts at its own time and takes its own time to turn. So a look begins with the head and runs down the
    neck into trunk and tail.
    """
    out = {}
    for look in SPEC["movement"]["looks"]["value"]:
        for joint, (size, late, ease) in look["turns"].items():
            begun = _ease((t - look["from"] - late) / ease)
            over = _ease((t - look["to"] - late) / (ease * look["back"]))
            out[joint] = out.get(joint, 0.0) + size * begun * (1 - over)
    return out


def _turned(p, degrees):
    """Places turned about the axis that points left. Positive angles take what lies ahead down."""
    a = np.deg2rad(degrees)
    x, z = p[..., 0], p[..., 2]
    return np.stack([x * np.cos(a) + z * np.sin(a), p[..., 1], z * np.cos(a) - x * np.sin(a)], -1)


def _radians(turns):
    return {name: np.deg2rad(angle) for name, angle in turns.items()}


def _with_quills(turns):
    """The feathers of the forearm open half as far as the wrist, or the wing would tear into two fans."""
    return turns | {f"{side}_{name}": turns[f"{side}_wrist"] / 2 for side in "lr" for name in ("quills", "quills_2")}


def sole(form, weights, bones):
    """What Foot() needs: the skin low on the left foot with the claws that carry it, in meters, and its weights."""
    low = (form["hide_part"] == "l_foot") & (form["hide_v"][:, 2] < 45)
    claws = weights["claws"][:, [list(bones).index(f"l_{TOE_BONES[toe][-1][0]}") for toe in CARRY]].any(1)
    places = np.vstack([form["hide_v"][low], form["claws_v"][claws]]) / 1000
    return places, np.vstack([weights["hide"][low], weights["claws"][claws]]).astype(float), list(bones)


class Foot:
    """The left foot while it stands, in the plane of its walk.

    Its places count from the print, which is where the foot would lie in the rest pose, and follow the middle between
    the joints that carry the two toes. Its angles are turns from the rest pose in the world, positive with the toes
    down: one for the foot and three for the parts of each toe.
    """

    def __init__(self, places, weights, bones):
        self.joints = {t: np.array([TOES[t][i] for _, i in TOE_BONES[t]] + [TOES[t][-1]]) / 1000 for t in CARRY}
        self.middle = np.mean([self.joints[t][0] for t in CARRY], axis=0)
        shares = {t: weights[:, [bones.index(f"l_{name}") for name, _ in TOE_BONES[t]]] for t in CARRY}
        self.v = {t: places[w.sum(1) > 0.98] for t, w in shares.items()}
        self.w = {t: w[w.sum(1) > 0.98] / w[w.sum(1) > 0.98].sum(1)[:, None] for t, w in shares.items()}
        self.lean = float(np.degrees(np.arctan2(FOOT.axis[0], -FOOT.axis[2])))
        frames, leans = _movement("stride_frames"), _movement("foot_lean")
        # When it touches the ground for the last time.
        self.last = (round(_movement("on_ground") * frames) - 1) / frames
        self.pitch = CubicSpline(leans[:, 0], self.lean - leans[:, 1])
        shares = np.linspace(0, self.last, 4 * round(self.last * frames) + 1)
        middle, turns = self._roll(shares)
        self.path, self.turns = CubicSpline(shares, middle), CubicSpline(shares, turns)

    def _roll(self, shares):
        """Places of the middle and pitches of the toes: they lie flat until the heel rises, then they roll off."""
        rows, land = _movement("roll_off"), _movement("landing")
        roll, rise = PchipInterpolator(rows[:, 0], rows[:, 1:]), rows[rows[:, 1] == 0][-1, 0]
        middle, turns = np.empty((len(shares), 3)), np.empty((len(shares), 2, 3))
        for i, share in enumerate(shares):
            foot, more = float(self.pitch(share)), roll(share)
            if share <= rise:
                up = land["toes_up"] * (1 - _ease(share / land["until"]))
                turns[i] = [self.lie(t, foot) + [0, 0, more[2]] - up for t in CARRY]
                middle[i] = self.middle
                if up:
                    middle[i, 2] = -min(self._skin(t, foot, parts)[:, 2].min() for t, parts in zip(CARRY, turns[i]))
                # What the toes have to hold on to as soon as the heel rises.
                before, flat = self._skin(3, foot, turns[i, 0]), turns[i, 0] - [0, 0, more[2]]
                ends = [middle[i] + self._chain(t, foot, parts)[2] for t, parts in zip(CARRY, turns[i])]
                loose = turns[i, 1, :2] - self._reach(4, foot, middle[i], ends[1])
                continue
            # The skin of the third toe that touches the ground stays where it is.
            three = flat + more
            now = self._skin(3, foot, three)
            touching = np.clip(1 - (before[:, 2] - before[:, 2].min()) / 4e-4, 0, 1)
            middle[i] = middle[i - 1] - touching @ (now - before) / touching.sum()
            middle[i, 2], before = -now[:, 2].min(), now
            # The last joint of the fourth toe moves like that of the third.
            end = ends[1] + middle[i] + self._chain(3, foot, three)[2] - ends[0]
            turns[i] = three, np.append(self._reach(4, foot, middle[i], end) + loose, three[2])
        return middle, turns

    def _chain(self, toe, foot, parts):
        """The joints of a toe, counted from the middle between both toes."""
        at = [_turned(self.joints[toe][0] - self.middle, foot)]
        for part, step in zip(parts, np.diff(self.joints[toe], axis=0)):
            at.append(at[-1] + _turned(step, part))
        return np.array(at)

    def _skin(self, toe, foot, parts):
        """The skin of one toe, counted from the same place."""
        at, v, w = self._chain(toe, foot, parts), self.v[toe], self.w[toe]
        return sum(w[:, i, None] * (_turned(v - self.joints[toe][i], parts[i]) + at[i]) for i in range(3))

    def _reach(self, toe, foot, middle, goal):
        """Pitches of the first two parts of a toe that bring its last joint to a place, or as near as it gets."""
        first, second = np.diff(self.joints[toe], axis=0)[:2] * (1, 0, 1)
        way = (goal - middle - _turned(self.joints[toe][0] - self.middle, foot)) * (1, 0, 1)
        a, b, far = np.linalg.norm(first), np.linalg.norm(second), np.linalg.norm(way)
        most, soft = a + b, 0.04
        if far > (1 - soft) * most:  # It comes to its full length without a jolt.
            far = most * (1 - soft * np.exp((1 - soft - far / most) / soft))
        fall = np.arctan2(-way[2], way[0])
        one = fall + np.arccos(np.clip((a * a + far * far - b * b) / (2 * a * far), -1, 1))
        rest = far * np.array([np.cos(fall), -np.sin(fall)]) - a * np.array([np.cos(one), -np.sin(one)])
        two = np.arctan2(-rest[1], rest[0])
        return np.degrees([one - np.arctan2(-first[2], first[0]), two - np.arctan2(-second[2], second[0])])

    def lie(self, toe, foot):
        """Pitches of a toe that lies flat while the foot above it leans."""
        base, knuckle = self.joints[toe][:2]
        length = np.hypot(*(knuckle - base)[[0, 2]])
        high = (self.middle + _turned(base - self.middle, foot))[2] - knuckle[2]
        return np.array([np.degrees(np.arcsin(high / length) - np.arcsin((base[2] - knuckle[2]) / length)), 0, 0])

    def __call__(self, share):
        """At a share of the stride: place in the print, pitch of the foot, pitches of both toes."""
        return self.path(share), float(self.pitch(share)), self.turns(share)


def push(model, poses, travel, seconds):
    """Where the ground has to push so that this loop is possible, and where the center of mass is, both over time.

    Everything counts: the weight of all parts, their acceleration and the change of their spin.
    """
    data, n = mujoco.MjData(model), len(poses)
    at, turned = np.empty((n, model.nbody, 3)), np.empty((n, model.nbody, 3, 3))
    for i, q in enumerate(poses):
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        mujoco.mj_comPos(model, data)
        at[i], turned[i] = data.xipos, data.ximat.reshape(-1, 3, 3)
    mass, travel = model.body_mass, np.asarray(travel, float)

    def slope(x, moved=0.0):
        ahead, back = np.roll(x, -1, 0), np.roll(x, 1, 0)
        ahead[-1] += moved
        back[0] -= moved
        return (ahead - back) / (2 * seconds)

    speed = slope(at, travel)
    relative = np.einsum("kbij,kblj->kbil", np.roll(turned, -1, 0), np.roll(turned, 1, 0))
    spin = np.stack([relative[..., 2, 1] - relative[..., 1, 2], relative[..., 0, 2] - relative[..., 2, 0],
                     relative[..., 1, 0] - relative[..., 0, 1]], -1) / (4 * seconds)  # fmt: skip
    own = np.einsum("kbij,bj,kblj,kbl->kbi", turned, model.body_inertia, turned, spin)
    middle = np.einsum("b,kbi->ki", mass, at) / mass.sum()
    force = np.einsum("b,kbi->ki", mass, slope(speed)) + [0, 0, GRAVITY * mass.sum()]
    moment = slope((np.cross(at - middle[:, None], speed * mass[:, None]) + own).sum(1))
    x = middle[:, 0] - (moment[:, 1] + middle[:, 2] * force[:, 0]) / force[:, 2]
    y = middle[:, 1] + (moment[:, 0] - middle[:, 2] * force[:, 1]) / force[:, 2]
    return np.column_stack([x, y]), middle


class Legs:
    """Turns the joints of the legs until the feet are where they should be."""

    def __init__(self, model, foot):
        self.model, self.foot, self.worst = model, foot, (0.0, "")
        data = mujoco.MjData(model)
        data.qpos[:] = model.qpos0
        mujoco.mj_kinematics(model, data)
        self.solve, self.inside, self.columns = {}, {}, {}
        for side, sign in (("l", 1), ("r", -1)):
            names = [f"{side}_{name}" for name in LEG]
            self.solve[side] = rig.Reach(model, names)
            self.inside[side] = foot.middle * (1, sign, 1) - data.xpos[model.body(f"{side}_metatarsus").id]
            names += [f"{side}_{name}_joint" for toe in CARRY for name, _ in TOE_BONES[toe]]
            self.columns[side] = [model.joint(name).qposadr[0] for name in names]

    def __call__(self, q, side, place, yaw, pitch, toes, label=""):
        """The pose q with one foot moved. place is where the middle between the bases of the two toes has to be."""
        body, turned = f"{side}_metatarsus", _turn(yaw, pitch)
        goal = [(body, axis, turned @ axis, 0.1) for axis in np.eye(3)[[0, 2]]]
        q, miss = self.solve[side](q, [(body, self.inside[side], place, 1.0)], goal, stay=1e-6, good=2e-6)
        self.worst = max(self.worst, (miss, label))
        q[self.columns[side][6:]] = np.deg2rad(np.column_stack([toes[:, 0] - pitch, np.diff(toes, axis=1)]).ravel())
        return q


def _turn(yaw=0.0, pitch=0.0, roll=0.0):
    return rig.turn("z", yaw) @ rig.turn("y", pitch) @ rig.turn("x", roll)


class Walk:
    """One loop of the walk, as poses of the display model."""

    def __init__(self, model, foot):
        self.model, self.foot, self.legs = model, foot, Legs(model, foot)
        self.fps, self.frames, self.strides = (int(_movement(k)) for k in ("fps", "stride_frames", "strides"))
        self.count = self.frames * self.strides
        self.stride = _movement("stride") / 1000
        self.travel = np.array([self.stride * self.strides, 0, 0])
        self.time = np.arange(self.count) / self.frames
        self.neck = rig.Reach(model, NECK)

    def _print(self, side, k):
        """Where a foot lands for the time k, and its turn. No two steps are quite alike."""
        sign, late = (1, 0.0) if side == "l" else (-1, 0.5)
        t, vary = k + late, _movement("prints")
        y = sign * (_movement("track") / 2 + _waves(vary["aside"], t) - TOES[3][0][1])
        return np.array([t * self.stride + _waves(vary["along"], t) / 1000, y / 1000, 0]), _waves(vary["turn"], t)

    def _hips(self, t):
        """Height and turn of the pelvis: z, yaw, pitch, roll."""
        turns = _movement("pelvis")
        return _waves(_movement("hip_height"), t) / 1000, *(_waves(turns[k], t) for k in ("yaw", "pitch", "roll"))

    def _upper(self, t):
        """Trunk, tail and wings, as {joint: degrees}. The right wing does what the left did half a stride before."""
        out, looks = {}, _looks(t)
        for name, rows in _movement("sway").items():
            sides = ((f"l_{name}", 0), (f"r_{name}", 0.5)) if name.startswith(PAIRED) else ((name, 0),)
            for joint, late in sides:
                out[joint] = _waves(rows, t - late) + looks.get(joint, 0.0)
        return _with_quills(out)

    def _look(self, t):
        """How the neck would hold the head over a still body, as {joint: degrees}."""
        slow, looks = _movement("nod"), _looks(t)
        return {name: _waves(slow.get(name, ()), t) + looks.get(name, 0.0) for name in NECK}

    def _goal(self):
        """Where the ground should push: along the toes of the standing foot, then across to the one that has landed."""
        rows, fine = _movement("push"), 8
        t = np.arange(self.count * fine) / (self.frames * fine)
        out = np.empty((len(t), 2))
        for i, now in enumerate(t):
            step, places = int(now * 2), []
            side, other = "lr" if step % 2 == 0 else "rl"
            for row, (_, ahead, aside) in enumerate(rows):
                on, k = (side, step // 2) if row else (other, step // 2 - (side == "l"))
                sideways, (at, yaw) = (TOES[3][0][1] + aside) * (1 if on == "l" else -1), self._print(on, k)
                places.append((at + rig.turn("z", yaw) @ np.array([ahead, sideways, 0]) / 1000)[:2])
            out[i] = [np.interp(now - step / 2, rows[:, 0], column) for column in np.transpose(places)]
        # Nothing in it may be sudden, so it is smoothed over a little more than a frame.
        rest = out - np.outer(t, self.travel[:2]) / self.strides
        reach = np.arange(-5 * fine, 5 * fine + 1)
        bell = np.exp(-0.5 * (reach / (1.2 * fine)) ** 2)
        smooth = sum(w * np.roll(rest, s, 0) for w, s in zip(bell / bell.sum(), reach))
        return smooth[::fine] + np.outer(self.time, self.travel[:2]) / self.strides

    def _step(self, side, poses):
        """Move one leg in all poses: on the ground as the foot asks, in the air on a smooth way between."""
        late, columns = (0 if side == "l" else self.frames // 2), self.legs.columns[side]
        sign, last, start = (1 if side == "l" else -1), round(self.foot.last * self.frames), self.model.qpos0
        for k in range(self.strides):
            at, yaw = self._print(side, k)
            for i in range(last + 1):
                loop, now = divmod(k * self.frames + late + i, self.count)
                place, pitch, toes = self.foot(i / self.frames)
                place = at + rig.turn("z", yaw) @ (place * (1, sign, 1)) - self.travel * loop
                q = poses[now].copy()
                q[columns[:6]] = start[columns[:6]]
                start = poses[now] = self.legs(q, side, place, yaw, pitch, toes, f"{side} foot, stride {k}, frame {i}")
        rows = _movement("swing")
        between = np.deg2rad(np.column_stack([rows[:, 1:], rows[:, -3:]]))  # Both toes curl alike.
        for k in range(self.strides):
            lands = k * self.frames + late
            off, down = lands + last, lands + self.frames
            y = poses[np.arange(off - 2, down + 3) % self.count][:, columns]
            slopes = (3 * y[2] - 4 * y[1] + y[0]) / 2, (4 * y[-2] - 3 * y[-3] - y[-1]) / 2
            times = [off, *(lands + rows[:, 0] * self.frames), down]
            way = CubicSpline(times, np.vstack([y[2], between, y[-3]]), bc_type=((1, slopes[0]), (1, slopes[1])))
            air = np.arange(off + 1, down)
            poses[np.ix_(air % self.count, columns)] = way(air)
        # In the air the fourth toe closes up with the third. The second one follows the third a little all the time.
        follow, share = _movement("toes_follow"), (self.time - late / self.frames) % 1
        shut = np.sin(np.pi * np.clip((share - follow["from"]) / (follow["to"] - follow["from"]), 0, 1)) ** 2
        second, third, fourth = (
            self.model.joint(f"{side}_{name}").qposadr[0] for name in ("toe_d2_joint", "toe_d3_joint", "toe_d4_spread")
        )
        poses[:, fourth] = np.deg2rad(follow["fourth"]) * shut
        poses[:, second] = follow["second"] * poses[:, third]

    def _head(self, poses, path):
        """Hold the head still in space while the body moves under it. path is where the hips are on the whole."""
        m, data, hold = self.model, mujoco.MjData(self.model), _movement("head")
        skull, axes, q = m.body("skull").id, np.eye(3)[[0, 2]], m.qpos0
        columns = [m.joint(name).qposadr[0] for name in NECK]
        level = np.mean([self._hips(t)[0] for t in self.time])
        for i, t in enumerate(self.time):
            still = _radians(self._look(t))
            data.qpos[:] = rig.pose(m, still, (*path[i], level))
            mujoco.mj_kinematics(m, data)
            place, turned = data.xpos[skull].copy(), data.xmat[skull].reshape(3, 3).copy()
            place[0] -= hold["pause"] * self.stride / (4 * np.pi) * np.sin(4 * np.pi * (t - hold["phase"]))
            place[2] += hold["follows"] * (self._hips(t)[0] - level)
            goals = [("skull", np.zeros(3), place, 1.0)], [("skull", axis, turned @ axis, 0.3) for axis in axes]
            poses[i, columns], rest = q[columns], [still[name] for name in NECK]
            q, _ = self.neck(poses[i], *goals, rest=rest, stay=hold["stay"], good=1e-6)
            poses[i] = q

    def _poses(self, path):
        """Every frame, with the pelvis on a path (x, y)."""
        poses = np.empty((self.count, self.model.nq))
        for i, (t, (x, y)) in enumerate(zip(self.time, path)):
            z, *turns = self._hips(t)
            poses[i] = rig.pose(self.model, _radians(self._upper(t)), (x, y, z), _turn(*turns))
        for side in "lr":
            self._step(side, poses)
        even = np.outer(self.time, self.travel[:2]) / self.strides
        self._head(poses, even + [(path - even)[:, 0].mean(), 0])
        return poses

    def __call__(self, rounds=6, say=None):
        """The loop: one pose for each frame. The hips move until the ground pushes where it should."""
        want = self._goal()
        # A body on legs behaves nearly like a pendulum that stands on its head. This is how far it has to go for each
        # wave of the push. What is faster than 14 a second stays as it is.
        w = 2 * np.pi * np.fft.rfftfreq(self.count, 1 / self.fps)
        high = _waves(_movement("hip_height")[:1], 0) / 1000
        stiff = 1 + (np.sin(w / self.fps) * self.fps) ** 2 * high / GRAVITY
        stiff = stiff * np.exp((w / (2 * np.pi * 14)) ** 4)
        even = np.outer(self.time, self.travel[:2]) / self.strides
        path = even + (want - even).mean(0) - [0.12, 0]
        for i in range(rounds):
            self.legs.worst = (0.0, "")
            poses = self._poses(path)
            miss = want - push(self.model, poses, self.travel, 1 / self.fps)[0]
            if say:
                far, (reach, where) = 1000 * np.abs(miss).max(0), self.legs.worst
                say(f"round {i + 1}: the push misses by {far[0]:.1f} mm ahead and {far[1]:.1f} mm aside, "
                    f"a foot by {1000 * reach:.3f} mm ({where})")  # fmt: skip
            if i + 1 < rounds:
                path = path + np.fft.irfft(np.fft.rfft(miss, axis=0) / stiff[:, None], self.count, axis=0)
        poses[:, 0] -= poses[0, 0]
        return poses


def standing(model, foot):
    """The animal at ease: its weight over the toes of both feet, the head turned a little, the tail slightly bent."""
    pose, legs = _movement("standing"), Legs(model, foot)
    turns, at = _radians(_with_quills(pose["turns"])), np.zeros(2)
    for _ in range(12):
        q = rig.pose(model, turns, (*at, pose["height"] / 1000), _turn(*pose["pelvis"]))
        for side, sign in (("l", 1), ("r", -1)):
            ahead, aside, out, lean = pose["feet"][side]
            place = foot.middle * (1, sign, 1) + np.array([ahead, sign * (aside - TOES[3][0][1]), 0]) / 1000
            pitch = foot.lean - lean
            q = legs(q, side, place, sign * out, pitch, np.array([foot.lie(toe, pitch) for toe in CARRY]))
        data = mujoco.MjData(model)
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        mujoco.mj_comPos(model, data)
        at += np.array(pose["balance"]) / 1000 - data.subtree_com[1][:2]
    return q


def wings_open(model):
    """Both wings spread, to see how the folded feathers open. Not a pose that anybody has seen or measured."""
    turns = {f"{side}_{name}": angle for side in "lr" for name, angle in _movement("wings_open").items()}
    return rig.pose(model, _radians(_with_quills(turns)))
