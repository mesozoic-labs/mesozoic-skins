"""Bones: the weights of the skin, the MuJoCo display model, posing, and the files that Blender and MuJoCo read.

Bones are in meters at life size. A display model is for looking at: it has no gravity, contacts or motors.
"""

import json
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from .surface import Spread, step

#: Frames in a second, and frames in which a joint goes through its range at that speed: half a second.
FPS, SWEEP_FRAMES = 24, 12
GRAVITY = 9.81


@dataclass
class Bone:
    """One body of the model. joints are (name, axis, low, high) in degrees, axis is "x", "y", "z" or a vector. With a fifth
    entry, "slide", a joint moves along its axis instead, from low to high in meters.

    flesh holds cylinders (start, end, radius) that fill the skin that moves with this bone. mass is in kg, middle is the
    center of that mass from the joint and size the box it fills. They only matter to someone who adds physics.
    """

    parent: str | None
    at: tuple
    joints: tuple = ()
    flesh: tuple = ()
    mass: float = 1.0
    middle: tuple = (0, 0, 0)
    size: tuple = (0.1, 0.1, 0.1)


def ordered(bones):
    """The same bones with every child right after its parent's earlier branches: the order MuJoCo numbers them in."""
    out = {}

    def add(name):
        out[name] = bones[name]
        for child, bone in bones.items():
            if bone.parent == name:
                add(child)

    for name, bone in bones.items():
        if bone.parent is None:
            add(name)
    if len(out) != len(bones):
        raise ValueError(f"Bones without a way to the root: {', '.join(set(bones) - set(out))}")
    return out


