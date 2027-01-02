"""python foot_try.py OUT.png [voxel]: the left foot alone, carved fresh, from six sides."""
import sys
from quick import *
import clay
from sculptkit import surface, studio
out = sys.argv[1]; voxel = float(sys.argv[2]) if len(sys.argv) > 2 else 2.2
f = animal.hide(0.4 * voxel)
v, t = surface.carve(f, (-150, 5, -20), (380, 400, 330), voxel); say(f"{len(t):,} triangles")
import talons
made = {"hide": (v, t, clay.COLORS["hide"])}
cv, cf = talons.horn()[:2]
made["claws"] = (cv, cf, clay.COLORS["claws"])
c = (110, 190, 95)
views = [(c, 1500, 90, 6, 92), (c, 1500, 200, 8, 92), (c, 1500, 45, 24, 92), (c, 1500, -60, 12, 92), (c, 1500, 0, 14, 92), (c, 1500, 130, 10, 92)]
rows = [((700, 480), views[:2]), ((700, 480), views[2:4]), ((700, 480), views[4:])]
studio.clay_page(out, made, rows, 8); say("done")
