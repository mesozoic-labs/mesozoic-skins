"""Pictures of the walk of the stick model from the side and the front, and plots. Run with a Python that has matplotlib."""
import os
os.environ.setdefault("MUJOCO_GL", "egl")
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
LEFT, RIGHT, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
FPS = 24


def solid(folder):
    """The stick model with a capsule for every bone."""
    spec = mujoco.MjSpec.from_file(str(folder / "stick.xml"))
    def rod(name, end, radius, color, start=(0, 0, 0)):
        spec.body(name).add_geom(type=mujoco.mjtGeom.mjGEOM_CAPSULE, fromto=[*start, *end], size=[radius, 0, 0], rgba=color, contype=0, conaffinity=0)
    def egg(name, at, size, color, quat=(1, 0, 0, 0)):
        spec.body(name).add_geom(type=mujoco.mjtGeom.mjGEOM_ELLIPSOID, pos=at, size=size, rgba=color, quat=quat, contype=0, conaffinity=0)
    model = mujoco.MjModel.from_xml_path(str(folder / "stick.xml"))
    def off(a, b):
        d = mujoco.MjData(model); mujoco.mj_kinematics(model, d)
        return d.xpos[model.body(b).id] - d.xpos[model.body(a).id]
    skin, blue, orange = (0.62, 0.60, 0.52, 1), (0.145, 0.49, 0.88, 1), (0.957, 0.447, 0.188, 1)
    egg("trunk", (0.45, 0, -0.08), (0.85, 0.27, 0.40), skin)
    rows = [f"neck_{i}" for i in range(1, 5)] + ["skull"]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        rod(a, off(a, b), 0.17 - 0.015 * i, skin)
    rod("skull", (0.72, 0, -0.15), 0.09, skin); egg("skull", (0.25, 0, -0.03), (0.33, 0.13, 0.17), skin)
    tail = [f"tail_{i}" for i in range(1, 11)]
    for i, a in enumerate(tail):
        rod(a, (-0.36, 0, 0) if i < 9 else (-0.45, 0, 0), 0.20 * (1 - i / 11) ** 1.2 + 0.02, skin)
    for side, color in (("left", blue), ("right", orange)):
        for a, b, r in (("thigh", "shin", 0.12), ("shin", "foot", 0.075), ("foot", "toe_3", 0.05)):
            rod(f"{side}_{a}", off(f"{side}_{a}", f"{side}_{b}"), r, color)
        way = 1 if side == "left" else -1
        for toe, points in (("3", 0), ("2", -18), ("4", 22)):
            rod(f"{side}_toe_{toe}", off(f"{side}_toe_{toe}", f"{side}_tip_{toe}"), 0.036, color)
            length = {"3": 0.198, "2": 0.135, "4": 0.135}[toe]
            c, s = np.cos(np.deg2rad(points)), way * np.sin(np.deg2rad(points))
            rod(f"{side}_tip_{toe}", (length * c, length * s, -0.012), 0.024, color)
    return spec.compile()


