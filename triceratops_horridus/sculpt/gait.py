"""The walk of the adult, and the pose in which it stands.

The pattern is that of walking elephants: a hind foot lands first, then the hand of the same side, and two feet or more
are always down. The work goes from the ground up. First the prints, and the feet that roll over them. Then the load,
which passes from foot to foot, and with it the place where the ground pushes. This place decides the path of the body:
5.9 tonnes fall away from it at every moment, and the body has to sway just so much that the next foot catches them. The
legs come last. They connect the body with the feet.

Times are in strides, places in meters, angles in degrees until they reach the joints. The numbers are in the section
"movement" of adult.json.
"""

import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from sculptkit import rig
from spec import SPEC

FPS, GRAVITY, TURN = rig.FPS, 9.81, 2 * np.pi
WALK = SPEC["movement"]["walk"]
STRIDES, FRAMES, DOWN, ORDER = WALK["strides"], WALK["frames"], WALK["down"], WALK["order"]
#: The joints that carry a foot to its place, in the order of the leg. Blade and toes have their own course.
LEG = {
    kind: (f"{kind}_upper_swing", f"{kind}_upper_spread", f"{kind}_upper_turn", *lower)
    for kind, lower in (
        ("hind", ("hind_lower_knee", "pes_ankle", "pes_tilt")),
        ("fore", ("fore_lower_elbow", "manus_wrist", "manus_tilt")),
    )
}
LAST = {"hind": "toes", "fore": "fingers"}
#: Where the left foot and the left hand of the sculpture stand: the lower and the upper corner of a box round each.
BOX = {"hind": ((-0.5, 0, -1), (0.8, 1, 0.30)), "fore": ((1.2, 0, -1), (2.3, 1, 0.28))}
#: What it costs to change the speed of these joints and of the toes in the air. Thigh and upper arm are the heaviest.
EFFORT = np.array((2, 2, 2, 1, 0.7, 1, 0.6))
#: The price of a sole that is too low, in m, or a joint that is too far, in radians.
HARD = 60
#: How far a joint in the air stays inside its limits, in radians.
ROOM = np.deg2rad(3)


def _ease(x):
    """From 0 to 1 without a jerk. It starts and ends at rest."""
    x = np.clip(x, 0, 1)
    return x**3 * (10 - 15 * x + 6 * x * x)


def _saw(t, back):
    """Evenly from -1 at 0 to 1 at back and home to -1 at 1, with round corners."""
    fine, order = np.arange(2000) / 2000, np.arange(1, 13)
    y = np.where(fine < back, 2 * fine / back - 1, 1 - 2 * (fine - back) / (1 - back))
    waves = (y[:, None] * np.exp(-1j * TURN * fine[:, None] * order)).mean(0) * np.exp(-0.5 * (0.28 * order) ** 2)

    def curve(t):
        return np.real(np.exp(1j * TURN * t[..., None] * order) @ waves)

    return curve(np.asarray(t, float)) / curve(fine).max()


def soles(made):
    """The skin and the hooves of the left foot and the left hand: {"hind": places, "fore": places}."""
    v = np.vstack([made["hide"][0], made["claws"][0]])
    return {kind: v[((v > low) & (v < high)).all(1)] for kind, (low, high) in BOX.items()}


