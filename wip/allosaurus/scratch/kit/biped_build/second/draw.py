"""draw.py FOLDER: pictures and plots of what look.py measured."""
import sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
out = Path(sys.argv[1]); d = np.load(out / "look.npz")
names, hinge = d["names"].tolist(), d["hinge"].tolist()
pos, mat, push, mid, hip, sk, pitch, yaw, ang, even, ipos, par, table = (d[k] for k in "pos mat push mid hip sk pitch yaw ang even ipos par table".split())
feet = {"left": d["feet_left"], "right": d["feet_right"]}
frames, fps, n = int(d["frames"]), int(d["fps"]), len(pos)
at = {x: i for i, x in enumerate(names)}
chain = {b: par[i] for i, b in enumerate(names)}
def draw(ax, i, view):
    a, z = (0, 2) if view == "side" else (1, 2)
    c = {"left": "#1f6fd6", "right": "#d9541e"}
    off = hip[i] * (1, 0, 0)
    order = [b for b in names if b.startswith("right")] + [b for b in names if not b.startswith(("left", "right"))] + [b for b in names if b.startswith("left")]
    for b in order:
        k = at[b]; p0 = pos[i, k] - off
        kids = [j for j in range(len(names)) if chain[names[j]] == k]
        col = c.get(b.split("_")[0], "#555")
        width = {"thigh": 13, "shin": 8, "foot": 6, "toe": 4, "tip": 3}.get(b.split("_")[1] if "_" in b and b.split("_")[0] in c else "", 5)
        if b == "trunk":
            e = 2 * ipos[at[b]]  # the trunk as an oval
            th = np.linspace(0, 2 * np.pi, 60); o3 = np.zeros((60, 3)); o3[:, 0] = 0.40 + 0.95 * np.cos(th) if view == "side" else 0.4
            if view != "side": o3[:, 1] = 0.31 * np.cos(th)
            o3[:, 2] = -0.10 + 0.47 * np.sin(th); w3 = o3 @ mat[i, k].T + p0
            ax.fill(w3[:, a], w3[:, z], color="#999", zorder=1, alpha=.8)
            continue
        ends = [pos[i, j] - off for j in kids if names[j].split("_")[0] in ("neck", "skull", "tail") or b.split("_")[0] in c]
        if not kids:
            e = mat[i, k] @ (2 * ipos[at[b]]); ends = [p0 + e]
        for e in ends:
            ax.plot([p0[a], e[a]], [p0[z], e[z]], color=col, lw=width, solid_capstyle="round", zorder=3 if b.startswith("left") else 2 if not b.startswith("right") else 1.5)
    for side in ("left", "right"):
        p = feet[side][i] - off
        ax.plot(p[:, a], p[:, z], ",", color=c[side], zorder=4)
    ax.axhline(0, color="k", lw=0.8); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    if view == "side": ax.set_xlim(-2.4, 2.9); ax.set_ylim(-0.05, 2.6)
    else: ax.set_xlim(-0.8, 0.8); ax.set_ylim(-0.05, 2.6)
moments = np.linspace(0, frames, 8, endpoint=False).astype(int)
fig, axes = plt.subplots(2, 4, figsize=(22, 11))
for ax, i in zip(axes.ravel(), moments): draw(ax, i, "side"); ax.set_title(f"frame {i}: {i / frames:.2f} of the stride")
fig.tight_layout(); fig.savefig(out / "side.png", dpi=70); plt.close(fig)
fig, axes = plt.subplots(1, 8, figsize=(24, 5.6))
for ax, i in zip(axes.ravel(), moments): draw(ax, i, "front"); ax.set_title(f"{i / frames:.2f}"); ax.invert_xaxis()
fig.tight_layout(); fig.savefig(out / "front.png", dpi=70); plt.close(fig)
sec = np.arange(n) / fps
fig, axes = plt.subplots(8, 1, figsize=(13, 24), sharex=True)
for side, col in (("left", "#1f6fd6"), ("right", "#d9541e")):
    p = feet[side]; axes[0].plot(sec, 1000 * p[..., 2].min(1), color=col, label=side)
    own = lambda b: table[:, names.index(f"left_{b}")] == 1
    axes[1].plot(sec, 1000 * p[:, own("toe_3"), 2].min(1), color=col); axes[1].plot(sec, 1000 * p[:, own("tip_3"), 2].min(1), color=col, lw=.8, ls="--")
axes[0].set_title("lowest place of each foot, mm"); axes[1].set_title("lowest place under the first (full) and last bone of the middle toe, mm")
axes[2].plot(sec, 1000 * (hip[:, 2] - hip[:, 2].mean()), label="hips"); axes[2].plot(sec, 1000 * (mid[:, 2] - mid[:, 2].mean()), label="weight"); axes[2].plot(sec, 1000 * (sk[:, 2] - sk[:, 2].mean()), label="head"); axes[2].set_title("height, mm from the mean"); axes[2].legend()
axes[3].plot(sec, 1000 * mid[:, 1], label="weight"); axes[3].plot(sec, 1000 * push[:, 1], label="push"); axes[3].plot(sec, 1000 * sk[:, 1], label="head"); axes[3].plot(sec, 1000 * hip[:, 1], label="hips"); axes[3].set_title("aside, mm"); axes[3].legend()
axes[4].plot(sec, 1000 * (mid[:, 0] - even[:, 0]), label="weight"); axes[4].plot(sec, 1000 * (push[:, 0] - even[:, 0]), label="push"); axes[4].plot(sec, 1000 * (hip[:, 0] - even[:, 0]), label="hips"); axes[4].set_title("ahead of the even way, mm"); axes[4].legend()
for name in ("left_thigh_swing", "left_shin_knee", "left_foot_ankle", "left_toe_3_bend", "left_tip_3_bend", "left_toe_2_bend", "left_tip_2_bend"):
    axes[5].plot(sec, ang[:, hinge.index(name)], label=name)
axes[5].legend(ncol=4, fontsize=7); axes[5].set_title("joints of the left leg, degrees")
for name in ("left_thigh_spread", "left_thigh_turn", "left_foot_tilt", "left_foot_turn"):
    if name in hinge: axes[6].plot(sec, ang[:, hinge.index(name)], label=name)
axes[6].legend(ncol=4, fontsize=7); axes[6].set_title("joints of the left leg, degrees")
for name in ("tail_1_yaw", "tail_5_yaw", "tail_10_yaw"): axes[7].plot(sec, ang[:, hinge.index(name)], label=name)
axes[7].plot(sec, pitch - pitch.mean(), label="pitch of the head in space"); axes[7].plot(sec, yaw, label="yaw of the head"); axes[7].legend(ncol=5, fontsize=7); axes[7].set_title("tail and head, degrees")
for ax in axes: ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(out / "plots.png", dpi=62); plt.close(fig)
