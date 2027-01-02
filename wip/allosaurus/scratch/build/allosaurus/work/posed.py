"""posed.py: the finished meshes in a pose of the trial rig. Animal(form, rig)(turns) -> meshes for clay_page, in mm."""
import sys
from pathlib import Path
A = Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt")
sys.path[:0] = ["/home/user/mesozoic-skins/tools", str(A)]
import mujoco, numpy as np
from sculptkit import rig
COLORS = {"hide": (0.33, 0.30, 0.265), "mouth": (0.34, 0.17, 0.15), "teeth": (0.46, 0.42, 0.33), "claws": (0.21, 0.165, 0.12), "crests": (0.30, 0.26, 0.21), "eyes": (0.04, 0.032, 0.025)}


class Animal:
    def __init__(self, form, trial):
        d, r = np.load(form), np.load(trial)
        self.names = [str(n) for n in r["names"]]
        self.mesh = {n: (d[f"{n}_v"].astype(float) / 1000, d[f"{n}_f"], r[f"{n}_w"].astype(float)) for n in COLORS if f"{n}_v" in d and f"{n}_w" in r}
        self.model = rig.load(Path(trial).with_suffix(".xml")); self.data = mujoco.MjData(self.model)
        self.ids = [self.model.body(n).id for n in self.names]
        mujoco.mj_kinematics(self.model, self.data); self.rest = self.data.xpos[self.ids].copy()
        self.home = self.data.qpos.copy()

    def angles(self, turns):
        """qpos for {joint: degrees}; a name without a side turns both, the right one as a mirror image."""
        q = self.home.copy()
        for name, x in turns.items():
            if name in ("up", "ahead", "aside"):
                q[{"ahead": 0, "aside": 1, "up": 2}[name]] += x; continue
            for full, sign in ((name, 1), (f"left_{name}", 1), (f"right_{name}", -1)):
                try: j = self.model.joint(full)
                except KeyError: continue
                flip = sign if full.startswith("right") and not any(full.endswith(k) for k in ("swing", "elbow", "wrist", "bend", "knee", "ankle", "curl")) else 1
                low, high = np.degrees(j.range)
                if not low - 1e-6 <= flip * x <= high + 1e-6: print(f"  {full} {flip * x} lies outside {low:.0f} to {high:.0f}")
                q[j.qposadr[0]] = np.deg2rad(flip * x)
        return q

    def places(self, v, w, q):
        self.data.qpos[:] = q; mujoco.mj_kinematics(self.model, self.data)
        out = np.zeros_like(v)
        for i, body in enumerate(self.ids):
            use = w[:, i] > 0
            out[use] += w[use, i, None] * (self.data.xpos[body] + (v[use] - self.rest[i]) @ self.data.xmat[body].reshape(3, 3).T)
        return out

    def __call__(self, turns=None, q=None, only=None):
        q = self.angles(turns or {}) if q is None else q
        return {n: (1000 * self.places(v, w, q), f, COLORS[n]) for n, (v, f, w) in self.mesh.items() if only is None or n in only}
