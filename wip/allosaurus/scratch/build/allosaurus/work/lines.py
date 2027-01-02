"""python lines.py: which lines of muscles, bones and furrows find no skin. Fast, without meshing."""
from quick import *
import muscles
from adult import SPEC, entries
f = {"whole": animal.bare(), "trunk": animal.bare(limbs=False), "limbs": animal.bare(trunk=False)}
from sculptkit.field import smooth_path
def test(kind, name, line, out, on, reach):
    lost = []
    for p in line:
        try: f[on].trace([p], out, reach=reach)
        except ValueError: lost.append(tuple(int(k) for k in np.round(p)))
    if lost: print(kind, name, lost)
E = SPEC["muscle_edges"]
for name, one in E.items():
    for on in {c["on"] for c in entries("muscles").values() if name in c["between"]}:
        test(f"edge on {on}", name, muscles._even(one["line"], np.zeros((len(one["line"]), 1)), 25)[0], one["out"], on, 300)
    if not any(name in c["between"] for c in entries("muscles").values()): print("unused edge", name)
for name, c in entries("muscles").items():
    ends = [E[k]["line"] for k in c["between"]]
    if len({len(ends[0]), len(ends[1]), len(c["high"]), len(c["thick"])}) > 1: print(name, "rows", len(ends[0]), len(ends[1]), len(c["high"]), len(c["thick"]))
for kind in ("cords", "furrows", "bony"):
    for name, c in entries(kind).items():
        line = np.array(c.get("line", [c.get("at")]), float)
        if kind == "cords": line, _ = smooth_path(line, np.zeros((len(line), 1)), 40.0)
        test(kind, name, line, c["out"], c.get("on", "whole"), 80 if kind == "bony" else 300)
say("done")
