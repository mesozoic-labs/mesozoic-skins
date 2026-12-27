"""How it swims and how it sits: with gentle jets, the mantle ahead and the arms trailing in a slim bundle, and in some
poses that living octopuses take on the ground.

Nobody has seen this animal move. The jets are timed on living octopuses and scaled to its size, all of it under
"movement" in adult.json. A loop is four jets long, because no two of them are alike.
"""

import mujoco
import numpy as np

import adult
import rigging
import skeleton
from sculptkit import rig, soft, swimming
from sculptkit.surface import step
from sculptkit.swimming import wave

#: Pictures in a second. So small an animal moves too fast for fewer.
FPS = 60
#: Cameras that stand in the water at the first moment of the loop and travel evenly beside it: where they stand, in
#: meters, and which ways the right and the upper side of their picture point. One sees all of it from its left, one
#: looks from behind into the bundle of arms, and one stands so far away that the umbrella fits into the picture.
CAMERAS = {
    "beside": ((0.037, 0.35, 0.02), (-1, 0, 0), (0, -0.05, 0.999)),
    "arms": ((0.31, 0.16, -0.08), (-0.496, 0.868, 0), (0.209, 0.119, 0.971)),
    "far": ((-0.3, 0.62, 0.14), (-0.883, -0.47, 0), (0.092, -0.173, 0.981)),
}
#: Two more stay on the animal. One looks at the mantle that comes along, the other one at the poses on the ground.
AHEAD = (-0.2, 0.14, 0.066), (-0.555, -0.832, 0), (0.211, -0.14, 0.967)
GROUND = (0.224, 0.267, 0.151), (-0.82, 0.572, 0), (-0.319, -0.457, 0.83)
PAIRS = {"left": 1, "right": -1}


def _number(name):
    return adult.value("movement", name)


def _cycle(name):
    """A curve through a table of the jets."""
    return swimming.Cycle(*_number(name).T)


def loop_long():
    """The seconds of one loop."""
    return _number("jets")[:, 0].sum()


def loop_way():
    """How far it swims in one loop, in meters. It is less than 0 because the mantle leads."""
    return -_number("way")


def clock():
    """The moments of one loop from 0 to 1, one for every pose."""
    count = round(loop_long() * FPS)
    return np.arange(count) / count


class Moment:
    """What all parts of the animal have in common at some moments, shares of the loop: how many jets have begun, how
    far the mantle has narrowed, and how the body answers."""

    def __init__(self, way):
        self.way = np.asarray(way, float)
        (long, loss), many = _number("jets").T, len(_number("jets"))
        start = np.append(0, np.cumsum(long)[:-1]) / long.sum()
        # The jets last unequally long, so the count of them runs ahead of an even one and falls behind.
        self.phase = many * self.way + swimming.Cycle(start, np.arange(many) - many * start)(self.way)
        usual = 100 * (1 - _number("wide")[:, 1].min() / _number("wide")[:, 1].max())
        # A strong jet squeezes farther, pushes harder and tips the body more.
        self.strong = swimming.Cycle((np.arange(many) + 0.5) / many, loss / usual, 3)(self.phase / many)
        glide, surge = swimming.Glide(_number("speed")[:, 1]), 0.5 * np.ptp(_number("speed")[:, 1])
        # A long jet takes it farther than a short one, and a strong one lets its speed swing more.
        self.forward = loop_way() * (self.way + self.strong * glide.ahead(self.phase, surge) / many)
        full, (yaw, roll, pitch, sway) = _number("wide")[:, 1].max(), self._slow("yaw", "roll", "pitch", "mantle")
        self.wide = full - self.strong * (full - _cycle("wide")(self.phase))
        mean = _number("pitch")[:, 1].mean()
        self.pitch = mean + self.strong * (_cycle("pitch")(self.phase) - mean) + pitch
        self.yaw, self.roll, self.sway = yaw, roll, sway
        # The head turns against the mantle, and so it keeps closer to level and to its course.
        self.nod, self.swing = (-_number("head_steady") * turn for turn in (self.pitch - mean, yaw))
        self.drawn = np.maximum(self.strong * _cycle("head_drawn")(self.phase), 0)
        self.height = self.strong * _cycle("heave")(self.phase) / 1000

    def _slow(self, *names):
        """The slow swings that keep the jets of a loop from being alike."""
        swings = _number("swings")
        return [size * wave(self.way, times, start) for size, times, start in (swings[name] for name in names)]


