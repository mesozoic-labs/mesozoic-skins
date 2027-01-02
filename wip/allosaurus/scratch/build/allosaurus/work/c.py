"""clay.py with stored grids kept on disk, and seconds. python c.py REGION|MESH OUT views... [--voxel ...]; a region's mesh is kept as kept/REGION.npz"""
import sys, runpy
from quick import *
import clay
_pre = animal.preview
def preview(region="all", voxel=None):
    made = _pre(region, voxel); say(f"{region}: " + ", ".join(f"{n} {len(f):,}" for n, (_, f) in made.items()))
    animal.save(KEPT / f"{region}.npz", made); return made
animal.preview = preview
sys.argv[0] = clay.__file__
runpy.run_path(clay.__file__, run_name="__main__")
say("pictures")
