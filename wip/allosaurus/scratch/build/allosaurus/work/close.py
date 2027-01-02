"""python close.py OUT.png x y z half voxel distance az,el ... [size]: a close view of any place, carved fresh."""
import sys
from quick import *
import clay
from sculptkit import surface, studio
out = sys.argv[1]; x, y, z, half, voxel, far = map(float, sys.argv[2:8])
f = animal.hide(0.4 * voxel); c = np.array((x, y, z))
v, t = surface.carve(f, tuple(c - half), tuple(c + half), voxel); say(f"{len(t):,} triangles")
views = [((x, y, z), far, *map(float, a.split(",")), 92) for a in sys.argv[8:]]
rows = [((760, 560), views[i:i + 2]) for i in range(0, len(views), 2)]
studio.clay_page(out, {"hide": (v, t, clay.COLORS["hide"])}, rows, 8); say("done")
