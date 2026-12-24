"""The two lifts pinned in test_keuppia_hydrodynamics.py:28-29. usage: tow.py REPO"""
import sys, os
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.swim import load_swimmer
from examples.keuppia_levante.validate_jet import lift
m = load_swimmer(); d = mujoco.MjData(m); d.qvel[:3] = 0.02 * np.array([1, 0, -1]) / np.sqrt(2); mujoco.mj_forward(m, d)
native, unit = lift(m, d); k = m.geom("mantle").id
print("native", f"{native[:,2].sum():.7e}", "of which mantle", f"{native[k,2]:.7e}", "| normalized", f"{unit[:,2].sum():.7e}", "of which mantle", f"{unit[k,2]:.7e}")
small = m.geom_fluid[:, 9:12]; print("virtual inertias between 0 and 1.5e-12:", int(((small > 0) & (small < 1.5e-12)).sum()))