def added(*parts):
    """Several sets of joints as one. What two of them do with the same joint adds up."""
    out = {}
    for part in parts:
        for name, turn in part.items():
            out[name] = out.get(name, 0) + turn
    return out


def mantle(factor, gape=(0, 0), mouth=0.4, drawn=0.0):
    """The joints of the mantle at a width that is a share of the one at rest. gape is how many mm its edge stands off
    the head on the left and on the right, mouth the open share of the funnel, and drawn how many mm the head has slid
    toward the mantle."""
    yields, opens = _number("funnel_yields")
    out = rigging.breath(factor) | rigging.gape(*gape) | rigging.lips(mouth) | {"head_draw": -drawn / 1000}
    # The funnel rides in with the wall below it. There it has to give way to the head, and more so when it opens wide.
    narrower = np.maximum(_number("wide")[:, 1].max() - factor, 0)
    return out | {"funnel_1_nod": yields * narrower, "funnel_2_nod": opens * mouth}


def level(pitch):
    """The eyes roll until their slits lie level, however far the head has turned the mouth down, in degrees."""
    return {f"{side}_eye_roll": -np.clip(pitch, -80, 80) for side in PAIRS}


def fins(root, tip, twist=0.0, fold=0.0, side=1):
    """The joints of one fin. root and tip are the degrees by which its inner and its outer half point above the side of
    the body, and twist those by which the edge toward the arms stands higher than the other one."""
    name, (near, far) = "left_fin" if side > 0 else "right_fin", adult.value("joints", "fin")
    rest = np.degrees(np.arctan2(far[2] - near[2], far[1] - near[1]))
    return {f"{name}_lift": root - rest, f"{name}_fold": fold, f"{name}_tip_lift": tip - root,
            f"{name}_tip_twist": -twist}  # fmt: skip


def _beat(now, side):
    """One soft beat of a fin with every jet."""
    late, apart, larger = _number("fins_differ")
    phase, size = now.phase + 0.5 * side * apart, now.strong * (1 + 0.5 * side * larger)
    root, tip = _cycle("fin_root"), _cycle("fin_tip")
    # The animal swims mantle first. So the edge toward the arms trails and does everything later.
    behind = tip(phase - 0.5 * late) - tip(phase + 0.5 * late)
    return fins(size * root(phase), size * tip(phase), 0.5 * size * behind, 0 * phase, side)


def places(name):
    """How far from the mouth the sections of an arm begin and the last one ends."""
    return np.append(skeleton.starts(name), skeleton.arms()[name].length)


def laid(name, goals, held=None, backs=None):
    """The joints of an arm, in degrees, that let its sections run in these directions, a unit vector for each. held is
    the turn that the head has made, if they are directions of the world. backs says for each section where the side
    without suckers should look. The joints that twist bring it as close to that as they can."""
    arm, held, out = skeleton.arms()[name], np.eye(3) if held is None else held, {}
    limits = adult.SPEC["joints"]["limits"]["value"]
    rest = np.diff(arm.at(places(name)), axis=0)
    for i, (now, goal) in enumerate(zip(rest / np.linalg.norm(rest, axis=1, keepdims=True), goals)):
        s, most, twist = skeleton.starts(name)[i], limits["arm"][i], 0.0
        side, back, own = arm.at(s, "side"), arm.at(s, "out"), np.eye(3)
        axis = np.cross(side, back)
        # A twist turns the section a little out of its way, so aim again with it.
        for again in range(3 if backs is not None and i else 1):
            first, second, turned = soft.aimed(own @ now, goal, held, side, back, (-most, most), (-most, most))
            if backs is None or not i or again == 2:
                break
            have, want = turned @ own @ back, backs[i]
            have, want = (v - (v @ goal) * goal for v in (have, want))
            miss = np.degrees(np.arctan2(np.cross(have, want) @ goal, have @ want))
            most_twist = 0.95 * limits["arm_twist"]
            twist = float(np.clip(twist + miss, -most_twist, most_twist))
            own = rigging.turned(axis, twist)
        held = turned @ own
        # The second hinge of skeleton.py lifts an arm toward the back of the animal, on both sides.
        out[rigging.joint(name, i, "lateral")] = first
        out[rigging.joint(name, i, "vertical")] = -skeleton.belly(name) * second
        if i and backs is not None:
            out[rigging.joint(name, i, "twist")] = twist
    return out


