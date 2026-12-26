"""How it swims: slowly, mantle first, with calm strokes of both fins, while the arms trail behind and the web between
them is half gathered into pleats.

Nobody has seen this animal move. The strokes are timed on small living finned octopuses and slowed down for its size,
all of it under "movement" in adult.json. A loop is two strokes long, because the arms are slower than the fins and no
two strokes are quite alike.
"""

import mujoco
import numpy as np

import adult
import fins
import rigging
import skeleton
from sculptkit import rig, soft, swimming
from sculptkit.surface import step
from sculptkit.swimming import wave

STROKES = 2
#: Cameras that stand in the water at the first moment of the loop and travel evenly beside it: where they stand, in
#: meters, and which ways the right and the upper side of their picture point. One sees all of it from its left, one
#: looks from behind and below into the open end of the web, and one stands so far away that the animal fits into the
#: picture with its web wide open.
CAMERAS = {
    "beside": ((-1.9, 8.3, -0.64), (-1, 0, 0), (0, 0, 1)),
    "crown": ((-9.35, 3.92, -2.32), (-0.53, -0.848, 0), (-0.234, 0.146, 0.961)),
    "far": ((6.37, 11.43, 1.16), (-0.819, 0.574, 0), (-0.08, -0.114, 0.99)),
}
#: One more stays on the animal, for pictures from the front. The window of view.py starts from about the last place.
AHEAD = (5.55, 3.79, -0.06), (-0.469, 0.883, 0), (-0.077, -0.041, 0.996)
WINDOW = (3.87, 7.82, 1.51), (-0.819, 0.574, 0), (-0.08, -0.114, 0.99)
UP, LEFT = skeleton.UP, skeleton.LEFT


def _number(name):
    return adult.value("movement", name)


def _table(name):
    return swimming.Cycle(*_number(name).T)


def _slow(way, name):
    """One of the slow swings that keep the two strokes of a loop from being alike."""
    size, times, start = _number("swings")[name]
    return size * wave(way, times, start)


def clock():
    """The moments of one loop in seconds, one for every pose."""
    long = STROKES * _number("stroke")
    count = round(long * rig.FPS)
    return np.arange(count) * long / count


class Moment:
    """What all parts of the animal have in common at some moments: the way through the loop from 0 to 1, how far the
    stroke is, and how the body answers the fins."""

    def __init__(self, t):
        self.way = np.asarray(t, float) / (STROKES * _number("stroke"))
        # One stroke takes a little longer than the other.
        self.phase = STROKES * self.way + _slow(self.way, "rhythm")
        self.heave, self.swing, raised = _table("heave"), _table("body_swing"), _table("elevation")
        # Its weight makes it answer late: it is highest and most nose-up while the fins press it down hardest.
        self.height = self.heave(self.phase)
        self.nose = self.swing(self.phase)
        self.yaw, self.roll = _slow(self.way, "yaw"), _slow(self.way, "roll")
        # Both halves of a stroke push it forward.
        ring = np.arange(64) / 64
        pace = swimming.Glide(np.abs(raised(ring - _number("push_late"), 1)))
        self.faster, surge = pace.faster, pace.ahead(self.phase, _number("surge"))
        self.forward = _number("speed") * _number("stroke") * (STROKES * self.way + surge)
        self.breath = round(STROKES * _number("stroke") / _number("breath"))


def _fin(now, side):
    """The joints of one fin in degrees. From the root to the tip and from the front edge to the rear edge every part
    follows the one before it."""
    # The two fins beat together, but nothing alive is a mirror image.
    name, phase = "left" if side > 0 else "right", now.phase + side * _slow(now.way, "fins_apart")
    size = 1 + _slow(now.way + 0.08 * side, "size")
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
    most, tilt = np.abs(_number("pitch")[:, 1]).max(), 0
    for joint, (always, swing), part, x in zip(
        ("pitch", "fin_middle_twist", "fin_outer_twist"), _number("blade"), ("", "middle", "outer"), (0, 0.3, 1)
    ):
        # A positive turn lowers the front edge.
        out[f"{name}_{joint}"] = always - size * swing * pitch(phase - x * late) / most
        tilt += swing
        if part:
            rear = _number("rear_bend") * pitch(phase - x * late - _number("rear_late"))
            out[f"{name}_fin_{part}_rear_lift"] = size * tilt * (pitch(phase - x * late) - rear) / most
    return out