def _from_cylinders(v, a, b, radius):
    """Distance in and around flat-ended cylinders. Round ends would reach past the joint and take the next bone's skin."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = np.maximum(np.linalg.norm(b - a, axis=1), 1e-9)
    axis = (b - a) / length[:, None]
    p = v[:, None] - a
    along = (p * axis).sum(2)
    aside = np.sqrt(np.maximum((p * p).sum(2) - along**2, 0)) - radius
    past = np.maximum(-along, along - length)
    outside = np.hypot(np.maximum(aside, 0), np.maximum(past, 0))
    return np.where((aside > 0) | (past > 0), outside, np.maximum(aside, past))


def owners(v, bones):
    """For each point in meters the column of the bone whose flesh is nearest.

    Flesh counts as cylinders, so two bones that meet share out the skin around their joint evenly.
    """
    a, b, radius, column = [], [], [], []
    for i, bone in enumerate(bones.values()):
        for start, end, size in bone.flesh:
            a.append(start), b.append(end), radius.append(size), column.append(i)
    if not a:
        raise ValueError("No bone has flesh")
    column = np.array(column)
    best = np.full((len(v), len(bones)), np.inf)
    for start in range(0, len(v), 100_000):
        part = slice(start, start + 100_000)
        gap = _from_cylinders(v[part], a, b, np.array(radius))
        for i in np.unique(column):
            best[part, i] = gap[:, column == i].min(1)
    return best.argmin(1)


def weigh(f, owner, free, count, soft=1.0, hold=1e3, least=2e-3):
    """Weights, one row per vertex and one column per bone, summing to 1.

    Every vertex moves with its owner, except where free is 1: there the skin shares the movement of the bones around it,
    as evenly as the surface allows. soft from 0 to 1 rounds off where that sharing starts and ends.
    """
    table = Spread(f, len(owner), 1 - np.asarray(free, float), hold)(np.eye(count)[owner])
    table = np.clip(table, 0, 1)
    table += soft * (step(table) - table)
    table[table < least] = 0
    return table / table.sum(1, keepdims=True)


def blur(f, table, amount):
    """Even out weights over the surface. amount is how many edges far, one for all vertices or one each."""
    fixed = 1 / np.maximum(np.asarray(amount, float) ** 2 * np.ones(len(table)), 1e-6)
    table = np.clip(Spread(f, len(table), fixed, hold=6.0)(table), 0, None)
    table[table < 2e-3] = 0
    return table / table.sum(1, keepdims=True)


_LETTER = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}

#: A look for write_model(): the upper and the lower color of the sky, the haze, the two colors of the ground or None, how
#: bright the light from the camera is, and the lamps. Colors are red, green and blue from 0 to 1.
LAND = {
    "sky": ((0.78, 0.84, 0.88), (0.45, 0.56, 0.66)), "haze": (0.62, 0.70, 0.78), "ground": ((0.40, 0.36, 0.30), (0.44, 0.40, 0.335)),
    "headlight": ((0.34, 0.34, 0.35), (0.28, 0.28, 0.28)),
    "lights": (
        'name="sun" mode="track" type="directional" pos="1.2 1.8 3" dir="-.33 -.48 -.81" diffuse=".75 .70 .62" specular=".2 .2 .2" castshadow="true"',
        'name="sky" mode="track" type="directional" pos="-3 -5 8" dir=".3 .5 -.8" diffuse=".16 .18 .21" specular="0 0 0" castshadow="false"',
    ),
}  # fmt: skip


def _numbers(values, digits=5):
    return " ".join(f"{v:.{digits}g}" for v in np.asarray(values, float).ravel())


def write_model(
    path,
    title,
    note,
    bones,
    look=LAND,
    cameras=(),
    frame=((0, 0, 1), 3),
    pack="",
    skins=(),
    keys=(),
    fovy=38,
    shadow=3,
    shadowsize=8192,
    world=(),
    assets=(),
):
    """Save the display model.

    note is a sentence for the reader. frame is the center and extent that the free camera starts from. cameras are
    attributes of <camera>, placed on the first bone. pack is the skin pack's folder beside the model, skins the entries
    of its skin.json and keys the named poses as (name, qpos). fovy is the angle of view from top to bottom, in degrees,
    of the free camera and of those cameras that give none. One in world needs its own. shadow is how far from the
    center the light still casts shadows, in extents. A larger one makes their edges coarser. If it is too small, dark
    dots appear on the ground. shadowsize is the number of pixels on each side of the shadow map. Few make the edges
    coarse. With many, a surface that light grazes gets dark specks from its own shadow.
    world and assets are more lines of XML for <worldbody> and <asset>. A camera that stands in the world travels beside
    the animal when the viewer shows a motion, so evenly that one sees the animal sway.
    """
    (center, extent), out = frame, []
    say = out.append
    shows = "It shows the realistic skin and moves its joints. " if skins else ""
    say(f"<!-- {note}\n     {shows}It is not a physics model: it has no gravity, contacts or motors. -->\n")
    say(f'<mujoco model="{title}">\n  <compiler angle="degree" autolimits="true"/>\n  <option gravity="0 0 0"/>\n')
    say(f'  <statistic center="{_numbers(center)}" extent="{extent:g}"/>\n  <visual>\n')
    say(f'    <global fovy="{fovy:g}" offwidth="1920" offheight="1080" azimuth="-125" elevation="-8"/>\n')
    say(f'    <quality shadowsize="{shadowsize}" offsamples="8"/>\n')
    say(f'    <map znear="0.01" zfar="50" shadowclip="{shadow:g}"/>\n')
    say(f'    <rgba haze="{_numbers(look["haze"])} 1"/>\n')
    ambient, diffuse = look["headlight"]
    say(
        f'    <headlight ambient="{_numbers(ambient)}" diffuse="{_numbers(diffuse)}" specular=".04 .04 .04"/>\n  </visual>\n  <asset>\n'
    )
    high, low = look["sky"]
    say(
        f'    <texture name="sky" type="skybox" builtin="gradient" rgb1="{_numbers(high)}" rgb2="{_numbers(low)}" width="64" height="512"/>\n'
    )
    if look["ground"]:
        a, b = look["ground"]
        say(
            f'    <texture name="earth" type="2d" builtin="checker" rgb1="{_numbers(a)}" rgb2="{_numbers(b)}" width="512" height="512"/>\n'
        )
        say(
            f'    <material name="earth" texture="earth" texrepeat="{_numbers([3 / extent] * 2)}" texuniform="true" specular="0" shininess="0"/>\n'
        )
    for e in skins:
        image = ""
        if "texture" in e:
            say(f'    <texture name="{e["name"]}" type="2d" colorspace="linear" file="{pack}/{e["texture"]}"/>\n')
            image = f'texture="{e["name"]}" '
        say(
            f'    <material name="{e["name"]}" {image}rgba="{_numbers(e["rgba"])}" specular="{e["specular"]:.3g}" shininess="{e["shininess"]:.3g}"/>\n'
        )
    out.extend(f"    {text}\n" for text in assets)
    say("  </asset>\n  <worldbody>\n")
    if look["ground"]:
        say('    <geom name="ground" type="plane" size="0 0 1" material="earth" contype="0" conaffinity="0"/>\n')

    out.extend(f"    {text}\n" for text in world)

    def add(name, depth):
        bone, pad = bones[name], "  " * depth
        offset = np.asarray(bone.at, float) - (np.asarray(bones[bone.parent].at, float) if bone.parent else 0)
        say(f'{pad}<body name="{name}" pos="{_numbers(offset, 6)}">\n')
        if bone.parent is None:
            say(f'{pad}  <freejoint name="root"/>\n')
            out.extend(f"{pad}  <light {text}/>\n" for text in look["lights"])
            view = f' fovy="{fovy:g}"'
            out.extend(f"{pad}  <camera {text}{'' if 'fovy=' in text else view}/>\n" for text in cameras)
        for joint, axis, least, most, *kind in bone.joints:
            axis = _LETTER[axis] if isinstance(axis, str) else np.asarray(axis, float) / np.linalg.norm(axis)
            kind = f'type="{kind[0]}" ' if kind else ""
            say(
                f'{pad}  <joint name="{joint}" {kind}axis="{_numbers(axis)}" range="{least:g} {most:g}" damping="1"/>\n'
            )
        a, b, c = np.square(bone.size)
        inertia = bone.mass / 12 * np.array([b + c, a + c, a + b])
        say(
            f'{pad}  <inertial pos="{_numbers(bone.middle, 4)}" mass="{bone.mass:.4g}" diaginertia="{_numbers(inertia, 4)}"/>\n'
        )
        for child in bones:
            if bones[child].parent == name:
                add(child, depth + 1)
        say(f"{pad}</body>\n")

    for name, bone in bones.items():
        if bone.parent is None:
            add(name, 2)
    say("  </worldbody>\n")
    if skins:
        say("  <deformable>\n")
        out.extend(
            f'    <skin name="{e["name"]}" file="{pack}/{e["file"]}" material="{e["name"]}" group="1"/>\n'
            for e in skins
        )
        say("  </deformable>\n")
    if keys:
        say("  <keyframe>\n")
        out.extend(f'    <key name="{name}" qpos="{_numbers(q)}"/>\n' for name, q in keys)
        say("  </keyframe>\n")
    Path(path).write_text("".join(out) + "</mujoco>\n", encoding="utf-8")


def load(path):
    """A display model. The order of its bodies is that of model.body(1), model.body(2) and so on."""
    return mujoco.MjModel.from_xml_path(str(path))


def names(model):
    """The bodies in MuJoCo's order, which is depth first. Weights must have their columns in this order."""
    return [model.body(i).name for i in range(1, model.nbody)]


