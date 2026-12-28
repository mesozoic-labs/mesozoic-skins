"""Put the training model beside the evidence as it stands now. Run it again when the evidence files are final.

    python compare_evidence.py [MODEL_MEASURED.json]      prints Markdown tables

Reads evidence/allosaurus/{model_measured,skeleton,movement}.json. Axes of both: x forward from the hip joints, y left,
z up from the ground, metres. Evidence = `recommendation` of skeleton.json; nothing is interpreted here except that the
"toe base" of the model's one toe hinge is compared with the base of the middle toe (III).
"""
import json, os, sys
from pathlib import Path
import numpy as np

HOME = Path("/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus")
E = Path(os.environ.get("EVIDENCE", HOME))  # or a frozen copy, e.g. W/evidence_0227
model = json.load(open(sys.argv[1] if len(sys.argv) > 1 else E / "model_measured.json"))
M = {q["id"]: q["value"] for q in model["quantities"]}
sk = json.load(open(E / "skeleton.json"))
R = sk["recommendation"]
J = {j["name"]: np.array(j["position"]) for j in R["joints"]}
S = {j["name"]: np.array(j["position"]) for j in R["spine_joints"]}
N, W = R["main_numbers"], R["weight"]
mj = lambda n: np.array(M[f"joint_l_{n}"])
hip, knee, ankle, toe = J["hip"], J["knee"], J["ankle"], J["base of toe III (middle)"]
d = lambda a, b: float(np.linalg.norm(a - b))
ang = lambda a, b: float(np.degrees(np.arctan2(b[0] - a[0], a[2] - b[2])))
f = lambda v, n=3: "(" + ", ".join(f"{c:.{n}f}" for c in v) + ")" if hasattr(v, "__len__") else f"{v:.{n}f}"

print(f"skeleton.json written {sk['written']}\n")
print("| Quantity | Model now | Evidence | Evidence / model |\n|---|---|---|---|")


def row(what, a, b, n=3, unit=""):
    ratio = "" if hasattr(a, "__len__") or not a else f"{b / a:.2f}"
    print(f"| {what} | {f(a, n)}{unit} | {f(b, n)}{unit} | {ratio} |")


row("hip joint, left", mj("hip_pitch"), hip)
row("knee", mj("knee"), knee)
row("ankle", mj("ankle"), ankle)
row("toe base (middle toe)", mj("mtp"), toe)
row("hip to knee", M["hip_knee"], d(hip, knee), 3, " m")
row("knee to ankle", M["knee_ankle"], d(knee, ankle), 3, " m")
row("ankle to toe base", M["ankle_mtp"], d(ankle, toe), 3, " m")
row("hip height", M["height_hip"], hip[2], 3, " m")
row("between the hip joints", M["width_hip_pitch"], 2 * hip[1], 3, " m")
row("between the toe bases", M["width_mtp"], 2 * toe[1], 3, " m")
for name, a, b, k in (("thigh", hip, knee, "angle_thigh_from_vertical"), ("shank", knee, ankle, "angle_shank_from_vertical"),
                      ("metatarsus", ankle, toe, "angle_metatarsus_from_vertical")):
    print(f"| {name} against the vertical | {M[k]:+.1f}° | {ang(a, b):+.1f}° | |")
for number, name, key in ((2, "toe II (inner)", "toe_ii"), (3, "toe III (middle)", "toe_iii"), (4, "toe IV (outer)", "toe_iv")):
    row(f"toe base to the claw tip of toe {number}", M[key + "_length_skin"], float(np.linalg.norm((J["bone tip of the claw of " + name] - toe)[:2])), 3, " m")