def _bundle(now, name):
    """The directions of the sections of an arm that trails, for every moment: (moments, sections, 3).

    All arms lie round one middle line. It bends from the axis of the body into the path, and it sways, ever later
    toward its end. The arms close round it with the jet and loosen while the mantle fills, the tips last.
    """
    way, phase = now.way[:, None], now.phase[:, None]
    along, many = places(name) / skeleton.arms()[name].length, len(_number("jets"))
    around, wider, own = _number("arms_differ")[name]
    late, (swing, slow), (drift, round_) = _number("arm_late"), _number("arm_wave"), _number("arm_drift")
    at, shut, open_ = _number("bundle").T
    shut, open_ = (np.interp(along, at, wide) for wide in (shut, open_))
    fan = _cycle("fan")
    least, most = _number("fan")[:, 1].min(), _number("fan")[:, 1].max()
    spread = (fan(phase - late * along) - least) / (most - least)
    far = shut + wider * (open_ - shut) * spread
    # A push runs down each arm as a wave, and every arm drifts a little on its own. That takes it only outward, away
    # from the others. The base has to follow the head.
    loose = along**1.5
    own_wave = 0.5 + 0.5 * np.sin(2 * np.pi * (phase - slow * along + 0.4 * own))
    far = far + loose * (swing * own_wave + drift * (0.5 + 0.5 * np.sin(2 * np.pi * (way - 0.25 * along + own))))
    turn = around + round_ * along * np.sin(2 * np.pi * (way + own + 0.3))
    # The whole ring is turned as well. So from the side the arms of one half fill the slots between those of the other.
    side, (ring, slowly, start, *where) = PAIRS[name.split("_")[0]], _number("bundle_turned")
    turn = np.radians(turn + side * step(along, *where) * (ring + slowly * wave(way, 1, start)))
    out = np.stack([side * np.sin(turn), np.cos(turn)], -1)
    # The path as the head sees it: the arms stream away from the way it goes. No two of them are equally long, but at
    # the same distance from the mouth the middle line has to be the same for all.
    ahead = np.radians(np.stack([-now.yaw - now.swing, now.pitch + now.nod - sum(_number("crown_up"))], -1))[:, None]
    share, long = places(name) / skeleton.USUAL, np.diff(places(name))[:, None]
    into = step(0.5 * (share[1:] + share[:-1]), *_number("into_path"))[:, None]
    line = np.concatenate([np.zeros((len(way), 1, 2)), np.cumsum(ahead * into * long, 1)], 1)
    line = line + np.stack([
        sum(size * share**1.5 * wave((phase - slow * share) / many, times, start) for size, times, start in swings)
        for swings in _number("bundle_sways").values()
    ], -1)  # fmt: skip
    aside = np.diff(line + far[..., None] * out, axis=1) / long
    goals = np.concatenate([np.sqrt(np.maximum(1 - (aside**2).sum(-1, keepdims=True), 0.05)), aside], -1)
    if name in _number("hooks"):
        # Two of the tips are lightly hooked outward.
        hook = np.radians(_number("hooks")[name]) * (0.8 + 0.2 * np.sin(2 * np.pi * (way + own)))
        away = np.concatenate([0 * goals[..., :1], out[:, 1:]], -1)
        goals = np.cos(hook)[..., None] * goals + np.sin(hook)[..., None] * away
    return goals / np.linalg.norm(goals, axis=-1, keepdims=True)


