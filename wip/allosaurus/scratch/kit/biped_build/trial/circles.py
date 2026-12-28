"""How often the choice of the rules that bind runs in circles inside walk._softest."""
import numpy as np
from sculptkit import walk as kit

COUNT = {"solves": 0, "loops": 0, "circles": 0, "stuck": 0, "small": 0}

def softest(y, judge, effort, rounds=60):
    free = slice(3, -3)
    bends = np.vstack([np.diff(np.eye(len(y)), k, axis=0) for k in (2, 3)])
    stiff = np.kron(bends[:, free].T @ bends[:, free], np.diag(effort**2))
    def price(y, short, hard):
        return ((bends @ y * effort) ** 2).sum() + hard**2 * (np.clip(short, 0, None) ** 2).sum()
    rows, short = judge(y)
    COUNT["solves"] += 1
    for hard in kit.HARD:
        for turn in range(rounds):
            COUNT["loops"] += 1
            pull, broken = -(bends[:, free].T @ (bends @ y) * effort**2).ravel(), short > 0
            for _ in range(20):
                a, e = rows[broken], short[broken]
                move = np.linalg.solve(stiff + hard**2 * a.T @ a, pull + hard**2 * a.T @ e)
                before, broken = broken, short > rows @ move
                if (broken == before).all():
                    break
            else:
                COUNT["circles"] += 1
                circle = True
                CIRCLES.append((hard, turn, int((broken != before).sum())))
            now = price(y, short, hard)
            for part in 0.5 ** np.arange(12):
                tried = y.copy()
                tried[free] += part * move.reshape(tried[free].shape)
                found = judge(tried)
                gain = now - price(tried, found[1], hard)
                if gain > 0:
                    break
            else:
                COUNT["stuck"] += 1
                break
            y, (rows, short) = tried, found
            if gain < 1e-5 * now:
                COUNT["small"] += 1
                break
    return y
CIRCLES = []
kit._softest = softest
import atexit
atexit.register(lambda: print("COUNTS", COUNT, "circles at (hard, turn, rules that change):", CIRCLES[:12], len(CIRCLES), flush=True))