class Sole:
    """Where the joint of the toes is while the foot rolls over the ground without sliding, for every pitch of the toes.

    The skin decides it. Toes up, the foot stands on the edge of its heel, toes down on the tips of its hooves.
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


class Walk:
    """The whole walk. model holds the bones with their masses, skin the left feet as soles() finds them."""

    def __init__(self, model, bones, skin):
        self.model, self.data, self.t = model, mujoco.MjData(model), np.arange(STRIDES * FRAMES) / FRAMES
        self.at = {name: np.asarray(bone.at, float) for name, bone in bones.items()}
        self.soles = {kind: Sole(points, self.at[f"left_{LAST[kind]}"]) for kind, points in skin.items()}
        self.lowest = {foot: self.underside(foot, skin[foot.split("_")[1]]) for foot in ORDER}
        self.way = np.outer(WALK["stride"] * self.t, (1, 0))
        self.feet = {foot: self.step(foot, after) for foot, after in ORDER.items()}
        self.upper()

    def underside(self, foot, skin):
        """The outermost points of the sole in all directions in which it can meet the ground, seen from their joint.

        Those behind the joint of the toes move with the foot, the others with the toes.
        """
        side, kind = foot.split("_")
        toes, foot = f"{side}_{LAST[kind]}", f"{side}_{'pes' if kind == 'hind' else 'manus'}"
        skin, front = skin * (1, 1 if side == "left" else -1, 1), skin[:, 0] > self.at[toes][0]
        pitch, roll = np.deg2rad(np.meshgrid(np.arange(-40, 111, 10), np.arange(-30, 31, 10))).reshape(2, -1)
        down = np.stack([np.sin(pitch) * np.cos(roll), np.sin(roll), -np.cos(pitch) * np.cos(roll)])
        parts = []
        for body, points in ((foot, skin[~front]), (toes, skin[front])):
            points = points[points[:, 2] < 0.12]
            parts.append((self.model.body(body).id, points[np.unique((points @ down).argmax(0))] - self.at[body]))
        return parts

    def prints(self, foot, count):
        """Where the joint of the toes stands in the print with this number, x and y. No two prints are quite alike."""
        side, kind = foot.split("_")
        c, uneven = WALK[kind], WALK["uneven"]
        a = TURN * (count / STRIDES + uneven["own"][foot])
        x = self.at[f"left_{kind}_upper"][0] + c["ahead"] + WALK["stride"] * (ORDER[foot] + count)
        y = c["aside"] + 0.7 * uneven["prints"] * np.cos(a + 1)
        return np.stack([x + uneven["prints"] * np.sin(a), y if side == "left" else -y], -1)

    def step(self, foot, after):
        """The course of a foot while it stands: the joint of its toes, the pitch of the toes and that of the foot in
        radians, and in which frames it does.

        It comes down softly on the edge of its heel, lies flat, lifts the heel and rolls over the tips of its hooves.
        """
        kind, count = foot.split("_")[1], np.floor(self.t - after + 1e-9)
        c, share = WALK[kind], (self.t - after - count) / DOWN
        lands = c["lands"] * (1 - _ease(share / c["flat"]))
        pitch, toes = (
            np.deg2rad(lands + most * _ease((share - leaves) / (rests - leaves)))
            for leaves, rests, most in (c["heel"], c["tips"])
        )
        rolled, up = self.soles[kind](toes)
        place = self.prints(foot, count) + np.column_stack([rolled, 0 * rolled])
        return np.column_stack([place, up]), toes, pitch, share <= 1

    def push(self, share):
        """Where the ground pushes, x and y, when the hands carry this share of the weight."""
        total, moment = 0, 0
        for foot, after in ORDER.items():
            side, kind = foot.split("_")
            c, count = WALK[kind], np.floor(self.t - after + 1e-9)
            s = (self.t - after - count) / DOWN
            load = np.where((s > 0) & (s < 1), _ease(s / c["loads"]) * _ease((1 - s) / c["unloads"]), 0)
            load = load * (share if kind == "fore" else 1 - share)
            here = self.prints(foot, count)
            here[:, 0] += np.interp(s, *np.array(c["push"], float).T)
            here[:, 1] += c["push_inward"] * (-1 if side == "left" else 1)
            total, moment = total + load, moment + load[:, None] * here
        return moment / total[:, None]

    def late(self, x, by):
        """The same curve by some part of a stride later."""
        t = self.t
        return np.interp(t - by, np.r_[t - STRIDES, t, t + STRIDES], np.r_[x, x, x])

    def upper(self):
        """How the trunk turns, and the tail, the blades and the toes."""
        t, c, loop = self.t, WALK["body"], TURN * self.t / STRIDES
        hip, shoulder = self.at["left_hind_upper"], self.at["left_fore_upper"]
        # Hips and shoulders are lowest while both of their legs carry them.
        self.height, high = (
            c[k] - bob * np.cos(2 * TURN * (t - ORDER[f"left_{kind}"] - (DOWN - 0.5) / 2))
            for k, kind, bob in zip(("hip", "shoulder"), ("hind", "fore"), c["bob"])
        )
        apart = (shoulder - hip)[[0, 2]]
        pitch = np.degrees(np.arctan2(apart[1], apart[0]) - np.arcsin((high - self.height) / np.hypot(*apart)))
        yaw, roll = (-most * np.cos(TURN * (t - when)) for most, when in (c["yaw"], c["roll"]))
        self.angles = np.deg2rad(np.stack([yaw, pitch, roll], 1))
        self.turned = Rotation.from_euler("ZYX", self.angles).as_matrix()
        # The tail swings from its root against the hips. Each piece follows the one before it.
        a, tail = {}, WALK["tail"]
        for i, (aside, up, by) in enumerate(tail["swing"], 1):
            slow = np.sin(loop + 0.8 - 0.5 * i), np.sin(loop + 1.9 - 0.4 * i)
            a[f"caudals_{i}_yaw"] = aside * np.cos(TURN * (t - c["yaw"][1] - by)) + tail["drift"][0] * slow[0]
            a[f"caudals_{i}_pitch"] = up * np.cos(2 * TURN * (t - 0.14 - 0.6 * by)) + tail["drift"][1] * slow[1]
        for side in ("left", "right"):
            a[f"{side}_scapula_swing"] = WALK["fore"]["blade"] * _saw(t - ORDER[f"{side}_fore"], DOWN)
        self.turns = {name: np.deg2rad(x) for name, x in a.items()}
        for foot, (_, toes, pitch, _) in self.feet.items():
            side, kind = foot.split("_")
            self.turns[f"{side}_{LAST[kind]}_bend"] = toes - pitch

    def neck(self, at):
        """The turns of neck and head while the trunk goes through these places.

        They undo the turns of the trunk and a part of its way aside and up, a little late, so that the head moves less
        than the body. The head nods after each step of a hand, and looks aside once in a loop.
        """
        c, loop = WALK["head"], TURN * self.t / STRIDES
        yaw, pitch, roll = (self.angles - self.angles.mean(0)).T
        root, head = self.at["cervicals"], self.at["skull"]
        way = (at + self.turned @ (root - self.at["trunk"]))[:, 1:]
        aside, up = (way - way.mean(0)).T * np.array(c["steady"])[:, None] / np.linalg.norm(head - root)
        most, after = c["nod"]
        nod = np.cos(2 * TURN * (self.t - ORDER["left_fore"] - after)) + 0.55 * np.cos(loop + 2)
        look, nod = np.deg2rad(c["look"]) * (1 - np.cos(loop + 0.3)) / 2, np.deg2rad(most) * nod
        return {
            "cervicals_yaw": 0.5 * look - self.late(yaw + aside, 0.02),
            "cervicals_pitch": 0.2 * nod - self.late(pitch - up, 0.02),
            "skull_yaw": 0.5 * self.late(look, 0.10) + self.late(aside, 0.04),
            "skull_pitch": 0.8 * self.late(nod, 0.05) - self.late(up, 0.04),
            "skull_roll": -0.7 * self.late(roll, 0.04),
        }

    def legs(self, at, start=None):
        """The poses with the trunk at these places and every foot that stands in its print, and the worst miss in m."""
        turns = self.turns | self.neck(np.asarray(at))
        start = [None] * len(at) if start is None else start
        q = [
            rig.pose(self.model, {name: x[i] for name, x in turns.items()}, at[i], self.turned[i], start[i])
            for i in range(len(at))
        ]
        q, worst = np.array(q), 0
        for foot, (course, toes, _, down) in self.feet.items():
            side, kind = foot.split("_")
            body, reach = f"{side}_{LAST[kind]}", rig.Reach(self.model, [f"{side}_{name}" for name in LEG[kind]])
            for i in np.flatnonzero(down):
                along = np.cos(toes[i]), 0, -np.sin(toes[i])
                ways = [(body, (1, 0, 0), along, 0.3), (body, (0, 1, 0), (0, 1, 0), 0.3)]
                q[i], miss = reach(q[i], [(body, (0, 0, 0), course[i], 1)], ways)
                worst = max(worst, miss)
            self.swing(foot, q)
        return q, worst

    def swing(self, foot, q, rounds=40):
        """Carry a leg through the air: the softest motion of its joints that goes on from the ground and comes back to
        it, while the sole stays above an arch and some joints fold at least so far."""
        side, kind = foot.split("_")
        m, d, down, c, uneven = self.model, self.data, self.feet[foot][3], WALK[kind], WALK["uneven"]
        ids = [m.joint(f"{side}_{name}").id for name in (*LEG[kind], f"{LAST[kind]}_bend")]
        columns, (low, high) = m.jnt_qposadr[ids], m.jnt_range[ids].T
        low, high, hinges = low + ROOM, high - ROOM, len(ids)
        for step, first in enumerate(np.flatnonzero(~down & np.roll(down, 1))):
            frames = int(np.argmax(np.roll(down, -first)))
            window = (first - 3 + np.arange(frames + 6)) % len(q)
            y, air = q[np.ix_(window, columns)], slice(3, 3 + frames)
            # What the motion costs: the changes of speed, and the changes of these.
            bends = np.vstack([np.diff(np.eye(frames + 6), k, axis=0) for k in (2, 3)])
            stiff = np.kron(bends[:, air].T @ bends[:, air], np.diag(EFFORT**2))
            arch = np.sin(np.pi * np.arange(1, frames + 1) / (frames + 1)) ** 1.6
            clear = c["clear"] * (1 + uneven["lift"] * np.sin(TURN * (step / STRIDES + uneven["own"][foot] + 0.1)))
            least = np.tile(low, (frames, 1))
            for name, fold in c["fold"].items():
                least[:, LEG[kind].index(name)] = np.deg2rad(fold) * arch

            def judge(y):
                """The rules, what is short of them, and the cost of a motion. A rule is a row for each joint of each
                frame: its product with their changes should be what is short."""
                rows, short = [np.eye(frames * hinges), -np.eye(frames * hinges)], [least - y[air], y[air] - high]
                for i in range(frames):
                    d.qpos[:] = q[window[3 + i]]
                    d.qpos[columns] = y[3 + i]
                    mujoco.mj_kinematics(m, d)
                    for body, points in self.lowest[foot]:
                        place = d.xpos[body] + points @ d.xmat[body].reshape(3, 3).T
                        arm, axis = place[:, None] - d.xanchor[ids], d.xaxis[ids]
                        row = np.zeros((len(points), frames, hinges))
                        row[:, i] = (axis[:, 0] * arm[..., 1] - axis[:, 1] * arm[..., 0]) * (m.jnt_bodyid[ids] <= body)
                        rows.append(row.reshape(len(points), -1)), short.append(clear * arch[i] - place[:, 2])
                short = np.hstack([np.ravel(x) for x in short])
                cost = ((bends @ y * EFFORT) ** 2).sum() + HARD**2 * (np.clip(short, 0, None) ** 2).sum()
                return np.vstack(rows), short, cost

            rows, short, cost = judge(y)
            for _ in range(rounds):
                pull, broken = -(bends[:, air].T @ (bends @ y) * EFFORT**2).ravel(), short > 0
                for _ in range(20):
                    a, e = rows[broken], short[broken]
                    move = np.linalg.solve(stiff + HARD**2 * a.T @ a, pull + HARD**2 * a.T @ e)
                    before, broken = broken, short > rows @ move
                    if (broken == before).all():
                        break
                # A rule is a straight line where the foot goes in a curve. Take only as much of the step as helps.
                for part in 0.5 ** np.arange(8):
                    tried = y.copy()
                    tried[air] += part * move.reshape(frames, -1)
                    found = judge(tried)
                    if found[2] < cost:
                        break
                else:
                    break
                y, gain, (rows, short, cost) = tried, cost - found[2], found
                if gain < 1e-6 * cost:
                    break
            q[np.ix_(window[air], columns)] = y[air]

    def balance(self, poses):
        """The path of the center of mass, and where the ground has to push so that the body moves like this."""
        m, dt = self.model, 1 / FPS
        at, quat = rig.frames(m, poses)
        turned = Rotation.from_quat(quat.reshape(-1, 4)[:, [1, 2, 3, 0]]).as_matrix().reshape(*quat.shape[:2], 3, 3)
        mass, inertia = m.body_mass[1:], m.body_inertia[1:]

        def rate(x, more=0.0):
            """The change in a second of what repeats after the loop, but for more."""
            ahead, back = np.roll(x, -1, 0), np.roll(x, 1, 0)
            ahead[-1] += more
            back[0] -= more
            return (ahead - back) / (2 * dt)

        middles = at + np.einsum("kbij,bj->kbi", turned, m.body_ipos[1:])
        middle = np.einsum("b,kbi->ki", mass, middles) / mass.sum()
        speed = rate(middles, np.array((WALK["stride"] * STRIDES, 0, 0)))
        turn = np.einsum("kbij,kblj->kbil", np.roll(turned, -1, 0), np.roll(turned, 1, 0))
        spin = [turn[..., 2, 1] - turn[..., 1, 2], turn[..., 0, 2] - turn[..., 2, 0], turn[..., 1, 0] - turn[..., 0, 1]]
        own = np.einsum("kbij,bj,kblj,kbl->kbi", turned, inertia, turned, np.stack(spin, -1) / (4 * dt))
        force = np.einsum("b,kbi->ki", mass, rate(speed)) + (0, 0, GRAVITY * mass.sum())
        moment = rate((np.cross(middles - middle[:, None], speed * mass[:, None]) + own).sum(1))
        x = middle[:, 0] - (moment[:, 1] + middle[:, 2] * force[:, 0]) / force[:, 2]
        y = middle[:, 1] + (moment[:, 0] - middle[:, 2] * force[:, 1]) / force[:, 2]
        return middle, np.stack([x, y], 1)

    def carried(self, push, height):
        """The path of a mass at this height over a ground that pushes at these places: push = x - height / g * x''."""
        wave = TURN * np.fft.fftfreq(len(push), 1 / FPS)[:, None]
        return np.real(np.fft.ifft(np.fft.fft(push, axis=0) / (1 + height / GRAVITY * wave**2), axis=0))

    def __call__(self, rounds=6, say=print):
        """One pose for each frame of the loop."""
        middle, _ = self.balance(self.legs(np.column_stack([self.way, self.height]))[0])
        ahead = (middle[:, 0] - self.way[:, 0]).mean()
        # The hands carry as much as they must for the push to lie under the weight on average.
        low, high = 0.2, 0.8
        for _ in range(30):
            share = (low + high) / 2
            low, high = (share, high) if (self.push(share) - self.way)[:, 0].mean() < ahead else (low, share)
        goal, poses = self.push(share), None
        path = self.way + self.carried(goal - self.way, middle[:, 2].mean()) - (middle[:, :2] - self.way)
        for i in range(rounds):
            poses, miss = self.legs(np.column_stack([path, self.height]), poses)
            middle, push = self.balance(poses)
            off = goal - push
            if i < rounds - 1:
                path = path + self.carried(off, middle[:, 2].mean())
        say(f"the hands carry {share:.0%} of the weight, and the body sways by {1000 * np.ptp(middle[:, 1]):.0f} mm")
        miss, off = 1000 * miss, 1000 * np.abs(off).max()
        say(f"feet within {miss:.2f} mm of their places, push within {off:.0f} mm of the load")
        return poses


def standing(model, bones):
    """The animal at rest with its weight on all four feet: one hind foot and the opposite hand a little ahead."""
    c = SPEC["movement"]["standing"]
    turns = {name: np.deg2rad(x) for name, x in c["turns"].items()}
    joints, points, ways = [], [], []
    for foot, ahead in c["ahead"].items():
        side, kind = foot.split("_")
        body = f"{side}_{LAST[kind]}"
        joints += [f"{side}_{name}" for name in LEG[kind]]
        points.append((body, (0, 0, 0), np.asarray(bones[body].at) + (ahead, 0, 0), 1))
        ways += [(body, (1, 0, 0), (1, 0, 0), 0.3), (body, (0, 1, 0), (0, 1, 0), 0.3)]
    start = rig.pose(model, turns, np.asarray(bones["trunk"].at) - (0, 0, c["lower"]))
    return rig.Reach(model, joints)(start, points, ways)[0]
