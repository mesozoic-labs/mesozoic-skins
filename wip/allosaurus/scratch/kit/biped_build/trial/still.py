import sys, numpy as np
from look import HERE, solid, pictures
folder = HERE / "rest"
q = np.load(folder / "walk.npz")["qpos"]
pictures(folder, solid(folder), np.vstack([q, q[:1]]), range(4), "rest.png")