def pose(model, turns=None, at=None, turned=None, start=None):
    """Joint positions with some hinges set in radians and slides in meters, and the root placed and turned (a 3 x 3
    rotation)."""
    q = np.array(model.qpos0 if start is None else start)
    if at is not None:
        q[:3] = at
    if turned is not None:
        mujoco.mju_mat2Quat(q[3:7], np.asarray(turned, float).ravel())
    for name, value in (turns or {}).items():
        q[model.joint(name).qposadr[0]] = value
    return q


def camera(name, at, target, angle):
    """The line of a camera for the world of write_model(). at and target are in meters, angle is that of its view."""
    back = np.subtract(at, target)
    right = np.cross((0, 0, 1), back)
    up = np.cross(back, right)
    axes = np.concatenate([right / np.linalg.norm(right), up / np.linalg.norm(up)])
    place, axes = (" ".join(f"{x:.4g}" for x in row) for row in (at, axes))
    return f'<camera name="{name}" pos="{place}" xyaxes="{axes}" fovy="{angle}"/>'


def turn(axis, degrees):
    """A rotation matrix about "x", "y" or "z"."""
    a, i = np.deg2rad(degrees), "xyz".index(axis)
    j, k = (i + 1) % 3, (i + 2) % 3
    m = np.eye(3)
    m[j, j], m[j, k], m[k, j], m[k, k] = np.cos(a), -np.sin(a), np.sin(a), np.cos(a)
    return m


