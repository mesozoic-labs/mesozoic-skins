"""Poses of the animal from rigging.py as it stands: numbers and pictures."""
import sys, time
from pathlib import Path
R = Path("/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus")
sys.path[:0] = [str(R / "dev/tools"), str(R / "dev/allosaurus_fragilis/sculpt"), str(R.parents[1] / "verify")]
import mujoco, numpy as np
import rigging, skeleton
from sculptkit import rig
FORM = R.parents[1] / "review/allosaurus/form_A/build/form.npz"
MESHES = ("hide", "mouth", "teeth", "claws", "crests", "eyes")
COLORS = {"hide": (0.62, 0.58, 0.52), "mouth": (0.60, 0.33, 0.30), "teeth": (0.88, 0.83, 0.70), "claws": (0.33, 0.27, 0.21), "crests": (0.55, 0.48, 0.40), "eyes": (0.08, 0.07, 0.06)}


def form(path=FORM):
    with np.load(path) as d:
        made = {n: (d[f"{n}_v"].astype(float) / 1000, d[f"{n}_f"]) for n in MESHES}
        return made, {n: d[f"{n}_jaw"] for n in ("hide", "mouth", "teeth")}


class Poser:
    """Bones in a pose. q from {joint: degrees}; a name without a side turns both, the right one as a mirror image."""
    def __init__(self, bones):
        self.bones, self.names = bones, list(bones)
        path = R / "build/poser.xml"
        loaded = bones if all(b.mass for b in bones.values()) else {n: __import__("dataclasses").replace(b, mass=1.0, size=(.1, .1, .1)) for n, b in bones.items()}
        rig.write_model(path, "allosaurus_fragilis", "Bones.", loaded)
        self.model = rig.load(path); self.data = mujoco.MjData(self.model)
        self.ids = [self.model.body(n).id for n in self.names]
        mujoco.mj_kinematics(self.model, self.data); self.rest = self.data.xpos[self.ids].copy(); self.home = self.data.qpos.copy()

    def q(self, turns):
        q = self.home.copy()
        for name, x in turns.items():
            if name in ("ahead", "aside", "up"): q[("ahead", "aside", "up").index(name)] += x; continue
            if name == "pitch":
                turn = np.zeros(4); mujoco.mju_axisAngle2Quat(turn, np.array((0, 1.0, 0)), np.deg2rad(x)); q[3:7] = turn; continue
            found = 0
            for full, sign in ((name, 1), (f"left_{name}", 1), (f"right_{name}", -1)):
                try: j = self.model.joint(full)
                except KeyError: continue
                found += 1
                flip = sign if full.startswith("right") and not full.startswith(name) and not full.endswith(("swing", "elbow", "wrist", "bend", "knee", "ankle", "curl")) else 1
                low, high = np.degrees(j.range)
                if not low - .01 <= flip * x <= high + .01: print(f"  ! {full} {flip * x:.1f} lies outside {low:.1f} to {high:.1f}")
                q[j.qposadr[0]] = np.deg2rad(flip * x)
            if not found: raise KeyError(name)
        return q

    def frames(self, q):
        self.data.qpos[:] = q; mujoco.mj_kinematics(self.model, self.data)
        turn = self.data.xmat[self.ids].reshape(-1, 3, 3).copy()
        return turn, self.data.xpos[self.ids] - np.einsum("bij,bj->bi", turn, self.rest)

    def places(self, v, w, q):
        turn, shift = self.frames(q)
        m = w @ np.concatenate([turn.reshape(-1, 9), shift], 1)
        return np.einsum("nij,nj->ni", m[:, :9].reshape(-1, 3, 3), v) + m[:, 9:]


def strain(v, f, w, now, turn):
    """For each triangle: area, largest and smallest stretch, and whether it looks the other way than its bone."""
    a, b = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; c, d = now[f[:, 1]] - now[f[:, 0]], now[f[:, 2]] - now[f[:, 0]]
    n, m = np.cross(a, b), np.cross(c, d); area = np.linalg.norm(n, axis=1) / 2
    owner = (w[f[:, 0]] + w[f[:, 1]] + w[f[:, 2]]).argmax(1)
    folded = (np.einsum("nij,nj->ni", turn[owner], n) * m).sum(1) < 0
    g0, g1 = [(a * a).sum(1), (a * b).sum(1), (b * b).sum(1)], [(c * c).sum(1), (c * d).sum(1), (d * d).sum(1)]
    det0 = np.maximum(g0[0] * g0[2] - g0[1] ** 2, 1e-30)
    trace, det = (g0[2] * g1[0] - 2 * g0[1] * g1[1] + g0[0] * g1[2]) / det0, np.maximum(g1[0] * g1[2] - g1[1] ** 2, 0) / det0
    root = np.sqrt(np.maximum(trace**2 / 4 - det, 0))
    return area, np.sqrt(np.maximum(trace / 2 + root, 0)), np.sqrt(np.maximum(trace / 2 - root, 0)), folded
