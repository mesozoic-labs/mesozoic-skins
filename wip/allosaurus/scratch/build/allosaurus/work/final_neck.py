"""final_neck.py OUT.npz: animal.meshes() of head and neck alone, with stored grids from disk."""
import sys
from quick import *
laid = animal.skin
boxes = [((1486, animal.LOW[1], 1276), (animal.HEAD_CUT, *animal.HIGH[1:]), 10.0), ((animal.HEAD_CUT + animal.HEAD_GRID, -200, animal.HEAD_LOW), (animal.HIGH[0], 200, animal.HIGH[2]), animal.HEAD_GRID)]
animal.skin = lambda field, drawn, say, _=None: laid(field, drawn, say, boxes)
made, shares = animal.meshes(say, "head")
animal.save(sys.argv[1], made, shares)
say("triangles: " + ", ".join(f"{n} {len(f):,}" for n, (_, f) in made.items()))
