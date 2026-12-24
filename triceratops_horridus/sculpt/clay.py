"""Clay pictures of the sculpt.

python clay.py MESH.npz OUT.png side hero head_side ...   views of a finished or a preview mesh
python clay.py MESH.npz OUT.png side --bones              the skeleton inside the body, both with an outline
python clay.py MESH.npz OUT.png sheet                     a contact sheet of the whole animal
python clay.py MESH.npz OUT.png details                   a second sheet with the parts that decide
python clay.py head OUT.png head_side head_34 --voxel 7   sculpt one region of animal.REGIONS quickly and look at it
"""

import argparse
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import animal
import skeleton
from sculptkit import studio

#: Target in mm, distance in mm, azimuth (0 = from the front, 90 = from the animal's left), elevation, lens.
VIEWS = {
    "side": ((550, 0, 1290), 17600, 90, 2, 80),
    "side_right": ((550, 0, 1290), 17600, 270, 2, 80),
    "hero": ((1000, 0, 1180), 13800, -42, 5, 80),
    "hero_left": ((1000, 0, 1180), 13800, 42, 5, 80),
    "front": ((900, 0, 1290), 14600, 0, 3, 158),
    "back": ((0, 0, 1290), 14600, 180, 8, 158),
    "rear34": ((250, 0, 1250), 14600, 138, 12, 80),
    "top": ((420, 0, 1200), 17000, 90, 89, 80),
    "below": ((420, 0, 1200), 17000, 90, -89, 80),
    "top_long": ((550, 0, 1200), 18600, 0, 89, 80),
    "below_long": ((550, 0, 1200), 18600, 0, -89, 80),
    "head_side": ((3200, 0, 1450), 6000, 90, 2, 90),
    "head_34": ((3200, 0, 1440), 6000, 40, 8, 90),
    "head_front": ((3130, 0, 1450), 6200, 0, 4, 90),
    "head_rear": ((2950, 0, 1450), 6200, 140, 14, 90),
    "head_top": ((3150, 0, 1420), 6200, 90, 80, 90),
    "head_low": ((3130, 0, 1350), 6000, 55, -24, 90),
    "face": ((3420, 0, 1180), 3000, 62, 4, 100),
    "eye": ((3270, 200, 1490), 1250, 62, 4, 100),
    "brow": ((3330, 150, 1620), 1900, 48, 8, 100),
    "brow_front": ((3330, 0, 1600), 2400, 8, 8, 100),
    "cheek": ((3000, 350, 1260), 1700, 88, 2, 100),
    "snout": ((3640, 40, 960), 1700, 55, 4, 100),
    "mouth": ((3450, 100, 950), 1900, 85, 0, 100),
    "ear": ((2850, 350, 1330), 1700, 110, 4, 100),
    "nape": ((2350, 0, 1800), 5200, 128, 32, 90),
    "neck": ((2300, 0, 1450), 5400, 82, 4, 90),
    "throat": ((2400, 0, 1100), 5200, 50, -26, 90),
    "chest": ((2000, 0, 1200), 6000, 22, 2, 90),
    "shoulder": ((1700, 300, 1400), 5200, 80, 5, 90),
    "arm": ((1550, 500, 640), 3800, 80, 3, 90),
    "arm_front": ((1550, 500, 640), 3800, 18, 4, 90),
    "arm_front_right": ((1550, -500, 640), 3800, -18, 4, 90),
    "arm_back": ((1550, 500, 640), 3800, 150, 6, 90),
    "elbow": ((1330, 600, 860), 2000, 105, 5, 90),
    "hand": ((1720, 540, 190), 1900, 62, 16, 90),
    "hand_front": ((1720, 540, 190), 1900, 24, 12, 90),
    "hand_side": ((1690, 540, 190), 1900, 100, 6, 90),
    "flank": ((700, 200, 1500), 6500, 85, 4, 90),
    "flank34": ((600, 200, 1500), 6500, 50, 10, 90),
    "belly": ((700, 0, 1000), 6500, 60, -24, 90),
    "hip": ((-100, 200, 1700), 6500, 98, 6, 90),
    "hip34": ((-200, 200, 1700), 6500, 135, 14, 90),
    "back34": ((400, 0, 2200), 7000, 118, 36, 90),
    "leg": ((50, 480, 760), 4600, 85, 3, 90),
    "leg_front": ((50, 480, 760), 4600, 20, 3, 90),
    "leg_back": ((50, 480, 760), 4600, 160, 5, 90),
    "knee": ((170, 560, 1100), 2400, 65, 4, 90),
    "ankle": ((-40, 420, 380), 2100, 130, 6, 90),
    "foot": ((130, 440, 160), 2200, 58, 18, 90),
    "foot_front": ((130, 440, 160), 2200, 15, 12, 90),
    "foot_side": ((100, 440, 170), 2200, 95, 5, 90),
    "tail": ((-1700, 0, 1400), 7000, 95, 6, 90),
    "tail34": ((-1100, 0, 1500), 6500, 145, 14, 90),
    "vent": ((-700, 0, 1300), 4600, 140, -18, 90),
}
COLORS = {
    "hide": (0.33, 0.30, 0.265),
    "mouth": (0.33, 0.17, 0.15),
    "horn": (0.27, 0.215, 0.155),
    "claws": (0.25, 0.20, 0.15),
    "eyes": (0.04, 0.032, 0.025),
}


