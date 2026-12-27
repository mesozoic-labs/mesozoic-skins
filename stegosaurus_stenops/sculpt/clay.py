"""Clay pictures of the sculpt.

python clay.py MESH.npz OUT.png side hero face ...       views of a finished or a preview mesh
python clay.py MESH.npz OUT.png side --bones             the skeleton inside the body, both with an outline
python clay.py MESH.npz OUT.png sheet                    a contact sheet of the whole animal
python clay.py MESH.npz OUT.png details                  a second sheet: hips, elbows, knees, shoulder, throat
python clay.py MESH.npz OUT.png close                    a third one: collars, spikes, face, feet
python clay.py head OUT.png face face_34 --voxel 3       sculpt one region of animal.REGIONS quickly and look at it
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import animal
import skeleton
from sculptkit import studio

#: Target in mm, distance in mm, azimuth (0 = from the front, 90 = from the animal's left), elevation, lens.
VIEWS = {
    "side": ((-20, 0, 1190), 13400, 90, 2, 80),
    "side_right": ((-20, 0, 1190), 13400, 270, 2, 80),
    "hero": ((300, 0, 1120), 11500, 42, 5, 80),
    "hero_right": ((300, 0, 1120), 11500, -42, 5, 80),
    "front": ((700, 0, 1190), 14600, 0, 3, 196),
    "back": ((0, 0, 1190), 14600, 180, 6, 196),
    "rear34": ((-300, 0, 1200), 11600, 138, 10, 80),
    "top": ((-20, 0, 1200), 14000, 90, 89, 80),
    "below": ((-20, 0, 1200), 14000, 90, -89, 80),
    "top_long": ((-20, 0, 1200), 15600, 0, 89, 92),
    "below_long": ((-20, 0, 1200), 15600, 0, -89, 92),
    "face": ((2640, 0, 1165), 1650, 90, 2, 100),
    "face_right": ((2640, 0, 1165), 1650, 270, 2, 100),
    "face_34": ((2650, 0, 1160), 1650, 40, 6, 100),
    "face_front": ((2660, 0, 1160), 1650, 6, 2, 100),
    "face_top": ((2620, 0, 1180), 1650, 90, 80, 100),
    "face_low": ((2640, 0, 1150), 1650, 55, -26, 100),
    "eye": ((2582, 62, 1192), 430, 62, 4, 100),
    "beak": ((2770, 10, 1090), 430, 42, 2, 100),
    "beak_side": ((2765, 20, 1090), 430, 92, 2, 100),
    "neck": ((1950, 0, 1100), 4200, 80, 4, 90),
    "neck_34": ((1950, 0, 1100), 4200, 40, 10, 90),
    "nape": ((1900, 0, 1200), 4200, 130, 32, 90),
    "throat": ((2100, 0, 1000), 4000, 50, -24, 90),
    "chest": ((1500, 0, 950), 4200, 12, 0, 90),
    "shoulder": ((1300, 200, 950), 4400, 85, 4, 90),
    "shoulder_34": ((1350, 200, 950), 4400, 40, 6, 90),
    "arm": ((1200, 300, 500), 3000, 90, 3, 90),
    "arm_front": ((1200, 300, 500), 3000, 20, 4, 90),
    "arm_back": ((1200, 300, 500), 3000, 160, 5, 90),
    "hand": ((1220, 270, 110), 1500, 50, 18, 90),
    "hand_side": ((1220, 270, 110), 1500, 95, 5, 90),
    "hand_front": ((1240, 270, 110), 1500, 20, 10, 90),
    "flank_34": ((600, 200, 1200), 6000, 50, 10, 90),
    "belly": ((600, 0, 900), 6000, 60, -24, 90),
    "hip": ((0, 200, 1250), 5600, 90, 4, 90),
    "hip_34": ((0, 200, 1250), 5600, 140, 14, 90),
    "hip_front": ((100, 200, 1250), 5600, 40, 14, 90),
    "hip_top": ((230, 0, 1500), 5000, 90, 78, 90),
    "hip_corner": ((400, 480, 1440), 2700, 132, 26, 90),
    "elbow": ((1130, 320, 590), 2100, 88, 5, 90),
    "elbow_front": ((1150, 300, 590), 2100, 25, 5, 90),
    "elbow_back": ((1130, 300, 590), 2100, 158, 8, 90),
    "knee": ((60, 300, 720), 2100, 70, 4, 90),
    "knee_front": ((60, 300, 720), 2100, 12, 4, 90),
    "knee_back": ((60, 300, 720), 2100, 152, 6, 90),
    "thigh": ((0, 300, 1000), 3600, 80, 3, 90),
    "thigh_front": ((50, 300, 1000), 3600, 25, 5, 90),
    "foot": ((0, 285, 110), 1500, 55, 18, 90),
    "foot_side": ((0, 285, 110), 1500, 95, 5, 90),
    "foot_front": ((20, 285, 110), 1500, 20, 10, 90),
    "soles": ((640, 0, 0), 4600, 90, -84, 90),
    "tail": ((-1300, 0, 1500), 6400, 95, 4, 90),
    "tail_34": ((-900, 0, 1500), 6000, 145, 14, 90),
    "tail_end": ((-2400, 0, 1650), 3400, 120, 14, 90),
    "spikes": ((-2660, 0, 1650), 2300, 142, 16, 90),
    "spikes_top": ((-2640, 0, 1650), 2700, 180, 58, 90),
    "spike_tip": ((-2690, 300, 1745), 1000, 118, 12, 90),
    "vent": ((-420, 0, 1300), 2600, 150, -22, 90),
    "plates": ((-300, 0, 2050), 5200, 100, 6, 90),
    "plates_back": ((-450, 0, 1300), 9000, 162, 16, 92),
    "plates_top": ((-100, 0, 1900), 9000, 90, 75, 90),
    "collar": ((-250, 0, 1920), 1700, 120, 18, 90),
    "collar_front": ((250, 60, 1850), 1500, 60, 22, 90),
    "collar_neck": ((2100, 0, 1260), 1700, 60, 18, 90),
}
COLORS = {
    "hide": (0.33, 0.30, 0.265),
    "mouth": (0.33, 0.17, 0.15),
    "teeth": (0.40, 0.36, 0.28),
    "plates": (0.36, 0.27, 0.17),
    "horn": (0.27, 0.215, 0.155),
    "hooves": (0.25, 0.20, 0.15),
    "eyes": (0.04, 0.032, 0.025),
}
#: The skeleton, and the body when it stands round the skeleton.
BONE, FLESH = (0.80, 0.75, 0.62), (0.36, 0.17, 0.12)
#: The rows of the contact sheets: the size of a cell and its views.
SHEETS = {
    "sheet": [
        ((1200, 620), ("side", "hero")),
        ((600, 620), ("front", "back", "top_long", "below_long")),
        ((1200, 760), ("face", "face_34")),
        ((800, 600), ("hand", "foot", "plates_back")),
    ],
    "details": [
        ((800, 600), ("hip_top", "hip_34", "hip_corner")),
        ((800, 600), ("elbow", "elbow_front", "elbow_back")),
        ((800, 600), ("knee", "knee_front", "knee_back")),
        ((800, 600), ("shoulder_34", "throat", "vent")),
    ],
    "close": [
        ((800, 600), ("collar", "collar_front", "collar_neck")),
        ((800, 600), ("spikes", "spikes_top", "spike_tip")),
        ((800, 600), ("eye", "beak", "face_low")),
        ((800, 600), ("foot_front", "hand_front", "soles")),
    ],
}


def load(path):
    with np.load(path) as data:
        return {name: (data[f"{name}_v"], data[f"{name}_f"]) for name in COLORS if f"{name}_v" in data}


def shoot(path, made, rows, samples=16, bones=False):
    """Pictures on one page, of the animal or of the skeleton inside it. rows holds the size of the pictures in each row
    and their views."""
    colors, inside = COLORS, None
    if bones:
        colors = COLORS | {"hide": FLESH}
        # Plates and spikes would hide the back behind their own bones.
        body = {name: mesh for name, mesh in skeleton.standing().items() if not name.startswith(("plate", "spike"))}
        inside = {name: (*mesh, BONE) for name, mesh in body.items()}
    rows = [(size, [VIEWS[view] if isinstance(view, str) else view for view in views]) for size, views in rows]
    studio.clay_page(path, {name: (*mesh, colors[name]) for name, mesh in made.items()}, rows, samples, inside)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh", help="a mesh file or the name of a region")
    parser.add_argument("out")
    parser.add_argument("views", nargs="+", choices=[*VIEWS, *SHEETS], metavar="view")
    parser.add_argument("--voxel", type=float)
    parser.add_argument("--size", default="700x440")
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--columns", type=int, default=2)
    parser.add_argument("--bones", action="store_true", help="show the skeleton inside the body")
    args = parser.parse_args()
    if {*args.views} & {*SHEETS} and (args.bones or len(args.views) > 1):
        parser.error("a sheet stands alone and has no --bones")
    if args.voxel and args.mesh not in animal.REGIONS:
        parser.error("--voxel is for a region, not for a finished mesh")
    made = animal.preview(args.mesh, args.voxel) if args.mesh in animal.REGIONS else load(args.mesh)
    size = tuple(int(n) for n in args.size.split("x"))
    rows = [(size, args.views[i : i + args.columns]) for i in range(0, len(args.views), args.columns)]
    shoot(args.out, made, SHEETS.get(args.views[0]) or rows, args.samples, args.bones)
