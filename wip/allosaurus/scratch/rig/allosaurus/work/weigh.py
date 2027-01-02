import sys; sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
import json
EV = json.load(open(R.parents[1] / "evidence/allosaurus/evidence.json"))["recommendation"]["masses"]


def groups(bones):
    kg = {n: b.mass for n, b in bones.items()}; take = lambda *k: sum(x for n, x in kg.items() if any(n.startswith(a) or n.endswith(a) for a in k))
    return {"head": take("skull", "jaw"), "neck": take("neck_"), "chest and belly": take("back_"), "hip part (trunk)": kg["trunk"], "tail": take("tail_"), "both arms": take("_arm", "_forearm", "_hand") + sum(x for n, x in kg.items() if any(k in n for k in ("finger_", "middle_", "claw_"))),
            "one thigh": kg["left_thigh"], "one shank": kg["left_shin"], "one metatarsus": kg["left_foot"], "toes of a foot": sum(x for n, x in kg.items() if n.startswith("left_to") or n.startswith("left_ti")), "all": sum(kg.values())}


if __name__ == "__main__":
    made, _ = form(); t = time.time(); bones = rigging.loaded(made, skeleton.bodies()); print(f"{time.time() - t:.1f} s")
    for k, x in groups(bones).items(): print(f"  {k:20} {x:8.1f} kg")
    m = np.array([b.mass for b in bones.values()]); c = np.sum([b.mass * (np.array(b.at) + b.middle) for b in bones.values()], 0) / m.sum()
    print("center of mass", np.round(c, 3), "against the hips", np.round(c - bones["trunk"].at, 3))
    print("lightest", sorted((round(b.mass, 3), n) for n, b in bones.items())[:6])
