"""kneeout.py POSE SPREAD,TURN,FOOT ... : a named pose with other preferences for the joints that the ground leaves free; counts the places where knee and belly cut into each other."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from sculptkit import crossing
made, w, bones = rigged(); model = model_of(bones); walked = gait.prepared(model, bones, made, w); v, f = made["hide"][:2]; poser = Poser(bones); names = list(bones)
near = (v[:, 0] > -.3) & (v[:, 0] < 1.0) & (v[:, 2] > .55) & (v[:, 2] < 1.7); keep = np.flatnonzero(near); new = np.full(len(v), -1); new[keep] = np.arange(len(keep)); g = new[f]; g = g[(g >= 0).all(1)]
pose = sys.argv[1]; base = gait.MOVES[pose]; adr = {model.joint(j).name: int(model.jnt_qposadr[j]) for j in range(1, model.njnt)}
for one in sys.argv[2:]:
    spread, turn, foot = map(float, one.split(",")); t = time.time()
    extra = {"left_thigh_spread": spread, "right_thigh_spread": -spread, "left_thigh_turn": turn, "right_thigh_turn": -turn, "left_foot_turn": foot, "right_foot_turn": -foot}
    gait.MOVES = {pose: base | {"turns": base["turns"] | extra}}
    try: q = gait.stills(walked)[pose]
    except Exception as e: print(one, "fails:", str(e)[:200]); continue
    now = poser.places(v[keep], w["hide"][keep], q); e = crossing.itself(now, g); main = np.array(names)[w["hide"][keep].argmax(1)]
    print(one, len(e), "edges", {s: int((now[e].mean((1, 2)) if False else (v[keep][e].mean(1)[:, 1] * k > 0)).sum()) for s, k in (("left", 1), ("right", -1))}, {n: round(float(np.degrees(q[adr[n]])), 1) for n in ("left_thigh_swing", "left_thigh_spread", "left_thigh_turn", "left_shin_knee", "left_foot_tilt", "left_foot_turn", "right_thigh_spread", "right_thigh_turn")}, f"{time.time() - t:.0f} s", flush=True)
    np.savez(R / f"build/{pose}_{one.replace(',', '_')}.npz", q=q)
