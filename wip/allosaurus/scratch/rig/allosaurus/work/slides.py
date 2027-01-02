"""slides.py NAME : how far the skin that touches the ground moves from frame to frame in a step of the left foot, and where."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
made, w, bones = rigged(); q = np.load(R / f"build/{sys.argv[1]}.npz")["poses"]; poser = Poser(bones); v = np.vstack([made["hide"][0], made["claws"][0]]); t = np.vstack([w["hide"], w["claws"]]); foot = np.flatnonzero((v[:, 1] > 0) & (v[:, 2] < .012) & (v[:, 0] < .6)); names = np.array(list(bones))
at = np.array([poser.places(v[foot], t[foot], q[36 + k]) for k in range(28)]); print(len(foot), "places of the sole")
for k in range(27):
    touch = (at[k, :, 2] < .0025) & (at[k + 1, :, 2] < .0025); d = 1000 * (at[k + 1] - at[k])[touch][:, :2]
    if touch.sum() < 3: print(k, "nothing"); continue
    far = np.linalg.norm(d, axis=1); i = far.argmax(); p = v[foot[touch][i]]
    print(f"{k:2d}->{k + 1:2d}: {touch.sum():5d} touch, median ({np.median(d[:, 0]):5.2f}, {np.median(d[:, 1]):5.2f}), most {far[i]:.2f} mm at {np.round(p, 3)} {names[t[foot[touch][i]].argmax()]}, lowest {1000 * at[k, :, 2].min():.1f}")
whole = at[:, :, 2] <= v[foot, 2] + 1e-3; path = []
for i in range(len(foot)):
    on = np.flatnonzero(whole[:, i]); path.append(np.ptp(at[on, i, 0]) * 1000 if len(on) > 1 else 0)
j = np.argsort(-np.array(path))[:5]; print("longest ways along x:", [(round(path[i], 1), np.round(v[foot[i]], 3).tolist(), names[t[foot[i]].argmax()], np.flatnonzero(whole[:, i])[[0, -1]].tolist()) for i in j])