def load(path):
    data = np.load(path)
    return {name: (data[f"{name}_v"], data[f"{name}_f"]) for name in COLORS if f"{name}_v" in data}


#: The skeleton, and the body when it stands round the skeleton.
BONE, FLESH = (0.80, 0.75, 0.62), (0.36, 0.17, 0.12)
#: The rows of the contact sheets: the size of a cell and its views.
SHEETS = {
    "sheet": [
        ((1200, 640), ("side", "hero")),
        ((600, 560), ("front", "back", "top_long", "below_long")),
        ((1200, 860), ("head_side", "head_34")),
        ((800, 600), ("hand", "foot", "tail")),
    ],
    "details": [
        ((800, 720), ("head_front", "head_low", "nape")),
        ((800, 600), ("eye", "snout", "ear")),
        ((800, 600), ("arm_front", "arm_front_right", "leg_back")),
        ((800, 600), ("throat", "belly", "vent")),
    ],
}


def _shot(path, colored, view, size, samples):
    """One picture. The light falls over the left shoulder of the camera, low or from below when the camera looks up."""
    height = max(46 + 2 * min(view[3], 0), -50)
    light = (np.deg2rad((90 - height, 0, view[2] - 50 + 90)), 2.5)
    studio.clay(path, colored, [view], size, samples, 1, light)
    return Image.open(path).convert("RGB")


def _see_through(path, made, view, size, samples):
    """The skeleton inside the body."""
    body = {name: (*mesh, FLESH if name == "hide" else COLORS[name]) for name, mesh in made.items()}
    inside = {name: (*mesh, BONE) for name, mesh in skeleton.standing().items()}
    flesh, bone = (np.asarray(_shot(path, meshes, view, size, samples), float) for meshes in (body, inside))
    return studio.see_through(flesh, bone, view, 1000)


def shoot(path, made, rows, samples=16, bones=False):
    """Pictures on one page, of the animal or of the skeleton inside it. rows holds the size of the pictures in each row
    and their views."""
    colored, single = {name: (*mesh, COLORS[name]) for name, mesh in made.items()}, f"{path}.one.png"
    page = []
    for size, views in rows:
        views = [VIEWS[view] if isinstance(view, str) else view for view in views]
        draw, meshes = (_see_through, made) if bones else (_shot, colored)
        page.append([draw(single, meshes, view, size, samples) for view in views])
    os.remove(single)
    studio.page(page).save(path)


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
    made = animal.meshes(args.mesh, args.voxel)[0] if args.mesh in animal.REGIONS else load(args.mesh)
    size = tuple(int(n) for n in args.size.split("x"))
    rows = [(size, args.views[i : i + args.columns]) for i in range(0, len(args.views), args.columns)]
    shoot(args.out, made, SHEETS.get(args.views[0]) or rows, args.samples, args.bones)
