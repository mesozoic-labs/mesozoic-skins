"""final.py : what make.py rig has written in out/, with the sources as they stand in the repository. Packs it in plain colors as build/final/ for the checks, the films and the playground, and says what it weighs."""
import sys
sys.dont_write_bytecode = True
import os
REPO = "/home/user/mesozoic-skins"; SCULPT = "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/dev/allosaurus_fragilis/sculpt" if os.environ.get("DEV") else f"{REPO}/allosaurus_fragilis/sculpt"; sys.path[:0] = [SCULPT, f"{REPO}/tools", "/tmp/claude-0/s/175075497205/scratchpad/verify"]
import dataclasses, xml.etree.ElementTree as tree
from pathlib import Path
import numpy as np
import make, rigging, skeleton, gait
from sculptkit import rig
from sculptkit.steps import load
R = Path("/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus"); OUT = R / "out"
COLORS = {"hide": (.72, .64, .53), "mouth": (.62, .25, .23), "teeth": (.92, .88, .78), "claws": (.36, .27, .2), "crests": (.66, .5, .36), "eyes": (.05, .04, .03)}


def bones():
    """The bones with the weights from bones.xml."""
    out = skeleton.bodies()
    for body in tree.parse(OUT / "bones.xml").iter("body"):
        heavy = body.find("inertial"); mass = float(heavy.get("mass")); x, y, z = (12 / mass * float(i) for i in heavy.get("diaginertia").split())
        size = tuple(np.sqrt(np.maximum(((y + z - x) / 2, (x + z - y) / 2, (x + y - z) / 2), 1e-9)))
        out[body.get("name")] = dataclasses.replace(out[body.get("name")], mass=mass, middle=tuple(map(float, heavy.get("pos").split())), size=size)
    return out


def skins(bones):
    made, jaw = make.meshes(load(OUT / "form.npz")); w = rigging.weights(made, jaw, bones)
    return made, w


if __name__ == "__main__":
    from quickpack import pack
    b = bones(); made, w = skins(b); walk = load(OUT / "walk.npz"); print({k: v.shape for k, v in walk.items()}); q = walk["qpos"][:-1]
    world = [rig.camera(name, *how) for name, how in make.CAMERAS.items()]
    still = gait.stills(gait.prepared(rig.load(OUT / "bones.xml"), b, made, w)); np.savez(R / "build/stills.npz", **still)
    model = pack(R / "build/final", "allosaurus_fragilis", b, {n: (*made[n], w[n], COLORS[n]) for n in made}, motion=q, frame=((0.05, 0, 1.1), 1.5 * gait.WAY), shadow=2.4, world=world, keys=[*still.items()])
    import shutil
    shutil.copy(f"{REPO}/allosaurus_fragilis/view.py", R / "build/final/view.py"); tools = R / "build/tools"
    if not tools.exists(): tools.symlink_to(f"{REPO}/tools")
    print("packed", model.nskin, "skins,", model.nbody - 1, "bodies,", sum(len(f) for _, f in made.values()), "triangles")
    parts = {"head": ["skull", "jaw"], "neck": [*rigging.NECK], "trunk": ["trunk", *rigging.BACK], "tail": [*rigging.TAIL]}
    for s in ("left",): parts |= {"one thigh": [f"{s}_thigh"], "one shank": [f"{s}_shin"], "one metatarsus": [f"{s}_foot"], "toes of a foot": [f"{s}_{x}" for d in rigging.TOES.values() for x in d], "one arm": [f"{s}_{x}" for x in (*rigging.ARM, *(x for d in rigging.FINGERS.values() for x in d))]}
    print("masses, kg:", {k: round(sum(b[n].mass for n in v), 1) for k, v in parts.items()}, "all", round(sum(x.mass for x in b.values()), 1))
