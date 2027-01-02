"""folds_count.py: how many folds there are, how long and wide, and how many triangles they would need."""
from quick import *
import folds
from sculptkit import folding
kept = []
class Seen(folds.Rolled):
    def crease(self, points, width, depth, side=0, sharp=0.0):
        p = np.asarray(points, float)
        kept.append((np.linalg.norm(np.diff(p, axis=0), axis=1).sum(), np.max(width), np.max(depth), side, p.mean(0)))
        super().crease(points, width, depth, side, sharp)
f = animal.hide()
folds.Rolled = Seen
folds.add(f)
k = np.array([(a, b, c, s, *m) for a, b, c, s, m in kept])
use = k[:, 2] > 0.6
print(len(k), "creases,", use.sum(), "hollows")
t = 9.1 * k[:, 0] / k[:, 1]
for lo, hi in ((0, 2), (2, 3), (3, 4.5), (4.5, 7), (7, 12), (12, 40)):
    s = use & (k[:, 1] >= lo) & (k[:, 1] < hi)
    print(f"half {lo}-{hi}: {s.sum()} folds, length {k[s,0].sum()/1000:.1f} m, depth {np.median(k[s,2]) if s.any() else 0:.1f}, triangles {t[s].sum():,.0f}")
