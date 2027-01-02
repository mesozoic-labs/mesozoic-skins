"""resting.py : tries places of the body and the feet for the pose at rest on the ground."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
made, w, bones = rigged(); model = model_of(bones); t = time.time(); walked = gait.prepared(model, bones, made, w); print(f"prepared {time.time() - t:.0f} s"); data = mujoco.MjData(model)
base = gait.MOVES["resting"]; turns = gait._both({"thigh_spread": 0, "thigh_turn": 3, "foot_turn": 0}) | base["turns"]
from sculptkit import walk as kit
angle = lambda a, b: np.degrees(np.arctan2((b - a)[0], (a - b)[2]))
miss0 = kit.MISS; kit.MISS = 9.0   # Show also what misses.
import itertools
out = {}
for lower, ahead, aside, lean, turned in ((1.038, .568, .01, -71.5, 8), (1.038, .568, .05, -71.5, 8), (1.038, .568, .05, -71.5, 14), (1.02, .568, .03, -71.5, 8), (1.0, .568, .03, -71.5, 8), (1.0, .568, .06, -69, 12), (1.0, .62, .06, -71.5, 12), (.98, .60, .05, -69, 10)):
    c = base | {"lower": lower, "feet": {f"{s}_hind": [ahead, aside, turned, lean] for s in ("left", "right")}, "turns": turns}
    q = gait._lying(walked, c); data.qpos[:] = q; mujoco.mj_kinematics(model, data); hip, knee, ankle, toe = (data.body(f"left_{b}").xpos.copy() for b in ("thigh", "shin", "foot", "toe_3"))
    goal = walked.at["left_toe_3"][:2] + (ahead, aside); d = np.degrees(q[7:]); names = [model.joint(j).name for j in range(1, model.njnt)]; lim = np.degrees(model.jnt_range[1:]); room = np.minimum(d - lim[:, 0], lim[:, 1] - d)
    legs = {n.replace("left_", ""): (round(float(d[i]), 1), round(float(room[i]), 1)) for i, n in enumerate(names) if n.startswith("left_") and any(k in n for k in ("thigh", "shin", "foot"))}
    print(f"lower {lower} ahead {ahead} aside {aside} lean {lean} turned {turned}: off {1000 * np.hypot(*(toe[:2] - goal)):.0f} mm, z {toe[2]:.3f}; thigh {angle(hip, knee):.0f} shank {angle(knee, ankle):.0f} foot {angle(ankle, toe):.0f}, knee {np.round(knee, 2)}, ankle {np.round(ankle, 2)}", legs, flush=True)
    out[f"{lower}_{ahead}_{aside}_{lean}_{turned}"] = q
np.savez(R / "build/resting.npz", **out)
