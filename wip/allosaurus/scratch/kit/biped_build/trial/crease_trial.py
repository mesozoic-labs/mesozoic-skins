"""crease_trial.py [HALF_WIDTH DEPTH]: how high the sole of the rough foot lies along the middle of each toe, with the pads and creases of form.py."""
import contextlib, copy, io, sys
import numpy as np
source = open("form.py").read()
numbers = [float(x) for x in sys.argv[1:3]] or [6.0, 16.0]
sys.argv = ["form.py", "/tmp/claude-0/s/175075497205/scratchpad/kit/biped_build/crease"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(source[: source.index("# 5. MESH.")])
f.floor(0, 6)
bare = copy.deepcopy(f)
creases(f, *numbers)
for name, some in {"II": (1,), "III": (1, 2), "IV": (1, 2)}.items():
    c = np.array([row[0] for row in TOES[name]])
    way = unit((c[-2] - c[0]) * (1, 1, 0))
    along = (c - c[0]) @ way
    s = np.arange(along[1] - 40, along[-2] + 1, 3.0)
    base = np.array([np.interp(s, along, c[:, k]) for k in range(3)]).T
    before, after = (one.trace(base, (0, 0, -1.0), reach=200)[:, 2] for one in (bare, f))
    print(f"toe {name}, joints at {along.round().tolist()}: the sole from {s[0]:.0f} mm on, every 3 mm:", " ".join(f"{x:.0f}" for x in after))
    print("   without creases:", " ".join(f"{x:.0f}" for x in before))
    for i in some:
        at = (along[i] + along[i + 1]) / 2
        near = np.abs(s - at) < 18
        print(f"   crease at {at:.0f}: {after[near].max():.1f} mm deep, {3 * (after[near] > 0.5 * after[near].max()).sum()} mm wide at half its depth")
