"""How an animal swims in a loop that nobody sees start over: smooth strokes, a body that speeds up with each of them,
and still flakes in the water that show how it travels.

Everything is in meters and in degrees. The animal swims along the x axis, an octopus with its mantle ahead. A phase
counts strokes, so that 0, 1 and 2 are the same moment of three strokes in a row.
"""

import mujoco
import numpy as np
from scipy.interpolate import PchipInterpolator

from . import rig


class Cycle:
    """A curve that closes after one stroke and has no corners: the first few harmonics of a line through some of its
    moments, which run from 0 to below 1.

    The finer harmonics are weakened, the last one to a half. So with a few moments and harmonics the curve does not
    quite reach the values, and what has to be exact, such as how long each stroke takes, needs another way.
    """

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


def wave(way, times, start):
    """A swing from -1 to 1 that closes with the loop. way runs from 0 to 1 in a loop, times says how many swings that
    is, and start at which share of one swing it is at 1."""
    return np.cos(2 * np.pi * (times * way - start))


class Glide:
    """The speed of a body that its strokes push through the water: it gains while they push and loses in between.

    push is taken as the course of the speed itself, at evenly spaced moments of one stroke and in any unit. If the
    speed is known, hand that in. If only the strokes are, hand in how hard they push, but as much later as the body
    answers, because a heavy one follows late. It never follows in jerks, so only the first four harmonics count.
    """

    def __init__(self, push):
        moments = np.arange(len(push)) / len(push)
        self.push = Cycle(moments, push, 4)
        self.most = np.ptp(self.push(moments)) / 2

    def faster(self, phase):
        """How much faster it is than its mean speed: a curve around 0 that is 2 high."""
        return (self.push(phase) - self.push.size[0].real) / self.most

    def ahead(self, phase, surge):
        """How far it is ahead of a body with the same mean speed that never speeds up, in strokes: multiply by the way
        of one stroke, which is negative toward -x. surge is the share of its speed that it gains and loses."""
        return surge * self.push(phase, -1) / self.most


def middle(model):
    """The center of mass of a display model as it is sculpted."""
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    return data.subtree_com[1].copy()


def placed(model, data, joints, turned, goal):
    """One row of joint positions with the center of mass at goal, wherever the limbs have moved it to. joints says how
    far hinges turn, in degrees, and slides move, and turned is the rotation of the body."""
    slide = mujoco.mjtJoint.mjJNT_SLIDE
    joints = {name: turn if model.joint(name).type == slide else np.radians(turn) for name, turn in joints.items()}
    data.qpos[:] = rig.pose(model, joints, (0, 0, 0), turned)
    mujoco.mj_kinematics(model, data)
    mujoco.mj_comPos(model, data)
    data.qpos[:3] = goal - data.subtree_com[1]
    return data.qpos.copy()


def camera(name, view, more=""):
    """The attributes of a camera for `rig.write_model`. view says where it stands and which ways the right and the
    upper side of its picture point, as in snow(). For a camera that is held level and aims at a point `rig.camera`
    works that out."""
    text = 'name="{}"{} pos="{:g} {:g} {:g}" xyaxes="{:g} {:g} {:g} {:g} {:g} {:g}"'
    return text.format(name, more, *np.concatenate(view))


def snow(views, way, dense, sizes, clear, height, space, share=1.0, drawn=None):
    """Marine snow, small still flakes that show how the animal travels: the corners and the triangles of a cloud that
    is exactly as long as the way of one loop, in meters along x, negative for an animal that swims toward -x. Let it
    stand in the water several times in a row, and nobody sees when the loop starts over.

    views are cameras that travel with the animal: where each stands and which ways the right and the upper side of its
    picture point. They may see up to 39 degrees from top to bottom, in pictures of 16 to 9. In front of them the flakes
    stand close together, elsewhere a few are enough. None drifts into the animal or right past a lens, and none ever
    looks larger than a dot.

    dense says how many flakes there are in a cubic meter in front of the cameras, how far that reaches, and how many
    there are elsewhere. sizes are the smallest and the largest, and the largest share of its distance from the nearest
    camera that one measures. clear says how far they stay from a line at this height along the way, and how far from
    every lens. space says how far the cloud reaches beyond the outermost cameras, how far it reaches to every side at
    least, and how far from the line the flakes stand that no camera needs.

    share leaves out some of them. drawn replaces sizes by the smallest and the largest share of the distance.
    """
    (many, near, thin), (least, most, dot), (animal, lens), (beyond, side, around) = dense, sizes, clear, space
    rng, stand = np.random.default_rng(7), np.array([place for place, *_ in views], float)
    low, high = np.minimum(stand.min(0) - beyond, -side), np.maximum(stand.max(0) + beyond, side)
    low[0], high[0] = min(0, way), max(0, way)
    at = rng.uniform(low, high, (round(share * many * np.prod(high - low)), 3))
    aside, along = np.hypot(at[:, 1], at[:, 2] - height), np.linspace(-near, near, 81)
    seen, past = np.zeros(len(at), bool), np.full(len(at), np.inf)
    for view in views:
        place, right, up = (np.array(line, float) for line in view)
        beside = at[:, 1:] - place[1:]
        # How close to a flake the camera passes.
        past = np.minimum(past, np.hypot(*beside.T))
        p = np.stack(np.broadcast_arrays(along, beside[:, :1], beside[:, 1:]), -1)
        deep = -p @ np.cross(right, up)
        wide, tall = np.abs(p @ right), np.abs(p @ up)
        seen |= ((deep < near) & (wide < 0.64 * deep) & (tall < 0.36 * deep)).any(1)
    kept = (aside > animal) & (past > lens) & (seen | ((aside < around) & (rng.random(len(at)) < thin / many)))
    at, past = at[kept], past[kept]
    size = np.clip(rng.uniform(least, most, len(at)), *np.multiply.outer(drawn or (0, dot), past)) / 2
    # A flake is a crumb with eight faces, no two alike.
    corners = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]])
    faces = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    turned = np.linalg.qr(rng.normal(size=(len(at), 3, 3)))[0]
    turned[:, 0] *= np.linalg.det(turned)[:, None]
    v = at[:, None] + size[:, None, None] * (corners * rng.uniform(0.6, 1.0, (len(at), 6, 1))) @ turned
    return v.reshape(-1, 3), (faces + 6 * np.arange(len(at))[:, None, None]).reshape(-1, 3)


def flakes(v, f, way, copies, fine, look):
    """The snow of a display model: lines of XML for its assets and for its world.

    copies says in which places the cloud stands, counted in ways of a loop from the animal. fine says to how many parts
    of a meter its corners are rounded, which keeps the file small. A tenth of the smallest flake is fine enough. look
    are attributes of <material>.
    """
    points, faces = (" ".join(map(str, table.ravel().astype(int))) for table in (np.rint(v * fine), f))
    size = " ".join([f"{1 / fine:g}"] * 3)
    mesh = f'<mesh name="flakes" inertia="shell" scale="{size}" vertex="{points}" face="{faces}"/>'
    paint, kind = f'<material name="flakes" {look}/>', 'type="mesh" mesh="flakes" material="flakes"'
    geom = '<geom name="flakes_{}" {} pos="{:g} 0 0" contype="0" conaffinity="0"/>'
    return [mesh, paint], [geom.format(i, kind, k * way) for i, k in enumerate(copies)]