def _arm(now, name):
    """The joints of a trailing arm in degrees."""
    rows = [laid(name, goals) for goals in _bundle(now, name)]
    return {joint: np.array([row[joint] for row in rows]) for joint in rows[0]}


def turns(now):
    """Every hinge in degrees and every slide in meters at some moments."""
    up, mouth = _number("crown_up"), np.clip(_cycle("mouth")(now.phase), _number("mouth")[:, 1].min(), 1)
    # The water comes in on both sides, never quite evenly.
    left = np.maximum(_cycle("gape")(now.phase), 0)
    out = mantle(now.wide, (left, 0.93 * left), mouth, now.drawn)
    crown = {f"{name}_nod": now.nod / 3 - angle for name, angle in zip(("head_rear", "head", "head_front"), up)}
    crown |= {f"{name}_swing": now.swing / 3 for name in ("head_rear", "head", "head_front")}
    sway = {f"mantle_{i}_swing": now.sway * size for i, size in ((1, 0.2), (2, 0.35), (3, 0.45))}
    eyes = level(now.pitch + 2 / 3 * now.nod - sum(up[:2]))
    out = added(out, crown, sway, eyes, _beat(now, 1), _beat(now, -1))
    for name in skeleton.ARMS:
        out |= _arm(now, name)
    return {name: np.broadcast_to(turn, now.way.shape) for name, turn in out.items()}


def motion(model):
    """One loop of swimming: a row of joint positions for every moment. One more would be the first again, a loop's way
    ahead."""
    now, data, middle, out = Moment(clock()), mujoco.MjData(model), swimming.middle(model), []
    joints = turns(now)
    for i in range(len(now.way)):
        # The mantle points up a little: a positive turn about y lowers the arms.
        turned = rig.turn("z", now.yaw[i]) @ rig.turn("y", now.pitch[i]) @ rig.turn("x", now.roll[i])
        goal = middle + (now.forward[i], 0, now.height[i])
        out.append(swimming.placed(model, data, {name: turn[i] for name, turn in joints.items()}, turned, goal))
    return np.array(out)


def _leaning(name, lean, around):
    """The directions of the sections of an arm that lean so many degrees away from the axis of the crown, each in a
    direction round it, in degrees from the back."""
    lean, around = np.radians(np.broadcast_arrays(lean, around))
    aside = PAIRS[name.split("_")[0]] * np.sin(around)
    return np.stack([np.cos(lean), np.sin(lean) * aside, np.sin(lean) * np.cos(around)], -1)


def _spread(pose, name):
    """The joints of an arm of a pose in open water."""
    course, wide, later, tight, apart, swirl = pose["arms"][name]
    lean, count = np.array(pose["courses"][course], float), np.arange(14)
    # From the seventh section on the tip begins to coil, in each arm a little earlier or later than in the others.
    late = np.interp(count - later * np.clip((count - 4) / 4, 0, 1), count, lean)
    lean = wide * np.minimum(late, lean[6]) + tight * np.maximum(late - lean[6], 0)
    first, next_ = adult.value("arms", "first")
    around = first + next_ * (int(name[-1]) - 1) + apart + swirl * (count / 13) ** 2
    return laid(name, _leaning(name, lean, around))


def _seated(pose, name, held):
    """The joints of an arm of a pose on the ground, where the head has made the turn held. The pose says where its
    sections end, in mm: ahead, to the left and above the ground, from the point below the mouth."""
    arm, ends = skeleton.arms()[name], np.array(pose["ends"][name], float)
    long, now, goals = np.linalg.norm(np.diff(arm.at(places(name)), axis=0), axis=1), held @ arm.at(0.0), []
    now = now + (0, 0, pose["mouth_high"])
    for end, step_ in zip(ends, long):
        goals.append((end - now) / np.linalg.norm(end - now))
        now = now + step_ * goals[-1]
    # The suckers look down. Toward the tip an arm lies on its side, and its suckers are on the outside of the coil.
    up, tipped = np.array([0, 0, 1.0]), np.radians(pose["tipped"][name]) * np.interp(np.arange(14), [5, 9], [0, 1])
    left = np.cross(up, goals)
    left /= np.linalg.norm(left, axis=1, keepdims=True)
    return laid(name, np.array(goals), held, np.cos(tipped)[:, None] * up + np.sin(tipped)[:, None] * left)


