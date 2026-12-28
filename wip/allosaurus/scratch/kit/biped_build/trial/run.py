"""Make the walk of the stick model, save it, and measure what can go wrong."""

import sys
import time
from pathlib import Path

import mujoco
import numpy as np

import stick
from sculptkit import biped, rig
from table import WALK

HERE = Path(__file__).parent
SOLE = 0.03


def feet(model, poses):
    """For every frame the lowest point of each bone of each foot, and where a mark on the sole of each toe bone is."""
    data, skin, low, marks = mujoco.MjData(model), stick.skin(), {}, {}
    at = {name: np.array(b.at) for name, b in stick.bones().items()}
    for i, q in enumerate(poses):
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        for side, way in (("left", 1), ("right", -1)):
            for bone, v in skin.items():
                name = f"{side}_{bone}"
                p = v * (1, way, 1) - at[name]
                b = model.body(name).id
                z = data.xpos[b] + p @ data.xmat[b].reshape(3, 3).T
                low.setdefault(name, []).append(z[:, 2].min())
                near = z[:, 2] < z[:, 2].min() + 2e-3
                marks.setdefault(name, []).append((*z[near].mean(0)[:2], *(data.xpos[b])))
    return {k: np.array(x) for k, x in low.items()}, {k: np.array(x) for k, x in marks.items()}


def slides(model, poses, side, down):
    """How far the skin that touches the ground moves from one frame to the next, in mm, for each bone of the foot."""
    data, skin, out = mujoco.MjData(model), stick.skin(), {}
    at, way = {name: np.array(b.at) for name, b in stick.bones().items()}, 1 if side == "left" else -1
    for bone, v in skin.items():
        name, before, moves = f"{side}_{bone}", None, []
        p, b = v * (1, way, 1) - at[name], model.body(name).id
        for i, q in enumerate(poses):
            data.qpos[:] = q
            mujoco.mj_kinematics(model, data)
            now = data.xpos[b] + p @ data.xmat[b].reshape(3, 3).T
            if before is not None and down[i] and down[i - 1]:
                touch = (now[:, 2] < 3e-3) & (before[:, 2] < 3e-3)
                moves.append(1000 * np.linalg.norm((now - before)[touch, :2], axis=1).mean() if touch.any() else 0)
            else:
                moves.append(np.nan)
            before = now
        out[bone] = np.array(moves)
    return out


def main():
    out = HERE / (sys.argv[1] if len(sys.argv) > 1 else "one")
    out.mkdir(exist_ok=True)
    bones = stick.bones()
    rig.write_model(out / "stick.xml", "stick", "A stick model for a trial.", bones)
    model = rig.load(out / "stick.xml")
    start = time.time()
    walk = biped.Walk(model, bones, stick.NAMES, WALK, stick.skin(), SOLE)
    print(f"mass {model.body_mass.sum():.0f} kg, center of mass {walk.center(model.qpos0).round(3)}")
    poses = walk()
    print(f"{len(poses)} frames in {time.time() - start:.1f} s")
    way = WALK["stride"] * WALK["strides"]
    push, middle = rig.push(model, poses, (way, 0, 0), 1 / rig.FPS)
    low, marks = feet(model, poses)
    np.savez(out / "walk.npz", qpos=poses, push=push, middle=middle, goal=walk.push(0), **{f"low_{k}": v for k, v in low.items()})
    rig.inside(model, poses, [f"frame {i}" for i in range(len(poses))])
    ids = [j for j in range(model.njnt) if model.jnt_type[j] != mujoco.mjtJoint.mjJNT_FREE]
    around = np.vstack([poses[-1:], poses, poses[:1]])[:, model.jnt_qposadr[ids]]
    speed, jerk = np.degrees(np.diff(around, axis=0)), np.degrees(np.diff(around, 2, axis=0))
    for label, x in (("largest step of a joint between two frames", speed), ("largest change of that step", jerk)):
        order = np.abs(x).max(0).argsort()[::-1][:7]
        print(label, ", ".join(f"{model.joint(ids[j]).name} {np.abs(x[:, j]).max():.1f} at {np.abs(x[:, j]).argmax()}" for j in order))
    for foot, (_, _, _, down) in walk.courses.items():
        side = foot.split("_")[0]
        lowest = np.min([low[f"{side}_{b}"] for b in stick.skin()], 0)
        print(foot, f"lowest while down {1000 * lowest[down].min():.1f} to {1000 * lowest[down].max():.1f} mm, in the air {1000 * lowest[~down].min():.1f} to {1000 * lowest[~down].max():.1f} mm")
        for bone, moves in slides(model, poses, side, down).items():
            first = np.flatnonzero(down & ~np.roll(down, 1))[1]
            one = moves[first : first + int(np.argmin(down[first:]))]
            print(f"  {bone:7} lowest {1000 * low[f'{side}_{bone}'][down].min():6.1f} mm; slides in all {np.nansum(one):5.1f} mm in a step, most {np.nanmax(one):4.1f} in a frame")
    v = np.gradient(middle[:, 0], 1 / rig.FPS)
    print(f"center of mass: speed {v[1:-1].min():.2f} to {v[1:-1].max():.2f} m/s, sways {1000 * np.ptp(middle[:, 1]):.0f} mm, rises {1000 * np.ptp(middle[:, 2]):.0f} mm")
    return model, walk, poses


if __name__ == "__main__":
    main()