def _starts():
    """Where the sections of an arm begin and the last one ends, as shares of its length."""
    return np.append([start for start, *_ in rigging.SECTIONS.values()], 1.0)


def _bent(name, moved, head=0):
    """How far the two joints of every section of an arm turn, in degrees, to move the places where they lie by so many
    meters. head is how far the head has turned them already, as a vector in radians."""
    arm, share = skeleton.arms()[name], _starts()
    axes = np.array([rigging.axes(name, start) for start in share[:-1]])
    return soft.bent(np.diff(arm.at(share * arm.length), axis=0) / 1000, axes, moved, head)


def _drawn(name):
    """How far the joints of an arm turn to draw the crown together: every place moves toward the middle of the eight
    arms by a share of its distance. The free tip beyond the web keeps its curl."""
    share, arms = _starts(), skeleton.arms()
    middle = np.mean([arm.at(share * arm.length) for arm in arms.values()], 0)
    closer = np.interp(share, *np.transpose(_number("web_shut")))[:, None]
    out = _bent(name, closer * (middle - arms[name].at(share * arms[name].length)) / 1000)
    out[share[:-1] >= adult.value("web", "attached") - 0.02] = 0
    return out


def _moved(now, name, share, reach):
    """How far places of an arm, at these shares of its length, have moved from where they are held in the glide, in
    meters. The mouth lies reach meters ahead of the center of mass, around which the body swings."""
    arm, (late, size, outward, aside) = skeleton.arms()[name], _number("arms_differ")[name]
    out, side = (arm.at(share * arm.length, what) for what in ("out", "side"))
    way, phase = now.way[:, None], now.phase[:, None] - late * share

    def mouth(phase):
        return now.heave(phase) + np.radians(now.swing(phase)) * reach

    # The head carries the first part of the arm along. What it does runs on toward the tip as a slow wave.
    tilted = np.radians(_number("head_follows") * now.nose)[:, None]
    carried = mouth(now.phase)[:, None] - tilted * share * arm.length / 1000
    most = np.abs(mouth(np.arange(64) / 64)).max()
    height = most * (1 - share) + size * _number("arm_wave") * share
    follows = height * mouth(phase - _number("arm_wave_late") * share) / most
    rise = carried + step(share, 0.0, 0.5) * (follows - carried)
    # The whole cape sways from side to side, once in a loop.
    sway = _number("sway") * share**1.5 * wave(way - 0.2 * share, 1, 0.2)
    # Its open end closes when the animal speeds up. Each arm also drifts a little on its own.
    own = _number("drift") * size * share**2
    breath = -_number("web_breath") * step(share, 0.25, 0.95) * now.faster(phase - 0.12 * share)
    breath += own * (0.7 * wave(way - 0.25 * share, 1, outward) + 0.4 * wave(way - 0.2 * share, 2, 2.3 * outward))
    along = own * (0.7 * wave(way - 0.25 * share, 1, aside) + 0.4 * wave(way - 0.2 * share, 3, 1.7 * aside))
    return rise[..., None] * UP + sway[..., None] * LEFT + breath[..., None] * out + along[..., None] * side


def _arm(now, name, reach):
    """The joints of one arm in degrees."""
    head = -np.radians(_number("head_follows") * now.nose)[:, None, None] * LEFT
    turn = _drawn(name) + _bent(name, _moved(now, name, _starts(), reach), head)
    joints = {
        rigging.joint(name, section, way): turn[:, i, k]
        for i, section in enumerate(rigging.SECTIONS)
        for k, way in enumerate(("lateral", "vertical"))
    }
    if name in _number("curls"):
        middle, lasts, *angles = _number("curls")[name]
        for i, (section, angle) in enumerate(zip(("4d", "4c", "4b", "4"), angles[::-1])):
            # The very tip goes first.
            gap = np.mod(now.way - middle - 0.02 * i + 0.5, 1) - 0.5
            fold = np.cos(np.pi * np.clip(gap / lasts, -0.5, 0.5)) ** 4
            joints[rigging.joint(name, section, "lateral")] += angle * fold
    return joints


