"""groinpack.py CHANGE.json NAME : build/final with another border between leg and belly (ROOTS["leg"]), as build/NAME."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from final import *
import json
from quickpack import pack
rigging.ROOTS["leg"] |= json.load(open(sys.argv[1])); b = bones(); made, w = skins(b); q = load(OUT / "walk.npz")["qpos"][:-1]; still = dict(np.load(R / "build/stills.npz"))
pack(R / "build" / sys.argv[2], "allosaurus_fragilis", b, {n: (*made[n], w[n], COLORS[n]) for n in made}, motion=q, frame=((0.05, 0, 1.1), 1.5 * gait.WAY), shadow=2.4, world=[rig.camera(name, *how) for name, how in make.CAMERAS.items()], keys=[*still.items()]); print("packed", sys.argv[2])
