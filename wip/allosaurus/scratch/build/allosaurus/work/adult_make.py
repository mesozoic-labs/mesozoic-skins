"""Lays out allosaurus_fragilis/sculpt/adult.json: tables from the evidence (tables.py) and the choices of the sculpt."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import docs as N
import tables as T
from layout_json import save

R, H = T.R, T.H
spec = {}
spec["about"] = N.ABOUT | {"sources": N.SOURCES}
J = R["joints"]["points"]
spec["joints"] = {
    "hip": J["hip_L"], "knee": J["knee_L"], "ankle": J["ankle_L"],
    "shoulder": J["shoulder_L"], "elbow": J["elbow_L"], "wrist": J["wrist_L"],
    "skull": J["skull_on_neck"], "jaw": J["jaw"],
}
spec["stations"] = {
    "exponent": 2.25,
    "rows": T.stations(),
    "under_the_muscles": [[-2500, 0, 0], [-1900, 2, 0], [-1560, 5, 1], [-1250, 7, 8], [-640, 9, 8], [-520, 9, 9], [-300, 8, 3], [-140, 6, 4], [0, 5, 0], [300, 0, 0],
                          [1440, 0, 0], [1497, 3, 6], [1560, 6, 0], [1680, 8, 3], [1800, 9, 5], [1990, 7, 7], [2070, 5, 8], [2140, 2, 1], [2200, 0, 0]],
    "ridge": {"where": [[-3000, 0], [-2300, 1], [1420, 1], [1700, 0]], "from": 0.55, "narrower": 0.28},
    "keel": {"where": [[-80, 0], [60, 1], [180, 1], [300, 0.35], [340, 0.1], [400, 0]], "from": 0.45, "narrower": 0.34},
}
spec["head"] = {"place": {"neck_joint": [15, 0, 196], "down": 2.5}, "cuts": T.head_cuts()}
shape = R["teeth"]["shape"]
at = list(shape["length_kept_at_height"])
spec["teeth"] = {
    "shape": {"at": [float(a) for a in at], "length": [shape["length_kept_at_height"][a] for a in at],
              "width": [shape["width_kept_at_height"][a] for a in at]},
    "blunt": 0.12, "root": {"deep": 10, "slimmer": 0.55},
    "upper": T.teeth("upper_left"), "lower": T.teeth("lower_left"),
    "grown": {
        "upper": {"left": T.grown("upper_left"),
                  "right": [1, 0.9, 0.3, 1, 0.9, 1, 0.95, 0.4, 0.95, 1, 0.25, 0.95, 1, 0.35, 0.95, 1, 0.8, 1, 0.35, 1, 0.75, 1]},
        "lower": {"left": T.grown("lower_left"), "right": [1, 0.9, 1, 0.3, 1, 0.95, 0.5, 1, 0.95, 0.35, 1, 0.9, 0.6, 1, 0.8, 1]},
    },
}
spec["mouth"] = {
    "line": H["lips"]["line_mouth_shut_xz"],
    "upper_lip": {"edge": 4, "root": 10}, "lower_lip": {"edge": 6.5, "root": 12},
    "gums": {"upper": 8, "lower": 6, "scallop": 2.6, "inner_slope": 12},
    "behind_the_teeth": {"upper": [[272, 87, 84, 4], [245, 86, 80, 6], [205, 78, 78, 8], [160, 58, 70, 8], [120, 38, 46, 8], [80, 26, 20, 8], [50, 12, 2, 6]],
                         "lower": [[355, 68, 42, 4], [325, 72, 46, 6], [290, 77, 47, 8], [250, 80, 38, 9], [205, 74, 20, 9], [160, 57, -8, 9], [120, 38, -20, 9], [80, 26, -28, 8], [50, 12, -22, 6]]},
    "palate": {
        "height": [[646, 60], [632, 70], [610, 84], [585, 98], [555, 111], [520, 113], [480, 113], [440, 115], [400, 120],
                   [350, 127], [310, 131], [280, 129], [250, 121], [220, 110], [190, 101], [160, 88], [120, 62], [80, 30], [50, 4]],
        "wall": 14,
        "ridges": {"where": [478, 578], "apart": 7.5, "height": 1.5, "bow": -0.009},
        "inner_nostrils": {"where": [345, 482], "beside_the_midline": [17, 10], "half_width": 5.5, "deep": 13},
    },
    "tongue": {"sections": [[588, 1, 15, 13], [584, 9, 19, 13], [575, 14, 22, 12], *H["tongue"]["sections_x_halfwidth_topz_bottomz"][1:],
                            [200, 54, 32, -62], [160, 43, 24, -48], [120, 30, 10, -36], [80, 19, -10, -36], [50, 8, -18, -26]], "groove": 3},
    "pocket": [[652, 52], [644, 34], [634, 25], [622, 20], [605, 18], [580, 20], [555, 22], [520, 14], [485, 9], [450, 13], [420, 20],
               [395, 24], [370, 28], [345, 36], [315, 45], [290, 50], [262, 46]],
    "gullet_to": 46,
    "rim": [[240, 94], [215, 78], [180, 52], [130, 36], [90, 28], [60, 18], [44, 0]],
    "corner": 48, "corner_round": 0.62, "bands": {"apart": 11, "height": 1.7, "reach": 44, "to": 150},
    "cheek": [[262, 64, 14, 60], [240, 46, 20, 75], [215, 30, 24, 80], [180, 14, 24, 75], [130, 0, 26, 60], [90, -6, 28, 55],
              [30, -10, 30, 50], [-130, -10, 40, 55]],
    "throat": [-130, 125],
}
spec["joints"]["toes"] = J["toe_III_base_L"]
spec["limbs"] = T.limbs()
spec["bends"] = {"rows": [["knee", [0, 0, 0], [110, 104, 114], 40], ["ankle", [4, 45, -4], [64, 50, 76], 26], ["ankle", [4, -44, -4], [66, 49, 78], 26],
                 ["elbow", [0, 0, 0], [54, 50, 54], 22], ["wrist", [0, 0, 0], [40, 36, 40], 16]]}
spec["toes"] = T.toes()
#: Under tendons, skin rolls and the pads' blends the flesh of the toes stays lower than the skin of the evidence.
for name, less in {"II": [0, 5, 4], "III": [0, 5, 4, 3], "IV": [0, 5, 5, 4, 3]}.items():
    for i, mm in enumerate(less):
        spec["toes"][name]["above"][i] = round(spec["toes"][name]["above"][i] - mm, 1)
toe_shape = {"waist": 0.86, "dip": 0.84, "clear": [46, 7, 4], "square": 2.4, "blend": 26, "root": [-36, 0.17, 18], "hidden": 0.3, "end": [[0.9, 10], [0.62, 20], [0.2, 27]]}
foot_flesh = [[[36, 218, 66], [56, 86, 46], 30, 0], [[104, 236, 52], [70, 66, 32], 24, 20], [[96, 150, 54], [74, 52, 32], 24, -12]]
pads = {"rows": T.pads(), "middle": 0.3,
                "creases": {"under": {"II": [1], "III": [1, 2], "IV": [1, 2]}, "width": 6, "depth": 14}}
spec["fingers"] = T.fingers()
palm = {
    "up_the_arm": 0.2, "half_thick": [37, 32, 27, 25], "half_broad": [45, 44, 53, 50], "blend": 18, "from": 0.55, "waist": 0.76, "finger_blend": 10,
    "balls": [[[1222, 216, 1028], [40, 19, 24], 16, -49], [[1206, 216, 972], [30, 17, 36], 14, 0], [[1170, 230, 1046], [24, 27, 44], 20, 0]],
}
import fold_forms as D
spec["hand"], spec["foot"] = {"palm": palm} | D.HAND, {"toe_shape": toe_shape, "flesh": foot_flesh, "pads": pads} | D.FOOT
spec["webs"], spec["injury"], spec["folds"] = D.WEBS, {"rows": D.INJURY}, D.FOLDS
spec["finger_claws"] = {
    "I": {"length": 231, "arc": 154, "height": 64, "width": 33.3, "blunt": 0.03, "reach": 149, "seed": 4},
    "II": {"length": 185, "arc": 154, "height": 51, "width": 27.3, "blunt": 0.03, "reach": 117, "seed": 5},
    "III": {"length": 119, "arc": 154, "height": 34, "width": 19.3, "blunt": 0.03, "reach": 82, "seed": 6}}
spec["toe_claws"] = {
    "II": {"length": 131, "size": 1.02, "blunt": 0.17, "seed": 7}, "III": {"length": 128, "size": 0.99, "blunt": 0.17, "seed": 8},
    "IV": {"length": 98, "size": 0.77, "blunt": 0.17, "seed": 9}, "I": {"length": 74, "size": 0.58, "blunt": 0.12, "seed": 10}}
import forms
import face_forms as F
spec |= {"head_forms": F.FORMS, "head_furrows": F.FURROWS, "nose_rims": F.RIMS, "crests": F.CRESTS, "brow": F.BROW, "eye": F.EYE, "nostril": F.NOSTRIL, "ear": F.EAR}
spec["muscle_edges"], spec["muscles"], spec["cords"], spec["furrows"], spec["bony"] = forms.EDGES, forms.MUSCLES, forms.CORDS, forms.FURROWS, forms.BONY
import rig_forms as G
spec["skeleton"] = {"middle": G.middle(), "limbs": G.LIMBS}
spec["movement"] = {"limits": G.limits(), "masses": {"head": 990, "neck": 930, "chest": 740, "chest_from": 280, "rest": 1060}}
import evidence_table, skin_tables, color_tables
spec["skin"], spec["colors"] = skin_tables.section(), color_tables.section()
spec["evidence"] = {"origin": list(N.ORIGIN)} | evidence_table.section()
missing = set(spec) - set(N.DOCS) - {"about", "evidence"}
assert not missing and set(N.DOCS) <= set(spec), (missing, set(N.DOCS) - set(spec))
for name, words in N.DOCS.items():
    assert not set(words) & set(spec[name]), name
    spec[name] |= words
#: The rigger owns movement and the bones, another helper the stage.
save(Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt/adult.json"), spec, others=("skeleton", "movement", "stage"))
