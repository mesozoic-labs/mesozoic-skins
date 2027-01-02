"""python look.py MESH.npz OUT.png ANGLE view view ... [size=900x620] [columns=2] [samples=10]: the head posed by linear blending."""
import sys
from quick import *
from adult import head_frame
from sculptkit import studio, jaws
VIEWS = {
 "side": ((2480, 0, 2000), 2500, 90, 2, 90), "side_open": ((2480, 0, 1880), 3000, 90, 0, 90), "right": ((2480, 0, 1980), 2500, 270, 2, 90),
 "34": ((2500, 0, 2000), 2500, 40, 6, 90), "34_open": ((2500, 0, 1880), 3000, 40, 4, 90), "34r": ((2500, 0, 2000), 2500, -40, 6, 90),
 "front": ((2480, 0, 2000), 2500, 4, 2, 90), "front_open": ((2480, 0, 1880), 3000, 4, 4, 90), "into": ((2560, 0, 1880), 2200, 14, 10, 90),
 "into_up": ((2560, 0, 1960), 1700, 14, -34, 90), "into_down": ((2560, 0, 1800), 1700, 14, 48, 90),
 "top": ((2480, 0, 2000), 2500, 90, 84, 90), "below": ((2480, 0, 2000), 2500, 90, -80, 90), "corner": ((2440, 90, 1950), 900, 80, 2, 90), "corner34": ((2440, 90, 1950), 900, 50, 0, 90),
 "corner_open": ((2430, 60, 1890), 1300, 72, 4, 90), "lips": ((2700, 60, 1980), 800, 70, 2, 90), "gums": ((2700, 60, 1960), 800, 60, -6, 90), "eye": ((2370, 80, 2160), 700, 70, 4, 90),
 "eye34": ((2370, 80, 2160), 800, 38, 10, 90), "low34": ((2480, 0, 2000), 2500, 48, -28, 90), "rear34": ((2480, 0, 2000), 2500, 130, 16, 90),
 "snout": ((2780, 0, 2020), 1100, 30, 6, 90), "crest_top": ((2420, 0, 2230), 1100, 60, 50, 90),
}
C = {"hide": (0.33, 0.30, 0.265), "mouth": (0.36, 0.18, 0.16), "teeth": (0.50, 0.46, 0.36), "eyes": (0.04, 0.032, 0.025), "claws": (0.25, 0.2, 0.15)}
if __name__ == "__main__":
    opts = dict(a.split("=") for a in sys.argv if "=" in a); args = [a for a in sys.argv[1:] if "=" not in a]
    d = np.load(args[0]); angle = float(args[2]); skull = head_frame()
    made = {}
    for n in C:
        if f"{n}_v" not in d: continue
        v, f = d[f"{n}_v"], d[f"{n}_f"]
        if angle and f"{n}_jaw" in d:
            s = d[f"{n}_jaw"][:, None]
            v = (1 - s) * v + s * skull(jaws.turned(skull.back(v), np.zeros(3), angle))
        made[n] = (v, f, C[n])
    size = tuple(int(k) for k in opts.get("size", "900x620").split("x")); col = int(opts.get("columns", 2))
    views = [VIEWS[a] for a in args[3:]]
    studio.clay_page(args[1], made, [(size, views[i:i+col]) for i in range(0, len(views), col)], samples=int(opts.get("samples", 10)))
