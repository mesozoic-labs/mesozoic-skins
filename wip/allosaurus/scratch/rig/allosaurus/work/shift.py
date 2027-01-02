"""shift.py : do the weights jump? All points move by 0.05 mm, and no share may change much. Then how far apart neighbors are."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
made, w, bones = rigged(); _, shares = form(); names = list(bones); rng = np.random.default_rng(1)
for mesh in ("hide", "mouth"):
    v, f = made[mesh][:2]; way = rng.normal(size=v.shape); way /= np.linalg.norm(way, axis=1)[:, None]
    other = rigging.hide(v + 5e-5 * way, np.asarray(shares[mesh], float), bones); d = np.abs(other - w[mesh]); worst = d.max(1)
    print(mesh, len(v), "places; change of a share per 0.05 mm: 99.9 % below", np.quantile(worst, .999).round(5), "largest", worst.max().round(4), "over 0.01:", int((worst > .01).sum()))
    for i in np.argsort(-worst)[:6]: print("   ", np.round(v[i], 3), {names[j]: (round(float(w[mesh][i, j]), 3), round(float(other[i, j]), 3)) for j in np.flatnonzero((d[i] > .004))})
    e = np.unique(np.sort(np.vstack([f[:, :2], f[:, 1:], f[:, ::2]]), 1), axis=0); long = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); jump = np.abs(w[mesh][e[:, 0]] - w[mesh][e[:, 1]]).max(1); steep = jump / np.maximum(long, 2e-3)
    print("   steepest between neighbors, share per mm: 99.9 %", np.quantile(steep, .999).round(1) / 1000, "largest", (steep.max() / 1000).round(3)); 
    for k in np.argsort(-steep)[:6]: i, j = e[k]; print("   ", np.round(v[i], 3), f"{1000 * long[k]:.1f} mm", {names[m]: (round(float(w[mesh][i, m]), 2), round(float(w[mesh][j, m]), 2)) for m in np.flatnonzero(np.abs(w[mesh][i] - w[mesh][j]) > .03)})
    print("   sums", np.abs(w[mesh].sum(1) - 1).max(), "most bones", int((w[mesh] > 0).sum(1).max()))
