"""Turns the table of the evidence's walk into the numbers of biped.Walk: lean, roots and tips."""
import numpy as np
from scipy.optimize import least_squares
from sculptkit.surface import ease
from pack import STRIDE as R
col = {n: i for i, n in enumerate(R["columns"])}
rows = np.array(R["rows"], float)
t = rows[:, 0] / 100
down = t <= 0.7 + 1e-9
s = t[down] / 0.7
standing = 13.0
lean = standing - rows[down, col["metatarsus from vertical"]]
print("lean", [[round(float(a), 2), round(float(b), 1)] for a, b in zip(s, lean)])
for name, key in (("roots", "toe III part 1 tips down"), ("tips", "toe III part 2 tips down")):
    y = np.maximum(rows[down, col[key]], 0)
    fit = least_squares(lambda p: p[2] * ease((s - p[0]) / (p[1] - p[0])) - y, [0.5, 1.2, 45], bounds=([0.3, 1.0, 10], [0.9, 1.6, 90]))
    print(name, fit.x.round(3), "off by at most", np.abs(fit.fun).max().round(2), "degrees")
print("ahead of the hips at landing and leaving", rows[0, col["toe base ahead of the hips m"]], rows[down, col["toe base ahead of the hips m"]][-1])
