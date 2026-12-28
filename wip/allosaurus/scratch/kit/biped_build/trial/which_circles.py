"""Which rules run in circles: limits of joints, the height of the sole, or the way of the toes."""
import runpy, sys
from collections import Counter
import numpy as np
from sculptkit import walk as kit
import circles
tally = Counter()
source = open(circles.__file__).read()
swing = kit.Walk.swing
def seen(self, foot, q):
    leg = self.legs["hind"]
    names = [*leg.joints, *self.feet["hind"].joints]
    Seen.names = names
    Seen.points = [f"{self.model.body(b).name}" for b, p in self.lowest[foot] for _ in p] + ["lag", "stray", "stray", "lead"]
    return swing(self, foot, q)
class Seen: names, points = [], []
kit.Walk.swing = seen
def note(before, broken):
    h, per = len(Seen.names), len(Seen.points)
    frames = len(broken) // (2 * h + per)
    for i in np.flatnonzero(before != broken):
        if i < 2 * frames * h:
            tally[("least " if i < frames * h else "most ") + Seen.names[i % h]] += 1
        else:
            tally[Seen.points[(i - 2 * frames * h) // 1 % per]] += 1
body = source.split("def softest")[1].split("CIRCLES = []")[0].replace('CIRCLES.append((hard, turn, int((broken != before).sum())))', 'note(before, broken); CIRCLES.append(0)')
scope = dict(vars(circles)); scope["note"] = note
exec("def softest" + body, scope)
kit._softest = scope["softest"]
sys.argv = ["foot_push.py", "6"]
runpy.run_path("foot_push.py", run_name="__main__")
print("RULES", tally.most_common(24))
