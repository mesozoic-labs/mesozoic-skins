"""The kit's scales.large with one change: each new scale is compared only with those that lie near it, and not with all.
The kit compares every pair, so its time grows with the square of their number: fine for the 1,000 to 3,000 large scales of
Triceratops and Stegosaurus, about 20 minutes for the 27,000 of the Allosaurus. What comes out is the same to the last digit.

Run as a script it shows that on one patch of skin, and how long both take. To use it before the kit has it:
    import large_quick; from sculptkit import scales; scales.large = large_quick.large
"""
import itertools, os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
sys.path[:0] = [os.environ.get("KIT", "/tmp/claude-0/s/175075497205/scratchpad/kit/biped/tools")]
from sculptkit import scales
from sculptkit.scales import BROAD, CHANCES, ROUND, _darts, _missing, _room


def large(ground, skin, seed, broad, closed, rounds=3):
    share = broad / BROAD
    dense = np.where(skin.dense > 0.4, skin.dense, 0) * 1e-6
    thrown = dense / _room(ground, dense > 0, ~closed(ground.v, skin.large), 150.0 * share, 60.0 * share)
    thrown = thrown * _darts(np.minimum(thrown * ROUND * skin.apart**2, 0.3))
    taken, more, boxes, wide = [], 1.0, {}, float(np.max(skin.apart))  # No two farther apart than wide can touch.
    around = list(itertools.product((-1, 0, 1), repeat=3))
    for turn in range(rounds):
        rows = ground.sow(thrown * more, seed + 5000 * turn)
        apart, chance = skin.apart[rows[2]], rows[3]
        width = skin.large[rows[2]] * (1 + 0.17 * (2 * chance[:, 1] - 1))
        free = ~closed(rows[0], width)
        box = np.floor(rows[0] / wide).astype(int).tolist()
        for i in np.argsort(chance[:, 0]):
            if not free[i]:
                continue
            place, own, (a, b, c) = rows[0][i], apart[i], box[i]
            near = (other for x, y, z in around for other in boxes.get((a + x, b + y, c + z), ()))
            if all(np.linalg.norm(place - other[0]) > 0.5 * (own + other[-1]) for other in near):
                taken.append((place, rows[1][i], rows[2][i], width[i], chance[i], own))
                boxes.setdefault((a, b, c), []).append(taken[-1])
        if not taken:
            break
        more = _missing(ground, dense, np.array([row[0] for row in taken]), 420.0 * share, 110.0 * share)
    if not taken:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros((0, CHANCES))
    return tuple(np.array(column) for column in list(zip(*taken))[:5])


if __name__ == "__main__":
    from types import SimpleNamespace
    d = np.load(sys.argv[1])
    v, t = d["hide_v"].astype(float), d["hide_f"]
    for name, (x0, x1), wide, dense, apart, broad in (("flank of the Allosaurus", (700, 1000), 4.7, 3400, 12, 6.0), ("as on a Triceratops", (-2000, 1200), 115, 12, 160, 115.0), ("as on a Stegosaurus", (-2000, 1200), 25, 200, 44, 20.0)):
        some = ((v[t][:, :, 0] > x0) & (v[t][:, :, 0] < x1) & (v[t][:, :, 1] > 0)).all(1)
        used = np.unique(t[some])
        new = np.full(len(v), -1)
        new[used] = np.arange(len(used))
        p, q = v[used], new[t[some]]
        one = np.ones(len(p))
        skin = SimpleNamespace(large=wide * one, dense=dense * one, apart=apart * one)
        ground = scales.Ground(p, q)
        crowd = lambda place, width: place[:, 2] % 300 < 0.6 * width  # Something like folds, where none may lie.
        out, times = [], []
        for way in (scales.large, large):
            t0 = time.time()
            out.append(way(ground, skin, 12, broad, crowd))
            times.append(time.time() - t0)
        print(f"{name}: {len(out[0][0]):,} large scales; the kit {times[0]:.1f} s, only the near ones {times[1]:.1f} s; the same to the last digit: {all(np.array_equal(a, b) for a, b in zip(*out))}", flush=True)
