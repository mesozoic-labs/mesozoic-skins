"""evidence_poses.py FORM.npz FOLDER: the named poses of the evidence with Walk.still, and the lying one with walk.stand.
FOLDER is that of walks.py. Saves the skin of each in FOLDER/poses.npz."""
import copy, sys, time
import mujoco
import numpy as np
from sculptkit import biped, rig, walk
from evidence_walk import WALK, WAY
from pack import POSES
sys.argv, ours = [sys.argv[0], sys.argv[1], sys.argv[2]], sys.argv[2]
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import walks as W  # Builds bones, weights, model and walk once more.
model, data, walked = W.model, W.data, W.walked
at = W.at
angle = lambda a, b: np.degrees(np.arctan2((b - a)[0], (a - b)[2]))
keep = {}
def told(name, q, p):
    data.qpos[:] = q
    mujoco.mj_kinematics(model, data); mujoco.mj_comPos(model, data)
    place = lambda n: data.body(n).xpos
    skin, claws = W.posed(W.v, W.w, q), W.posed(W.d["claws_v"] / 1000, W.claws, q)
    keep[f"hide_{name}"], keep[f"claws_{name}"] = skin.astype(np.float32), claws.astype(np.float32)
    hips = (place("left_thigh") + place("right_thigh")) / 2
    print(f"{name}: hips {hips[2]:.3f} m high (evidence {p['body']['hip_height_m']}), center of mass {data.subtree_com[1][0] - hips[0]:+.3f} m ahead of them, lowest place of the skin {1000 * skin[:, 2].min():.1f} mm")
    limits = np.degrees(model.jnt_range[1:]); room = np.minimum(np.degrees(q[7:]) - limits[:, 0], limits[:, 1] - np.degrees(q[7:]))
    print("   nearest to a limit:", {model.joint(j + 1).name: round(float(room[j]), 1) for j in np.argsort(room)[:3]})
    for side in ("left", "right"):
        hip, knee, ankle, toe = (place(f"{side}_{n}") for n in ("thigh", "shin", "foot", "toe_3"))
        mine = angle(hip, knee), angle(knee, ankle), angle(ankle, toe)
        theirs = [p["joints"][f"{side}_leg"][k] for k in ("thigh", "shank", "metatarsus")]
        x = p["feet"][side]["base_of_toe_III_m"][0]
        print(f"   {side:5}  thigh {mine[0]:5.1f} ({theirs[0]:5.1f})  shank {mine[1]:5.1f} ({theirs[1]:5.1f})  metatarsus {mine[2]:5.1f} ({theirs[2]:5.1f})  toe base ahead of the hips {toe[0] - hip[0]:5.2f} ({x:5.2f}), aside {abs(toe[1]):.2f}, knee aside {abs(knee[1]):.2f}")
def turns(p):
    j, out = p["joints"], {}
    for name, x in j["turns_against_standing_up_plus"].items():
        out[f"{name}_pitch"] = -x
    if isinstance(j["turned_left_by_rig_joint"], dict):
        out |= {f"{name}_yaw": x for name, x in j["turned_left_by_rig_joint"].items()}
    out |= {f"back_{i}_yaw": p["body"]["back_turned_left_deg"] / 3 for i in (1, 2, 3)} | {f"back_{i}_pitch": -p["body"]["back_front_end_up_deg"] / 3 for i in (1, 2, 3)}
    for side, way in (("left", 1), ("right", -1)):
        out |= {f"{side}_{n}": way * x for n, x in {"thigh_spread": 0, "thigh_turn": 3, "foot_turn": 0}.items()}
    return out
for p in POSES[:5]:
    feet = {}
    for side in ("left", "right"):
        x, y = p["feet"][side]["base_of_toe_III_m"]
        feet[f"{side}_hind"] = (x - at["left_toe_3"][0], abs(y) - at["left_toe_3"][1], p["feet"][side]["toes_outward_deg"], 13 - p["joints"][f"{side}_leg"]["metatarsus"])
    c = {"feet": feet, "weight": 0.5, "push": 0.06, "lower": at["left_thigh"][2] - p["body"]["hip_height_m"], "pitch": -p["body"]["pelvis_front_up_deg"], "turns": turns(p)}
    t0 = time.time(); q = walked.still(c); print(f"{time.time() - t0:.2f} s ", end="")
    told(p["name"].split(",")[0].replace(" ", "_"), q, p)
# Lying down the seat bears the weight and not the toes. So the body has its place, and only the legs have to be found.
p = POSES[5]
lean = 13 - p["joints"]["left_leg"]["metatarsus"]
_, high, pitch, toes = walked.feet["hind"].placed(np.deg2rad(lean))
print(f"lying: the foot leans {lean:.1f} degrees, base of the toes {1000 * high:.0f} mm high, pitch of the first bone {np.degrees(pitch):.1f}")
t, goals = {k: np.deg2rad(x) for k, x in turns(p).items()}, {}
for side, way in (("left", 1), ("right", -1)):
    x, y = p["feet"][side]["base_of_toe_III_m"]
    out = way * p["feet"][side]["toes_outward_deg"]
    axes = rig.turn("z", out) @ rig.turn("y", np.degrees(pitch))
    body = f"{side}_toe_3"
    t |= {f"{side}_{joint}": float(v) for joint, v in toes.items()}
    t |= {f"{side}_thigh_swing": np.deg2rad(-50), f"{side}_shin_knee": np.deg2rad(70), f"{side}_foot_ankle": np.deg2rad(-75)}
    goals[f"{side}_hind"] = [f"{side}_{j}" for j in W.LEG.joints], [(body, (0, 0, 0), (x, way * y, high), 1)], [(body, a, axes @ a, walk.ASKEW) for a in np.eye(3)[:2]]
place = np.array((0, 0, p["body"]["hip_height_m"]))
try:
    q = walk.stand(model, rig.pose(model, t, place, rig.turn("y", -p["body"]["pelvis_front_up_deg"])), goals)
    told("resting", q, p)
except ValueError as stop:
    print("lying:", stop)
np.savez(f"{ours}/poses.npz", hide_f=W.f, claws_f=W.d["claws_f"], **keep)