class Reach:
    """Turn some hinges until points and directions fixed to bodies are where they should be."""

    def __init__(self, model, joints):
        self.model, self.data = model, mujoco.MjData(model)
        ids = [model.joint(name).id for name in joints]
        self.at, self.dof, self.range = model.jnt_qposadr[ids], model.jnt_dofadr[ids], model.jnt_range[ids]

    def __call__(self, q, points=(), directions=(), rest=None, stay=1e-3, rounds=80, good=1e-5):
        """points are (body, place on the body, place in the world, weight), directions (body, axis, axis, weight).

        A place on the body is given as it lies in the rest pose, from the body's joint. rest is the pose that the hinges
        prefer when several would do, stay how strongly. Returns the pose and the largest miss, times its weight.
        """
        m, d, q = self.model, self.data, np.array(q, float)
        rest = q[self.at].copy() if rest is None else np.asarray(rest, float)
        points = [(m.body(b).id, np.asarray(p, float), np.asarray(w, float), k) for b, p, w, k in points]
        directions = [(m.body(b).id, np.asarray(p, float), np.asarray(w, float), k) for b, p, w, k in directions]
        jacp, jacr, damp, last = np.empty((3, m.nv)), np.empty((3, m.nv)), 1e-3, np.inf
        best = q.copy()
        for _ in range(rounds):
            d.qpos[:] = q
            mujoco.mj_kinematics(m, d)
            mujoco.mj_comPos(m, d)
            miss, slope = [], []
            for body, place, goal, weight in points:
                now = d.xpos[body] + d.xmat[body].reshape(3, 3) @ place
                mujoco.mj_jac(m, d, jacp, jacr, now, body)
                miss.append(weight * (goal - now)), slope.append(weight * jacp[:, self.dof])
            for body, axis, goal, weight in directions:
                now = d.xmat[body].reshape(3, 3) @ axis
                mujoco.mj_jac(m, d, jacp, jacr, d.xpos[body], body)
                miss.append(weight * (goal - now)), slope.append(weight * np.cross(jacr[:, self.dof].T, now).T)
            e, j = np.concatenate(miss), np.vstack(slope)
            pull = stay * (rest - q[self.at])
            total = e @ e + pull @ pull
            if total < last:
                best, last, damp = q.copy(), total, max(damp / 3, 1e-7)
                keep = e, j, pull
            else:
                damp, q = damp * 4, best.copy()
                e, j, pull = keep
            if np.abs(e).max() < good or damp > 1e6:
                break
            a = j.T @ j + (damp + stay**2) * np.eye(len(self.dof))
            move = np.linalg.solve(a, j.T @ e + stay * pull)
            q[self.at] = np.clip(q[self.at] + np.clip(move, -0.35, 0.35), *self.range.T)
        d.qpos[:] = best
        mujoco.mj_kinematics(m, d)
        misses = [weight * np.abs(d.xpos[b] + d.xmat[b].reshape(3, 3) @ p - w).max() for b, p, w, weight in points]
        misses += [weight * np.abs(d.xmat[b].reshape(3, 3) @ p - w).max() for b, p, w, weight in directions]
        return best, max(misses)


