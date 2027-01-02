"""finalpack.py : packs what make.py rig has written (out/) in plain colors, with the sources of the repository: build/final/."""
import sys
sys.path.insert(0, "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"); sys.path.insert(0, "/home/user/mesozoic-skins/tools"); sys.path.insert(1, "/tmp/claude-0/s/175075497205/scratchpad/verify"); sys.dont_write_bytecode = True
import pickle, numpy as np
from pathlib import Path
import make, rigging, skeleton, gait
from sculptkit import rig
from sculptkit.steps import load
R = Path("/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus"); OUT = R / "out"
made, jaw = make.meshes(load(OUT / "form.npz")); store = OUT / "bones.pkl"
print("walk.npz", {k: v.shape for k, v in load(OUT / "walk.npz").items()}); print("rig.npz", {k: v.shape for k, v in load(OUT / "rig.npz").items()})
import mujoco, dataclasses
model = rig.load(OUT / "bones.xml"); bones = {n: dataclasses.replace(b, mass=float(model.body(n).mass[0])) for n, b in skeleton.bodies().items()}
