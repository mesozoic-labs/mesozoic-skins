"""variants.py [--weigh] NAME[:path=json;path=json ...] ... : several walks and the named poses in one process, because every start takes long.
Each is saved like walked.py does it. The masses are those of build/bones.pkl, or new with --weigh."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from quickpack import pack

args = sys.argv[1:]; weigh = "--weigh" in args; args = [a for a in args if a != "--weigh"]; rounds = 6
if args and args[0].startswith("--rounds="): rounds = int(args.pop(0).split("=")[1])
made, w, bones = rigged(weigh); model = model_of(bones); poser = Poser(bones)
if weigh:
    from weigh import groups
    print({k: round(float(x), 1) for k, x in groups(bones).items()})
    m = np.array([b.mass for b in bones.values()]); c = np.sum([b.mass * (np.array(b.at) + b.middle) for b in bones.values()], 0) / m.sum(); print("center of mass against the hips", np.round(c - bones["trunk"].at, 3), flush=True)
for arg in args:
    name, _, changes = arg.partition(":"); c = json.loads(json.dumps(gait.WALK)); t = time.time(); print(f"\n== {name} {changes}", flush=True)
    for one in filter(None, changes.split(";")):
        path, value = one.split("=", 1); *way, last = path.split("."); at = c
        for k in way: at = at[k]
        at[last] = json.loads(value)
    try: walked = gait.prepared(model, bones, made, w, c); poses = walked(rounds=rounds)
    except ValueError as stop: print("  STOP", stop); continue
    print(f"{time.time() - t:.0f} s, {len(poses)} frames"); np.savez(R / f"build/{name}.npz", poses=poses); told(model, poses)
    near = passing(made, w, bones, poser, poses, 2); print("closest legs, mm:", [(round(x[0]), x[1], round(float(x[2]), 2), x[3]) for x in sorted(near)[:4]], flush=True)
    pack(R / f"build/{name}", "allosaurus_fragilis", bones, {n: (*made[n], w[n], COLORS[n]) for n in MESHES}, motion=poses, frame=((0.05, 0, 1.1), 1.5 * c["stride"] * c["strides"]), shadow=2.4)
    if name == "poses" or "poses" in args:
        pass
walked = gait.prepared(model, bones, made, w, gait.WALK)
try:
    still = gait.stills(walked); np.savez(R / "build/stills.npz", **still); print("\nposes:", list(still)); told(model, np.array([*still.values()])) if still else None
except ValueError as stop: print("  STOP in the poses:", stop)
