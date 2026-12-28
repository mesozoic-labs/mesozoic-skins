"""Lays out allosaurus_fragilis/sculpt/adult.json: tables from the evidence (tables.py) and the choices of the sculpt."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import tables as T
from layout_json import save

R, H = T.R, T.H
spec = {}
spec["about"] = {
    "units": "joints in meters, all else in mm",
    "state": "Unfinished. Only joints, stations and head are here. Their basis, confidence, range and sources are still"
    " missing, and so are the sections of mouth, teeth, limbs, muscles, folds, eyes, claws, movement and evidence. Some"
    " rows of head.cuts are smoothed by hand: roof at x 280 to 180, lower jaw at x 656 to 625.",
}
J = R["joints"]["points"]
spec["joints"] = {
    "hip": J["hip_L"], "knee": J["knee_L"], "ankle": J["ankle_L"],
    "shoulder": J["shoulder_L"], "elbow": J["elbow_L"], "wrist": J["wrist_L"],
    "skull": J["skull_on_neck"], "jaw": J["jaw"],
}
spec["stations"] = {
    "exponent": 2.25,
    "rows": T.stations(),
    "ridge": {"where": [[-3000, 0], [-2300, 1], [1420, 1], [1700, 0]], "from": 0.55, "narrower": 0.28},
    "keel": {"where": [[-80, 0], [80, 1], [420, 1], [560, 0]], "from": 0.45, "narrower": 0.34},
}
spec["head"] = {"place": {"neck_joint": [15, 0, 196], "down": 2.5}, "cuts": T.head_cuts()}
save(Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt/adult.json"), spec)