def pictures(folder, model, poses, frames, name):
    height, width = 420, 620
    model.vis.global_.offwidth, model.vis.global_.offheight = width, height
    data, renderer = mujoco.MjData(model), mujoco.Renderer(model, height, width)
    rows = []
    for azimuth, far, aim in ((90, 6.6, (0.0, 0, 1.15)), (180, 4.6, (0.6, 0, 1.15))):
        row = []
        for i in frames:
            data.qpos[:] = poses[i]
            mujoco.mj_forward(model, data)
            cam = mujoco.MjvCamera()
            cam.lookat[:] = np.array(aim) + (poses[i][0], 0, 0)
            cam.distance, cam.azimuth, cam.elevation = far, azimuth, -4
            renderer.update_scene(data, cam)
            image = Image.fromarray(renderer.render())
            ImageDraw.Draw(image).text((8, 8), f"frame {i}", fill=(20, 20, 20))
            row.append(image)
        rows.append(row)
    half = len(frames) // 2
    sheet = Image.new("RGB", (half * width, 4 * height))
    for r, row in enumerate(rows):
        for k, image in enumerate(row):
            sheet.paste(image, ((k % half) * width, (2 * r + k // half) * height))
    sheet.save(folder / name)


def plots(folder, z, down):
    q, push, middle, goal = (z[k] for k in ("qpos", "push", "middle", "goal"))
    t = np.arange(len(q)) / FPS
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "text.color": INK})
    fig, axes = plt.subplots(5, 1, figsize=(12, 15), constrained_layout=True)
    def dress(ax, title):
        ax.set_title(title, loc="left", fontsize=10); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax = axes[0]
    for side, color in (("left", LEFT), ("right", RIGHT)):
        low = 1000 * np.min([z[k] for k in z.files if k.startswith(f"low_{side}")], 0)
        ax.plot(t, low, color=color, lw=2, label=f"{side} foot")
    ax.legend(frameon=False, loc="upper right"); ax.set_ylabel("mm"); dress(ax, "Lowest point of each foot over the ground")
    ax = axes[1]
    for side, color in (("left", LEFT), ("right", RIGHT)):
        ax.plot(t, 1000 * z[f"low_{side}_foot"], color=color, lw=2, label=f"{side} pad behind the toes")
        ax.plot(t, 1000 * z[f"low_{side}_tip_3"], color=color, lw=1, alpha=0.5)
    ax.set_ylabel("mm"); ax.legend(frameon=False, loc="upper right"); dress(ax, "Lowest point of the pad (thick) and of the tip of the middle toe (thin)")
    ax = axes[2]
    ax.plot(t, 1000 * (q[:, 2] - q[:, 2].mean()), color=LEFT, lw=2, label="hips"); ax.plot(t, 1000 * (middle[:, 2] - middle[:, 2].mean()), color=RIGHT, lw=2, label="center of mass")
    ax.set_ylabel("mm from the mean"); ax.legend(frameon=False, loc="upper right"); dress(ax, "Height of hips and center of mass")
    ax = axes[3]
    ax.plot(t, 1000 * middle[:, 1], color=LEFT, lw=2, label="center of mass"); ax.plot(t, 1000 * push[:, 1], color=RIGHT, lw=2, label="where the ground pushes"); ax.plot(t, 1000 * goal[:, 1], color=INK, lw=0.8, label="where it should")
    ax.set_ylabel("mm to the left"); ax.legend(frameon=False, loc="upper right"); dress(ax, "Seen from above, aside")
    ax = axes[4]; even = np.linspace(0, q[-1, 0] - q[0, 0], len(q)) + q[0, 0]
    ax.plot(t, 1000 * (middle[:, 0] - even), color=LEFT, lw=2, label="center of mass"); ax.plot(t, 1000 * (push[:, 0] - even), color=RIGHT, lw=2, label="where the ground pushes")
    ax.set_ylabel("mm ahead of the hips' even way"); ax.set_xlabel("seconds"); ax.legend(frameon=False, loc="upper right"); dress(ax, "Seen from above, ahead")
    for ax in axes:
        ax.set_xlim(0, t[-1])
    fig.savefig(folder / "plots.png", dpi=80); plt.close(fig)


def joints(folder, model, z, frames=48):
    """The courses of the joints of the left leg and foot over the first stride, and of neck and tail."""
    q = z["qpos"]; t = np.arange(len(q))
    groups = {
        "Leg": ("left_thigh_swing", "left_shin_knee", "left_foot_ankle"),
        "Leg, aside": ("left_thigh_spread", "left_thigh_turn", "left_foot_tilt"),
        "Roots of the toes": ("left_toe_3_bend", "left_toe_2_bend", "left_toe_4_bend"),
        "Tips of the toes": ("left_tip_3_bend", "left_tip_2_bend", "left_tip_4_bend"),
        "Neck and head, up and down": ("neck_1_pitch", "neck_4_pitch", "skull_pitch"),
        "Neck and head, aside": ("neck_1_yaw", "neck_4_yaw", "skull_yaw"),
        "Tail, aside": ("tail_1_yaw", "tail_5_yaw", "tail_10_yaw"),
        "Tail, up and down": ("tail_1_pitch", "tail_5_pitch", "tail_10_pitch"),
    }
    fig, axes = plt.subplots(4, 2, figsize=(15, 13), constrained_layout=True)
    for ax, (title, names) in zip(axes.ravel(), groups.items()):
        for name, color in zip(names, (LEFT, RIGHT, "#00b894")):
            ax.plot(t, np.degrees(q[:, model.joint(name).qposadr[0]]), color=color, lw=2, marker="o", ms=2.5, label=name.removeprefix("left_"))
        ax.set_title(title, loc="left", fontsize=10); ax.grid(color=GRID, lw=0.8); ax.legend(frameon=False, fontsize=8); ax.set_ylabel("degrees")
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.savefig(folder / "joints.png", dpi=75); plt.close(fig)


if __name__ == "__main__":
    folder = HERE / (sys.argv[1] if len(sys.argv) > 1 else "one")
    z, model = np.load(folder / "walk.npz"), solid(folder)
    pictures(folder, model, z["qpos"], range(0, 48, 6), "eight.png")
    plots(folder, z, None)
    joints(folder, model, z)
    print("written", *sorted(p.name for p in folder.glob("*.png")))