row("total length", M["total_length"], N["length_horizontal_m"], 2, " m")
row("snout tip ahead of the hips", M["x_snout"], N["snout_tip"][0], 3, " m")
row("snout tip above the hips", M["height_snout_skin"] - M["height_hip"], N["snout_tip"][2] - hip[2], 3, " m")
row("tail tip behind the hips", -M["x_tail_tip"], -N["tail_tip"][0], 3, " m")
row("tail tip above the hips", M["height_tail_tip"] - M["height_hip"], N["tail_tip"][2] - hip[2], 3, " m")
row("back over the hips, above the joints", M["height_back_over_hips"] - M["height_hip"], N["height_of_back_over_the_hips_m"] - hip[2], 3, " m")
row("joint of skull and neck, x", M["frame_head"][0], S["skull on neck"][0], 3, " m")
row("joint of skull and neck, above the hips", M["frame_head"][2] - M["height_hip"], S["skull on neck"][2] - hip[2], 3, " m")
row("snout tip to that joint", M["head_length_to_neck_joint"], N["snout_tip"][0] - S["skull on neck"][0], 3, " m")
row("base of the neck, x", M["frame_neck_base"][0], S["neck 1 (base)"][0], 3, " m")
row("first tail joint, x", M["joint_tail_base"][0], S["tail 1"][0], 3, " m")
row("shoulder", np.array(M["arm_shoulder"]), J["shoulder"])
row("shoulder to elbow", M["arm_upper_length"], d(J["shoulder"], J["elbow"]), 3, " m")
row("elbow to wrist", M["arm_forearm_length"], d(J["elbow"], J["wrist"]), 3, " m")
row("greatest depth of the trunk", M["trunk_depth_max"], N["greatest_body_depth_m"], 3, " m")
row("greatest width of the trunk", M["trunk_width_max"], N["greatest_body_width_m"], 3, " m")
row("width over the thighs", M["legs_outer_width"], N["width_over_the_thighs_m"], 3, " m")
row("total mass", M["mass_total"], W["value_kg"], 0, " kg")
row("center of mass ahead of the hips", M["com_from_hips"][0], W["centre_of_mass_ahead_of_hip_m"], 3, " m")
V = json.load(open(E / "movement.json"))["recommendation"]
print(f"\nEvidence mass range {W['range_kg'][0]}-{W['range_kg'][1]} kg. movement.json on the center of mass: {json.dumps(V.get('masses', {}).get('centre_of_mass', 'not given'))}")
print("What movement.json recommends:", *V.get("decide", [])[:1])
print("\n| What the evidence finds wrong with the model | Model | Evidence | Weight |\n|---|---|---|---|")
for r in V.get("contradictions_of_the_main_project_model", []):
    print(f"| {r['what']} | {r['model']} | {r['evidence']} | {r['weight'] or 'agrees'} |")

parts = dict(W["parts_kg"])
# Until 02:27 UTC `parts_kg` held BOTH sides under the names "..._each"; the volumes are per side.
parts.update({k: v * 1060 for k, v in W["parts_m3"].items() if k.endswith("_each")})
total = sum(v * (2 if k.endswith("_each") else 1) for k, v in parts.items())
print(f"\n| Part | Model, kg | Evidence, kg (sum {total:.0f}) |\n|---|---|---|")
print(f"| trunk with arms | {M['mass_pelvis']:.0f} | {parts['hip_part'] + parts['chest_and_belly'] + 2 * (parts['upper_arm_each'] + parts['forearm_each'] + parts['hand_each']):.0f} |")
print(f"| neck | {M['mass_neck']:.0f} | {parts['neck']:.0f} |\n| head | {M['mass_head']:.0f} | {parts['head']:.0f} |\n| tail | {M['mass_tail'][0]:.0f} | {parts['tail']:.0f} |")
for a, b in (("thigh", "thigh_each"), ("shin", "shank_each"), ("metatarsus", "metatarsus_each"), ("foot", "toes_each")):
    print(f"| {a}, each | {M['mass_l_' + a]:.1f} | {parts[b]:.1f} |")

table = np.array([(t["x"], t["top"], t["bottom"], t["half_width"]) if isinstance(t, dict) else t for t in model["station_table"]["rows"]]) \
    if isinstance(model.get("station_table"), dict) and "rows" in model["station_table"] else None
if table is None:
    table = np.array([(float(k.split("_")[1]), *v) for k, v in M.items() if k.startswith("station_")])
table = table[np.argsort(table[:, 0])]
print("\n| x | model: back, belly above the hips; half width | evidence: back, belly above the hips; half width |\n|---|---|---|")
for b in R["body_stations"]:
    t = [np.interp(b["x"], table[:, 0], table[:, i]) for i in (1, 2, 3)]
    print(f"| {b['x']:+.2f} | {t[0] - M['height_hip']:+.2f}, {t[1] - M['height_hip']:+.2f}; {t[2]:.2f} | "
          f"{b['top'] - hip[2]:+.2f}, {b['bottom'] - hip[2]:+.2f}; {b['half_width']:.2f} |")
