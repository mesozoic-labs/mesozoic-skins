"""Where the sculpted foot's push strays from the load: which frame, and what turns there."""
import pickle, sys, time
import mujoco, numpy as np
import stick
from pathlib import Path
from sculptkit import biped, rig
from table import WALK
import foot_trial as ft
kept = Path("foot/skin.pkl")
bones = stick.bones()
if not kept.exists():
    v, g, horns = ft.sculpt()
    table = ft.weights(v, bones)
    stiff = [np.eye(len(bones))[np.full(len(h), list(bones).index(f"left_tip_{t}"))] for t, (h, _) in zip(ft.TOES, horns)]
    pickle.dump(biped.underfoot(np.vstack([v, *(h for h, _ in horns)]), np.vstack([table, *stiff]), bones, stick.LEG), kept.open("wb"))
skin = pickle.load(kept.open("rb"))
rig.write_model("foot/stick.xml", "stick", "A stick model for a trial.", bones)
model = rig.load("foot/stick.xml")
class Told(biped.Walk):
    def balance(self, poses):
        push, middle = super().balance(poses)
        if hasattr(self, "goal"):
            off = 1000 * np.abs(self.goal - push)
            worst = np.argsort(off.max(1))[::-1][:6]
            print("  push off by", ", ".join(f"{off[i].max():.1f} at {i}" for i in worst), f" mean {off.mean():.2f}")
        return push, middle
walk = Told(model, bones, stick.NAMES, WALK, skin, 0.03)
walk.goal = walk.push(0)
poses = walk(rounds=int(sys.argv[1]) if len(sys.argv) > 1 else 6)
course, toes, turns, down = walk.courses["left_hind"]
print("down", np.flatnonzero(down & ~np.roll(down, 1)), "to", np.flatnonzero(~down & np.roll(down, 1)))
bend = np.degrees(np.diff(np.vstack([course[-2:], course]), 2, axis=0)) if False else 1000 * np.diff(np.vstack([course[-2:], course]), 2, axis=0)
worst = np.argsort(np.abs(bend).max(1))[::-1][:10]
print("largest change of the foot's step in mm:", [(int(i) - 1, np.round(bend[i], 1).tolist()) for i in worst])
