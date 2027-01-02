"""headcheck.py MESH.npz ...: how far the sides of the head lie from the grid of the evidence, as check.head() measures it."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
import numpy as np
import check
for file in sys.argv[1:]:
    d = np.load(file); made = {n: (d[f"{n}_v"], d[f"{n}_f"]) for n in ("hide", "crests")}
    wide, line = check.head(made)
    off = np.array(wide)
    print(file, f"{(off[:, 2] > 10).sum()} of {len(off)} farther than 10 mm, worst {off[:, 2].max():.1f}, mean {off[:, 2].mean():.2f}")
    for x, z, k in off[off[:, 2] > 8]: print(f"   x {x:.0f} z {z:.0f}: {k:.1f}")
    for x, want, got in line:
        k = np.abs(got - want)
        if np.nanmax(k) > 8: print("   midline", x, want, got.round(1))
