import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np, eyeball, feet
made = eyeball.load("kept/foot.pkl"); m = made.mosaic
places, half, above = feet.toes()["I"]
print("toe I joints", places.round(0).tolist(), "half", half, "above", above)
line = places[:-1]
for name, k in (("toe", 7), ("shield", 8), ("large", 1)):
    own = np.flatnonzero(m.kind == k)
    from sculptkit import surface
    d = surface.from_segments(m.center[own], places[:-1], places[1:])[0].min(1)
    near = own[d < 45]
    print(name, len(near)); print(np.column_stack([m.center[near].round(0), m.width[near].round(1), m.longer[near].round(2), m.way[near].round(2)]).tolist()[:40])