def _rim(now):
    """The rim of the web in degrees: it billows between the arms, later than they move and everywhere at another
    time."""
    out, (closing, twice, thrice) = {}, _number("rim_waves")
    for k in range(8):
        lift = closing * now.faster(now.phase - 0.22 - 0.02 * k)
        lift += twice * wave(now.way, 2, 0.37 * k) + thrice * wave(now.way, 3, 0.21 * k)
        for name, way in rigging.between(k):
            out[rigging.flap(name, way, "_lift")] = _number("rim") * lift + _raised(name, way)
    return out


def _raised(name, way):
    """How far one flap of the rim is always turned in, in degrees. The web between two of the arms on the right is
    narrow, and its rim would fold into itself."""
    return _number("rim_raised") if (name, way) in rigging.NARROW else 0.0


def _cirri(way, least, most):
    """How far the bodies that raise the cirri have slid, in meters: slow waves run along both sides of every arm toward
    the mouth, each at another time. least and most are shares of the farthest way."""
    out, starts = {}, dict(zip(rigging.SECTIONS, _starts()))
    for i, name in enumerate(skeleton.ARMS):
        for j, side in enumerate(("next", "last")):
            for section in rigging.RAISED:
                # Two or three waves in a loop.
                crest = wave(way, 2 + (i + j) % 2, 0.29 * i + 0.4 * j - _number("cirri_apart") * starts[section])
                lift = least + (most - least) * (0.5 + 0.5 * crest)
                out[rigging.raiser(name, section, side, "_raise")] = rigging.REACH * lift
    return out


def turns(now, reach):
    """Every hinge in degrees and every slide in meters at some moments. reach is how far the mouth lies ahead of the
    center of mass, in meters."""
    slow, (lift, swing) = wave(now.way, now.breath, 0.1), _number("head_turn")
    # The mantle is widest a quarter of a breath before the water leaves through the funnel fastest.
    wide = _number("mantle_breath") * wave(now.way, now.breath, 0.1 - 0.25)
    out = {
        "head_lift": lift + (1 - _number("head_follows")) * now.nose, "head_swing": swing + _slow(now.way, "head_swing"),
        # The soft end lags behind the swing of the body and gives way a little with every breath.
        "mantle_end_lift": 0.35 * now.swing(now.phase - 0.12) + 0.5 * slow,
        "mantle_end_swing": _slow(now.way, "mantle_end_swing"),
        "mantle_left_breath": wide, "mantle_right_breath": wide,
        "funnel_lift": 1.5 * slow + _slow(now.way, "funnel_lift") - 0.5, "funnel_swing": _slow(now.way, "funnel_swing"),
    }  # fmt: skip
    out |= _fin(now, 1) | _fin(now, -1) | _rim(now) | _cirri(now.way, *_number("cirri_waves"))
    for name in skeleton.ARMS:
        out |= _arm(now, name, reach)
    return out


def glide():
    """The joints in degrees when it only glides: as it is sculpted, with the crown turned up into the path and drawn
    together a little."""
    out = dict(zip(("head_lift", "head_swing"), _number("head_turn")))
    for name in skeleton.ARMS:
        for section, turn in zip(rigging.SECTIONS, _drawn(name)):
            out |= {rigging.joint(name, section, way): angle for way, angle in zip(("lateral", "vertical"), turn)}
    return out | {rigging.flap(name, way, "_lift"): _raised(name, way) for name, way in rigging.NARROW}


def motion(model):
    """One loop of swimming: a row of joint positions for every moment. One more would be the first again, a loop's way
    ahead."""
    now, data, middle = Moment(clock()), mujoco.MjData(model), swimming.middle(model)
    # The body swings around its center of mass.
    joints, out = turns(now, skeleton.MOUTH[0] / 1000 - middle[0]), []
    for i, (nose, yaw, roll) in enumerate(zip(now.nose, now.yaw, now.roll)):
        turned = rig.turn("z", yaw) @ rig.turn("y", -_number("body_pitch") - nose) @ rig.turn("x", roll)
        goal = middle + (now.forward[i], 0, now.height[i])
        out.append(swimming.placed(model, data, {name: turn[i] for name, turn in joints.items()}, turned, goal))
    return np.array(out)


