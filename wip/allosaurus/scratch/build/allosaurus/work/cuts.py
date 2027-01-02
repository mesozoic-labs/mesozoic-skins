"""cuts.py FORM.npz [limbs|digits|head|line|body|neck ...]: every single cut of check.py, for the search of faults."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np, check
with np.load(sys.argv[1]) as d:
    made = {n[:-2]: (d[n], d[f"{n[:-2]}_f"]) for n in d if n.endswith("_v")}
what = sys.argv[2:] or ["body", "neck", "limbs", "digits", "head", "line"]
skin = check.Skin(made)
if "body" in what:
    print("body x: bottom top half area")
    for x, want, got in check.stations(skin):
        print(f"{x:6.0f}", *(f"{g - w:+7.0f}" for w, g in zip(want[:3], got[:3])), f"{got[3] / want[3] - 1:+7.1%}   half {want[2]:.0f}")
if "neck" in what:
    for x, want, got in check.neck(skin): print("neck", x, *(f"{g:6.0f} ({g - w:+.0f})" for w, g in zip(want, got)))
if "limbs" in what:
    free = check.FREE; check.FREE = {k: dict.fromkeys(v, (0, 1)) for k, v in free.items()}
    print("limbs: front rear inner outer, everything as if it lay free")
    for name, share, want, got in check.limbs(skin): print(f"{name:11} {share:4}", *(f"{g:6.0f} of {w:4.0f} ({g / w - 1:+5.0%})" for w, g in zip(want, got)))
    check.FREE = free
if "digits" in what:
    for name, i, want, got in check.digits(skin): print(f"{name:12} {i}", *(f"{g:6.1f} of {w:5.1f} ({g - w:+.1f})" for w, g in zip(want, got)))
if "head" in what or "line" in what:
    wide, line = check.head(made)
    if "head" in what:
        rows = {}
        for i, (x, z, want, got) in enumerate(wide): rows.setdefault((x, z), []).append(got - want)
        xs, zs = sorted({k[0] for k in rows}), sorted({k[1] for k in rows})[::-1]
        print("z \\ x" + "".join(f"{x:5.0f}" for x in xs))
        for z in zs: print(f"{z:5.0f}" + "".join(f"{max(rows[(x, z)], key=lambda k: abs(k) if np.isfinite(k) else 999):5.0f}" if (x, z) in rows else "    ." for x in xs))
    if "line" in what:
        for x, want, got in line: print("head", x, "want", want, "off", np.round(got - want, 1))
