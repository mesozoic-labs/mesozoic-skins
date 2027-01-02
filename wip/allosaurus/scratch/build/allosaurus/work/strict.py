"""strict.py FORM: every cut against the limits of the brief, 10 mm and 5 percent, whatever check.py lets pass."""
import sys
import numpy as np
sys.path.insert(0, "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt")
import check
with np.load(sys.argv[1]) as data:
    made = {name[:-2]: (data[name], data[f"{name[:-2]}_f"]) for name in data if name.endswith("_v")}
skin = check.Skin(made)
bad, seen = [], 0
def mm(name, got, want):
    global seen
    if np.isfinite(want) and np.isfinite(got):
        seen += 1
        if abs(got - want) > 10: bad.append(f"{name}: {got:.0f} for {want:.0f}, {got - want:+.0f} mm ({got / want - 1:+.0%})")
for name, (got, want, *_) in check.sizes(made, skin).items(): mm(name, got, want)
areas = 0
for x, want, got in check.stations(skin):
    for k, part in enumerate(("belly", "back", "half width")): mm(f"station {x} {part}", got[k], want[k])
    if np.isfinite(want[3]) and np.isfinite(got[3]):
        areas += 1
        if abs(got[3] / want[3] - 1) > 0.05: bad.append(f"station {x} area {got[3] / want[3] - 1:+.1%}")
for x, want, got in check.neck(skin):
    for k in range(len(want)): mm(f"neck {x} [{k}]", got[k], want[k])
for name, share, want, got in check.limbs(skin):
    for k, side in enumerate(("front", "rear", "inner", "outer")): mm(f"{name} {share} {side}", got[k], want[k])
for name, i, want, got in check.digits(skin):
    for k in range(len(want)): mm(f"{name} {i} [{k}]", got[k], want[k])
wide, line = check.head(made)
off = np.array([o for *_, o in wide])
print("lengths compared", seen, "areas", areas)
print("outside 10 mm or 5 percent:", len(bad)); print(*bad, sep="\n")
print(f"head, sides: {len(off)} places, {(off > 10).sum()} farther off than 10 mm, worst {off.max():.1f}")
for x, want, got in line:
    for k, part in enumerate(("roof", "chin")):
        if np.isfinite(want[k]) and abs(got[k] - want[k]) > 10: print("head", x, part, f"{got[k] - want[k]:+.0f} mm")
