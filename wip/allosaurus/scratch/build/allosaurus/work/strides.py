"""strides.py FORM.npz RIG.npz OUT_PREFIX [views]: the walk of the engineer's trial with my mesh and trial weights: eight moments in pictures,
how long the edges of the skin get, and where skin passes through skin. Saves OUT_PREFIX_walk.npz (poses)."""
import copy, dataclasses, sys, time
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from posed import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import skeleton
from sculptkit import biped, crossing, studio, walk
sys.path.append("/tmp/claude-0/s/175075497205/scratchpad/kit/biped_build/trial")
from evidence_walk import WALK, WAY
import clay
from PIL import Image, ImageDraw
form, trial, out = sys.argv[1:4]
t0 = time.time(); say = lambda *a: print(f"{time.time() - t0:5.1f} s ", *a, flush=True)
animal = Animal(form, trial); r = np.load(trial)
B = {n: dataclasses.replace(b, mass=float(r["mass"][i]), middle=r["middle"][i], size=r["size"][i]) for i, (n, b) in enumerate(skeleton.bodies().items())}
assert list(B) == animal.names
BACK, NECK, TAILS = tuple(f"back_{i}" for i in (1, 2, 3)), tuple(f"neck_{i}" for i in range(1, 6)), tuple(f"tail_{i}" for i in range(1, 12))
LEG = biped.Leg(bones=("thigh", "shin", "foot"), joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt", "foot_turn"),
                effort=(2, 2, 2, 1, 1.5, 1, 1, 0.6), digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")))
NAMES = walk.Names(legs={"hind": LEG}, neck=NECK, tail=TAILS, head="skull")
c = copy.deepcopy(WALK)
(hv, hf, hw), (cv, _, cw) = animal.mesh["hide"], animal.mesh["claws"]
places, table = np.vstack([hv, cv]), np.vstack([hw, cw])
own = places[:, 1] > 0
skin = biped.underfoot(places[own], table[own], B, LEG)
walked = biped.Walk(animal.model, B, NAMES, c, skin, 0.03)
turn = walked.angles[:, 0] - walked.angles[:, 0].mean()
for name in BACK: walked.turns[f"{name}_yaw"] = -0.4 / len(BACK) * turn
for side, half in (("left", 0.5), ("right", 0.0)):
    walked.turns[f"{side}_upper_arm_swing"] = np.deg2rad(4) * np.cos(2 * np.pi * (walked.t - half - 0.1))
    walked.turns[f"{side}_forearm_elbow"] = np.deg2rad(3) * np.cos(2 * np.pi * (walked.t - half - 0.2))
for side, way in (("left", 1), ("right", -1)):
    for name, x in WAY.items(): walked.turns[f"{side}_{name}"] = np.full(len(walked.t), np.deg2rad(way * x))
    share = (walked.t - walked.order[f"{side}_hind"]) % 1
    shut = np.sin(np.pi * np.clip((share - c["down"]["hind"]) / (1 - c["down"]["hind"]), 0, 1)) ** 2
    walked.turns[f"{side}_toe_2_turn"], walked.turns[f"{side}_toe_4_turn"] = np.deg2rad(way * 10) * shut, np.deg2rad(way * -11) * shut
poses = walked(say=say)
say(f"{len(poses)} poses")
np.savez(f"{out}_walk.npz", qpos=poses)
edge = crossing.edges(hf); long = np.linalg.norm(hv[edge[:, 0]] - hv[edge[:, 1]], axis=1)
frames, pics = [int(k) for k in np.linspace(0, c["frames"], 8, endpoint=False)], []
at_home = {tuple(e) for e in crossing.itself(hv, hf)}
SIZE = (620, 620)
for i, k in enumerate(frames):
    q = poses[k]; bent = animal.places(hv, hw, q)
    ratio = np.linalg.norm(bent[edge[:, 0]] - bent[edge[:, 1]], axis=1) / long
    say(f"moment {i} (frame {k}): edges {np.percentile(ratio, 0.1):.2f} to {np.percentile(ratio, 99.9):.2f} times as long, the worst {ratio.max():.2f} near {np.round(1000 * hv[edge[ratio.argmax(), 0]]).astype(int).tolist()}, the least {ratio.min():.2f} near {np.round(1000 * hv[edge[ratio.argmin(), 0]]).astype(int).tolist()}")
    hits = np.array([e for e in map(tuple, crossing.itself(bent, hf)) if e not in at_home]).reshape(-1, 2)
    if len(hits):
        p = 1000 * hv[hits].mean(1); pairs = cKDTree(p).query_pairs(60, output_type="ndarray")
        n, mine = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(p),) * 2), directed=False)
        for m in sorted(range(n), key=lambda m: -(mine == m).sum())[:5]:
            say(f"    {int((mine == m).sum())} edges pass through skin near {np.round(p[mine == m].mean(0)).astype(int).tolist()} (place in the sculpture), {np.round(np.ptp(p[mine == m], axis=0)).astype(int).tolist()} mm wide")
    meshes = animal(q=q); shift = np.array([1000 * q[0], 1000 * q[1], 0])
    meshes = {n: (v - shift, f, col) for n, (v, f, col) in meshes.items()}
    for view in (((60, 0, 1010), 7400, 90, 2, 92), ((200, 0, 1010), 7400, 22, 2, 92)):
        studio.clay_page(f"{out}_one.png", meshes, [(SIZE, [view])], 5)
        im = Image.open(f"{out}_one.png").convert("RGB"); ImageDraw.Draw(im).text((8, 6), f"moment {i + 1} of 8", fill=(255, 255, 255)); pics.append(im)
page = Image.new("RGB", (4 * SIZE[0], 4 * SIZE[1]))
for i, im in enumerate(pics):  # Each moment from the side and from the front, one above the other.
    k, below = divmod(i, 2); page.paste(im, ((k % 4) * SIZE[0], (2 * (k // 4) + below) * SIZE[1]))
page.save(f"{out}_walk.png"); say("saved")
