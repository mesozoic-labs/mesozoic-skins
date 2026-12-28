"""How far the push is off the load after every round of walk.Walk.settle()."""
import numpy as np
from sculptkit import walk as kit
settle, balance = kit.Walk.settle, kit.Walk.balance
def told(self, goal, *more):
    self.goal, self.offs = goal, []
    out = settle(self, goal, *more)
    print("OFFS in mm", ["%.4f" % x for x in self.offs], "the last is the best:", self.offs[-1] == min(self.offs), flush=True)
    return out
def seen(self, poses):
    push, middle = balance(self, poses)
    if hasattr(self, "goal"):
        self.offs.append(1000 * np.abs(self.goal - push).max())
    return push, middle
kit.Walk.settle, kit.Walk.balance = told, seen