def umbrella(share=1.0):
    """The joints, in degrees and meters, when the web stands open like an umbrella, or a share of the way there from
    the sculpted pose. The fins stay spread as they are sculpted, and the free arm tips keep their hooks: living ones
    hook them outward in this pose."""
    lean, starts, out = adult.curve(_number("umbrella")), _starts(), {}
    # The crown hangs a little beside the axis of the body. The head turns it back as far as the web is still shut.
    head = [(1 - share) * angle for angle in _number("head_turn")]
    turned = rig.turn("y", head[0]) @ rig.turn("z", head[1])
    for name, arm in skeleton.arms().items():
        # In the pose the arms do not quite spread evenly round the body. Here they do.
        turn = np.radians(adult.SPEC["pose"]["arms"][name]["angle"][0][1])
        away, held = np.cos(turn) * LEFT + np.sin(turn) * UP, turned
        points = arm.at(starts * arm.length)
        for i, (section, (start, outward, inward, aside)) in enumerate(rigging.SECTIONS.items()):
            if start >= adult.value("web", "attached") - 0.02:
                break
            (side, up), back = rigging.axes(name, start), arm.at(start * arm.length, "out")
            now = points[i + 1] - points[i]
            now /= np.linalg.norm(now)
            angle = np.radians(lean(np.linspace(start, starts[i + 1], 9)).mean())
            goal = share * (np.sin(angle) * away - np.cos(angle) * np.array([1.0, 0, 0])) + (1 - share) * turned @ now
            goal, ranges = goal / np.linalg.norm(goal), ([1 - outward, inward - 1], [1 - aside, aside - 1])
            first, second, held = soft.aimed(now, goal, held, side, back, *ranges)
            out[rigging.joint(name, section, "lateral")] = first
            out[rigging.joint(name, section, "vertical")] = second * (up @ back)
        for way in ("next", "last"):
            # Between the arms the slack rim hangs in toward the mouth.
            out[rigging.flap(name, way, "_slide")] = share * _number("umbrella_sag")
    out |= dict(zip(("head_lift", "head_swing"), head))
    # The cirri stand up.
    return out | _cirri(0.0, *(np.sqrt(share) * _number("cirri_raised")))


def stills(model):
    """The named poses of the display model, all with the nose up as it swims: gliding, and with the web half and wide
    open."""
    data, turned, middle = mujoco.MjData(model), rig.turn("y", -_number("body_pitch")), swimming.middle(model)
    poses = {"gliding": glide(), "half_open": umbrella(0.5), "umbrella": umbrella()}
    return [(name, swimming.placed(model, data, joints, turned, middle)) for name, joints in poses.items()]


def loop_way():
    """How far it swims in one loop, in meters."""
    return _number("speed") * _number("stroke") * STROKES


def cameras():
    """The lines of XML for the cameras that stand in the water."""
    return [f'<camera {swimming.camera(name, view)} fovy="38"/>' for name, view in CAMERAS.items()]


def ahead():
    """The attributes of the camera that stays on the animal."""
    return swimming.camera("ahead", AHEAD, ' mode="track"')


def snow(views, share=1.0, drawn=None):
    """The marine snow that shows how the animal travels. views, share and drawn are those of swimming.snow()."""
    dense, sizes, clear = (_number(name) for name in ("snow", "snow_size", "snow_clear"))
    # The middle of the crown lies a little lower than the origin.
    return swimming.snow(views, loop_way(), dense, sizes, clear, -0.3, (1.4, 6.3, 5.5), share, drawn)


def flakes():
    """The marine snow of the display model: lines of XML for the assets and for the world."""
    # MuJoCo lets dots flicker that are smaller than a pixel. So it gets fewer flakes and larger ones.
    share, *drawn = _number("snow_drawn")
    v, f = snow([*CAMERAS.values(), AHEAD, WINDOW], share, drawn)
    return swimming.flakes(v, f, loop_way(), range(-3, 3), 10000, 'rgba=".62 .67 .65 1" emission=".5" specular="0"')
