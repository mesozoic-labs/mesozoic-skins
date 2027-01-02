"""final.py OUT.npz [head]: animal.meshes with stored grids from disk."""
import resource, sys
from quick import *
made, shares = animal.meshes(say, sys.argv[2] if len(sys.argv) > 2 else None)
animal.save(sys.argv[1], made, shares)
say("triangles: " + ", ".join(f"{n} {len(f):,}" for n, (_, f) in made.items()) + f", together {sum(len(f) for _, f in made.values()):,}; {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:,.0f} MB")
