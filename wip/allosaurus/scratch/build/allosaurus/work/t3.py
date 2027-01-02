"""The head with its mouth: mesh once, saved as npz."""
import sys
from quick import *
import mouth, teeth
from adult import head_frame
from sculptkit import jaws
from sculptkit.field import Field
f = Field(1.0); body.add(f)
wide = mouth.opened(f)
skull = head_frame()
fine = float(sys.argv[2]) if len(sys.argv) > 2 else 6.0
boxes = [((2060, -200, 1500), (2060 + 16*56, 200, 1500 + 16*56), 4.0)]
def size(p, hollow):
    local = skull.back(p)
    ridges = (hollow > -1) & (local[:, 0] > 470) & (local[:, 0] < 585) & (np.abs(local[:, 1]) < 48) & (local[:, 2] > 62)
    out = np.where(hollow > -1.0, 4.5, fine)
    away = np.abs(hollow)  # near the lips
    return np.where(ridges, 2.4, out)
def error(p, hollow): return np.where(hollow > -1.0, 0.3, 0.25)
made, shares = jaws.skin(wide, boxes, size, error, 1.5, mouth.rim, (4.5, 0.3), say)
rows = [teeth.meshes(name) for name in ("upper", "lower")]
from sculptkit import parts
made["teeth"] = parts.joined(*rows)
shares["teeth"] = np.repeat(np.float32((0, 1)), [len(v) for v, _ in rows])
np.savez(sys.argv[1], **{f"{n}_{k}": a for n, one in made.items() for k, a in zip("vf", one)}, **{f"{n}_jaw": s for n, s in shares.items()})
say({n: len(one[1]) for n, one in made.items()})