def push(model, poses, travel, seconds):
    """Where the ground has to push so that this loop is possible, and where the center of mass is, both over time.

    poses has one row per frame, travel is the way of one loop and seconds the time between two frames. Everything
    counts: the weight of all parts, their acceleration and the change of their spin.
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


def sweep(model, along=None, together=None, count=SWEEP_FRAMES):
    """Every joint in turn from rest to both limits and back, in count frames. along(joint, amount from -1 to 1) moves
    others with it.

    together names joints that move at the same time, as {label: [joint, ...]}. It keeps the sweep of an animal with many
    joints alike short, such as the arms of an octopus. A minus before a joint's name lets it go the other way. Every
    joint has to be in it.
    """
    joints = [model.joint(j).name for j in np.flatnonzero(model.jnt_type != mujoco.mjtJoint.mjJNT_FREE)]
    together = {name: [name] for name in joints} if together is None else together
    grouped = [name.removeprefix("-") for group in together.values() for name in group]
    if missing := set(joints).symmetric_difference(grouped):
        raise ValueError(f"The groups of the sweep do not fit the joints of the model: {', '.join(sorted(missing))}")
    poses = [model.qpos0.copy()]
    for label, group in together.items():
        ids = [model.joint(name.removeprefix("-")).id for name in group]
        ways = np.array([-1 if name.startswith("-") else 1 for name in group])
        at, (low, high) = model.jnt_qposadr[ids], model.jnt_range[ids].T
        for phase in np.sin(np.arange(1, count + 1) * 2 * np.pi / count):
            q = pose(model, along(label, phase) if along else {})
            q[at] += phase * ways * np.where(phase * ways > 0, high, -low)
            poses.append(q)
    return np.array(poses), list(together)


def frames(model, poses):
    """World position and rotation of every body in each pose."""
    data = mujoco.MjData(model)
    at, turned = np.empty((len(poses), model.nbody - 1, 3)), np.empty((len(poses), model.nbody - 1, 4))
    for i, q in enumerate(poses):
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        at[i], turned[i] = data.xpos[1:], data.xquat[1:]
    return at, turned


def inside(model, poses, labels, leeway=0.01, tell=True):
    """Stop if a joint leaves its range in one of these poses. With tell, print the five that come closest to a limit.

    labels are what to call each pose. leeway is in degrees, and in mm for a joint that slides. It lets rounding pass,
    because some joints rest right at a limit.
    """
    ids = np.flatnonzero(model.jnt_type != mujoco.mjtJoint.mjJNT_FREE)
    slides, (low, high) = model.jnt_type[ids] == mujoco.mjtJoint.mjJNT_SLIDE, model.jnt_range[ids].T
    at = np.asarray(poses)[:, model.jnt_qposadr[ids]]
    room = np.minimum(at - low, high - at) * np.where(slides, 1000, 180 / np.pi)
    worst, room = room.argmin(0), room.min(0)
    order = room.argsort()

    def told(i):
        unit = "mm" if slides[i] else "degrees"
        return f"{model.joint(ids[i]).name} {abs(room[i]):.2f} {unit} ({labels[worst[i]]})"

    if out := [told(i) for i in order if not room[i] >= -leeway]:  # NaN is not inside either.
        raise ValueError(f"Joints outside their range, and by how much: {', '.join(out)}")
    if tell:
        print(f"the least room to a limit: {', '.join(told(i) for i in order[:5])}")


def write_rig(folder, model, motion, way, species, size, name="walk", along=None, together=None, fps=FPS, stills=None):
    """Save NAME.npz with the motion for MuJoCo, and rig.npz with the skeleton and its animations for Blender.

    motion is one loop with one pose per row, fps of them for a second, and way is how far forward it goes, in meters,
    less than 0 for an animal that moves toward -x.
    NAME.npz ends with the first pose again, that much farther on, so everyone can see that the loop closes and where.
    along and together are those of sweep(). stills has more poses that must keep to the limits of the joints, as
    {name: pose}.
    """
    inside(model, motion, [f"frame {i} of the {name}" for i in range(len(motion))])
    if stills:  # Apart, because a pose at rest may be meant to lie right at a limit.
        inside(model, [*stills.values()], [*stills])
    count = round(SWEEP_FRAMES * fps / FPS)
    poses, joints = sweep(model, along, together, count)
    if along:  # What goes along must not leave its range either. Nothing is saved before that is known.
        called = ["rest", *(f"frame {k} of the tour of {label}" for label in joints for k in range(count))]
        inside(model, poses, called, tell=False)
    folder, closed = Path(folder), np.vstack([motion, motion[0]])
    closed[-1, 0] += way
    np.savez_compressed(folder / f"{name}.npz", qpos=closed, times=np.arange(len(closed)) / fps)
    (clip_pos, clip_quat), (motion_pos, motion_quat) = frames(model, poses), frames(model, motion)
    meta = {
        "schema": "mesozoic.skin-rig/v1", "species": species, "embodiment": "anatomical", "size": size, "fps": fps,
        "bodies": names(model), "parents": (model.body_parentid[1:] - 1).tolist(),
        "materials": [], "clip_joints": joints, "clip_frames_per_joint": count,
    }  # fmt: skip
    np.savez_compressed(
        folder / "rig.npz", meta=json.dumps(meta), body_pos=clip_pos[0], body_quat=clip_quat[0],
        clip_pos=clip_pos, clip_quat=clip_quat, motion_pos=motion_pos, motion_quat=motion_quat,
    )  # fmt: skip
    return meta