def _posed(model, data, pose):
    """The joint positions of a named pose."""
    wide, left, right, mouth = pose["breath"]
    joints = rigging.breath(wide) | rigging.gape(left, right) | rigging.lips(mouth) | pose["trunk"]
    down = [pose["trunk"].get(f"{name}_nod", 0) for name in ("head_rear", "head", "head_front")]
    joints |= level(pose["pitch"] + sum(down[:2]))
    held, seated = rig.turn("y", pose["pitch"] + sum(down)), "ends" in pose
    for name in skeleton.ARMS:
        joints |= _seated(pose, name, held) if seated else _spread(pose, name)
    q = swimming.placed(model, data, joints, rig.turn("y", pose["pitch"]), swimming.middle(model))
    if seated:
        # The mouth, where the frame of the last joint of the head began, stands over the middle of the floor.
        mujoco.mj_kinematics(model, data)
        head = data.body("head_front")
        mouth = head.xpos - head.xmat.reshape(3, 3) @ skeleton.bodies()["head_front"][1] / 1000
        q[:3] += (0, 0, pose["mouth_high"] / 1000 - _number("floor")) - mouth
    return q


def stills(model):
    """The named poses of the display model: gliding at the end of a jet, sitting and crawling on the floor, and in open
    water with the arms spread or raised against an enemy."""
    data, now = mujoco.MjData(model), Moment(np.array([_number("gliding")]))
    joints = {name: turn[0] for name, turn in turns(now).items()}
    glide = swimming.placed(model, data, joints, rig.turn("y", now.pitch[0]), swimming.middle(model))
    return [("gliding", glide), *((name, _posed(model, data, pose)) for name, pose in _number("poses").items())]


def cameras():
    """The lines of XML for the cameras that stand in the water."""
    return [f'<camera {swimming.camera(name, view)} fovy="38"/>' for name, view in CAMERAS.items()]


def along():
    """The attributes of the cameras that stay on the animal."""
    return [swimming.camera(name, view, ' mode="track"') for name, view in (("ahead", AHEAD), ("ground", GROUND))]


def snow(views, share=1.0, drawn=None):
    """The flecks in the water that show how the animal travels. views, share and drawn are those of
    swimming.snow()."""
    dense, sizes, clear, space = (_number(name) for name in ("snow", "snow_size", "snow_clear", "snow_space"))
    return swimming.snow(views, loop_way(), dense, sizes, clear, 0.0, space, share, drawn)


def flakes():
    """The flecks of the display model: lines of XML for the assets and for the world."""
    # MuJoCo lets dots flicker that are smaller than a pixel. So it gets fewer flecks and larger ones.
    share, *drawn = _number("snow_drawn")
    v, f = snow([*CAMERAS.values(), AHEAD, GROUND], share, drawn)
    # None hangs in the light above the path, or its shadow would run over the back of the animal as a dark dot. Every
    # fleck has six corners and eight faces, and those of the first ones serve for all that are left.
    each = v.reshape(-1, 6, 3)
    _, y, z = each.mean(1).T
    _, aside, down = rigging.LAMP
    kept = (z < 0) | (np.abs(y - z * aside / down) > _number("snow_shade"))
    v, f = each[kept].reshape(-1, 3), f[: 8 * kept.sum()]
    return swimming.flakes(v, f, loop_way(), range(-1, 3), 1_000_000, 'rgba=".80 .88 .88 1" emission=".5" specular="0"')


def floor():
    """The pale mud far below, and the ground of the poses that sit on it: lines of XML for the assets and the
    world."""
    paint = '<material name="floor" rgba=".78 .76 .67 1" specular="0" shininess="0"/>'
    # The small squares that it is drawn with let the light of the lamp fade evenly.
    place = f'size="0 0 .1" pos="0 0 {-_number("floor"):g}"'
    return [paint], [f'<geom name="floor" type="plane" {place} material="floor" contype="0" conaffinity="0"/>']
