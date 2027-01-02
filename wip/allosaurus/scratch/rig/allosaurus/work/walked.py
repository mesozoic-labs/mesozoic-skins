"""walked.py NAME [--frames N] [--set path=json ...] [--weigh] : builds the walk from gait.py and rigging.py as they stand, and measures it.
Saves build/NAME/ in the layout of quickpack: adult.xml, demo_skin/, walk.npz; and build/NAME.npz with the poses."""
import argparse, json, pickle, sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
from scipy.spatial import cKDTree
import gait


def rigged(weigh=False, say=print):
    """Meshes, weights and weighed bones. The masses are kept in a file, because weighing takes long and changes little."""
    made, shares = form(); t = time.time(); store = R / "build/bones.pkl"
    if weigh or not store.exists(): store.write_bytes(pickle.dumps(rigging.loaded(made, skeleton.bodies())))
    bones = pickle.loads(store.read_bytes()); fresh = skeleton.bodies()
    bones = {n: __import__("dataclasses").replace(fresh[n], mass=b.mass, middle=b.middle, size=b.size) for n, b in bones.items()}
    w = rigging.weights(made, shares, bones); say(f"weights and bones {time.time() - t:.1f} s, {sum(b.mass for b in bones.values()):.0f} kg")
    return made, w, bones


def model_of(bones):
    rig.write_model(R / "build/bones.xml", "allosaurus_fragilis", "The bones without their skin.", bones)
    return rig.load(R / "build/bones.xml")


def passing(made, w, bones, poser, poses, every=1):
    """How near the legs come to each other, first toes included."""
    v = np.vstack([made["hide"][0], made["claws"][0]]); table = np.vstack([w["hide"], w["claws"]]); names = list(bones)
    leg = {s: np.flatnonzero((table[:, [names.index(f"{s}_{n}") for n in ("shin", "foot", "toe_3", "tip_3", "toe_2", "tip_2", "toe_4", "tip_4")]].sum(1) > .6))[::4] for s in ("left", "right")}
    first = (np.abs(v[:, 1]) < .135) & (v[:, 2] > .09) & (v[:, 2] < .30) & (v[:, 0] < .13); out = []
    for i in range(0, len(poses), every):
        a, b = (poser.places(v[leg[s]], table[leg[s]], poses[i]) for s in ("left", "right"))
        d, k = cKDTree(b).query(a); j = d.argmin()
        part = [names[table[leg[s]][m].argmax()].split("_", 1)[1] + (" I" if first[leg[s]][m] else "") for s, m in (("left", j), ("right", k[j]))]
        out.append((1000 * d.min(), i, a[j, 2], " / ".join(part)))
    return out


def told(model, poses):
    """Steps of the joints, angles of the legs."""
    names = [model.joint(j).name for j in range(1, model.njnt)]
    q = np.degrees(poses[:, 7:]); step = np.abs(np.diff(np.vstack([q, q[:1]]), axis=0)); change = np.abs(np.diff(np.vstack([q, q[:2]]), 2, axis=0))
    print("largest steps of a frame:", {names[j]: round(float(step[:, j].max()), 1) for j in np.argsort(-step.max(0))[:6]})
    print("largest changes of a step:", {names[j]: round(float(change[:, j].max()), 1) for j in np.argsort(-change.max(0))[:6]})
    room = np.minimum(q - np.degrees(model.jnt_range[1:, 0]), np.degrees(model.jnt_range[1:, 1]) - q).min(0)
    print("nearest to a limit:", {names[j]: round(float(room[j]), 1) for j in np.argsort(room)[:5]})


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("--set", nargs="*", default=[]); a.add_argument("--weigh", action="store_true"); a.add_argument("--rounds", type=int, default=6); a = a.parse_args()
    made, w, bones = rigged(a.weigh); model = model_of(bones); c = json.loads(json.dumps(gait.WALK))
    for one in a.set:
        path, value = one.split("=", 1); *way, last = path.split("."); at = c
        for k in way: at = at[k]
        at[last] = json.loads(value)
    t = time.time(); walked = gait.prepared(model, bones, made, w, c); poses = walked(rounds=a.rounds); print(f"walk {time.time() - t:.0f} s, {len(poses)} frames")
    np.savez(R / f"build/{a.name}.npz", poses=poses); told(model, poses)
    near = passing(made, w, bones, Poser(bones), poses, 2); print("closest legs, mm:", [(round(x[0]), x[1], round(x[2], 2), x[3]) for x in sorted(near)[:5]])
    from quickpack import pack
    pack(R / f"build/{a.name}", "allosaurus_fragilis", bones, {n: (*made[n], w[n], COLORS[n]) for n in MESHES}, motion=poses, frame=((0.05, 0, 1.1), 1.5 * c["stride"] * c["strides"]), shadow=2.4)
