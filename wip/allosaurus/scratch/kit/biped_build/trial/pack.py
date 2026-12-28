"""pack.py: the tables of the checked evidence, evidence.json, as the scripts beside this file take them.

The first versions of the same tables (skeleton.json, head.json, surface.json, movement.json) are out of date. Meters and
degrees, the left side of the animal. What belongs to the head (HEAD, TEETH) is in mm and in the frame of the head.
"""
import json
from pathlib import Path
import numpy as np

R = json.loads(Path("/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/evidence.json").read_text())["recommendation"]


def rows(block, key="rows", columns=None):
    """The rows of a table as dictionaries, by the names of its columns."""
    return [dict(zip(columns or block["columns"], row)) for row in block[key]]


#: Joints by name, those of the left side without the ending _L, and the places where the backbone of the rig turns.
AT = {k.removesuffix("_L"): np.array(p, float) for k, p in R["joints"]["points"].items() if not k.endswith("_R")}
SPINE = {r["body"]: np.array(r["pivot"], float) for r in R["small_rig"]["rows"]}
#: Trunk and tail cut upright, and the neck cut square to its axis, from the head to the trunk.
STATIONS = rows(R["body_stations"])
NECK = [r | {"centre": (r["x"], 0.0, r["z"])} for r in rows(R["neck"])]
#: Slices of the five parts of leg and arm, and the flesh round each joint of toes and fingers.
LIMBS = {k: R["limb_slices"][k] | {"slices": rows(R["limb_slices"][k], columns=R["limb_slices"]["columns"])} for k in ("thigh", "shank", "metatarsus", "upper_arm", "forearm")}
TOES, FINGERS = ({k: v for k, v in R["toes_and_fingers_flesh"][part].items() if k in ("I", "II", "III", "IV")} for part in ("toes", "fingers"))
#: Under the foot: each pad with its place, size and direction, and the claws of the toes with their horn.
PADS = {r["pad"]: r for r in rows(R["feet_on_the_ground"]["pads"])}
TOE_CLAWS = {r["toe"]: r for r in rows(R["feet_on_the_ground"]["claws_with_horn"])}
FINGER_CLAWS = {k: R["hands"]["claws"][k] for k in FINGERS}
#: The head: neck joint in its own frame (mm) and in that of the body (m), and how far the snout points down (degrees).
HEAD = R["head"]
PLACE = HEAD["frame"]["to_the_body"]
TEETH = {"upper": rows(R["teeth"], "upper_left"), "lower": rows(R["teeth"], "lower_left"), "shape": R["teeth"]["shape"]}
#: The leg in the walk, one row for each 5 percent of the stride, the named poses, and the numbers of the 51 kinds of skin.
STRIDE = R["walk"]["hind_leg"]
POSES = R["named_poses"]["rows"]
SKIN = R["skin_map"]
#: What the animal weighs, kg, and how far its center of mass lies ahead of the hips, m.
KG, AHEAD = R["masses"]["use_kg"], R["masses"]["centre_of_mass"]["ahead_of_the_hip_joints_m"]
