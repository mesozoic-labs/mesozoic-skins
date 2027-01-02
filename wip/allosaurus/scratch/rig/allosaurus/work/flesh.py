import sys; sys.path.insert(0,"/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from weigh import *
made,_=form(); rigging.CELL=26.0
for a in sys.argv[1:]:
    x=dict(zip(("leg","arm"),map(float,a.split("/")))); rigging.FLESH=x; t=time.time(); g=groups(rigging.loaded(made, skeleton.bodies())); print(x, {k: round(float(v),1) for k,v in g.items()}, f"{time.time()-t:.0f} s", flush=True)
