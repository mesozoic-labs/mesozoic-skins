"""steps.py head|tail ...: where the skin lies after each step of the build, at places that are off."""
from quick import *
import arms, body, face, feet, folds, head, legs, mouth, muscles, talons
from adult import SPEC, head_frame
from sculptkit.field import Field
f, skull = Field(1.0), head_frame()
def low(x, y=0.3):
    p = skull(np.array([[x, y, 60.0 if x > 100 else 40.0]])); d = skull.turn(np.array([[0, 0, -1.0]]))[0]
    try: return skull.back(f.trace(p, d, reach=300))[0, 2]
    except ValueError: return np.nan
xs = (625, 585, 540, 490, 430, 400, 370, 340, 310, 280, 230, 180, 90, 40)
want = {r[0]: r[2] for r in SPEC["evidence"]["head"]["profile"]}
print("step        " + " ".join(f"{x:5}" for x in xs)); print("wanted      " + " ".join(f"{want[x]:5.0f}" for x in xs))
def show(name): print(f"{name:12}" + " ".join(f"{low(x) - want[x]:5.0f}" for x in xs), flush=True)
f.volume(*animal.flesh(), blend=0, side=1); show("flesh")
body.add_head(f); show("head")
head.add(f); show("head.add")
folds.webs(f); feet.add(f); arms.add(f); talons.add_roots(f); talons.add_collars(f); f.floor(0, 6); show("rest")
folds.add(f); show("folds")
face.add(f); show("face")
