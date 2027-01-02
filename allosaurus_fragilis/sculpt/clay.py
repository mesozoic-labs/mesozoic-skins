"""Clay pictures of the sculpt.

python clay.py MESH.npz OUT.png sheet                    a contact sheet of the whole animal
python clay.py MESH.npz OUT.png side hero face ...       views of a finished or a preview mesh, also with --gape 30
python clay.py head OUT.png face face_34 --voxel 3       sculpt one region of animal.REGIONS quickly and look at it
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import animal
from adult import head_frame
from sculptkit import jaws, studio

#: Target in mm, distance in mm, azimuth (0 = from the front, 90 = from the animal's left), elevation, lens.
VIEWS = {
    "side": ((-1030, 0, 1190), 15500, 90, 2, 68),
    "side_right": ((-1030, 0, 1190), 15500, 270, 2, 68),
    "hero": ((500, 0, 1230), 11500, 42, 4, 74),
    "hero_right": ((500, 0, 1230), 11500, -42, 4, 74),
    "hero_low": ((700, 0, 1200), 9000, 52, -4, 66),
    "front": ((900, 0, 1150), 14500, 0, 2, 205),
    "front_20": ((900, 0, 1200), 14500, 18, 3, 150),
    "back": ((-800, 0, 1130), 14500, 180, 5, 205),
    "rear34": ((-500, 0, 1230), 13000, 140, 9, 74),
    "top": ((-1080, 0, 1240), 16800, 90, 89, 68),
    "below": ((-1030, 0, 1240), 15500, 90, -89, 68),
    "face": ((2480, 0, 2050), 2500, 90, 2, 92),
    "face_right": ((2480, 0, 2050), 2500, 270, 2, 92),
    "face_34": ((2500, 0, 2050), 2500, 40, 5, 92),
    "face_34_right": ((2500, 0, 2050), 2500, -40, 5, 92),
    "face_front": ((2480, 0, 2050), 2500, 4, 2, 92),
    "face_top": ((2480, 0, 2050), 2500, 90, 84, 92),
    "face_low": ((2480, 0, 2030), 2500, 50, -26, 92),
    "face_back": ((2400, 0, 2080), 2500, 132, 18, 92),
    "bite": ((2480, 0, 1950), 3000, 90, 1, 92),
    "bite_34": ((2500, 0, 1950), 3000, 40, 4, 92),
    "bite_front": ((2480, 0, 1950), 3000, 6, 2, 92),
    "into_mouth": ((2560, 0, 1900), 2200, 14, 8, 92),
    "corner_open": ((2430, 60, 1900), 1300, 72, 4, 92),
    "snout": ((2760, 0, 2030), 1150, 32, 6, 92),
    "eye": ((2380, 90, 2165), 640, 72, 4, 92),
    "eye_34": ((2380, 90, 2165), 720, 40, 8, 92),
    "eye_top": ((2380, 90, 2175), 640, 78, 38, 92),
    "crests": ((2420, 0, 2220), 1250, 62, 42, 92),
    "corner": ((2430, 100, 1970), 900, 82, 2, 92),
    "neck": ((1880, 0, 1920), 3800, 90, 2, 92),
    "neck_34": ((1880, 0, 1920), 3800, 45, 6, 92),
    "nape": ((1900, 0, 2000), 3800, 128, 30, 92),
    "throat": ((1900, 0, 1820), 3800, 50, -22, 92),
    "chest": ((1350, 0, 1450), 3600, 8, -4, 92),
    "shoulder": ((1250, 150, 1500), 3700, 90, 2, 92),
    "shoulder_34": ((1250, 100, 1500), 3700, 42, 4, 92),
    "shoulder_back": ((1200, 100, 1550), 3700, 140, 22, 92),
    "arm": ((1190, 200, 1120), 2100, 90, 2, 92),
    "arm_front": ((1190, 200, 1120), 2100, 25, 4, 92),
    "arm_back": ((1190, 200, 1120), 2100, 150, 8, 92),
    "hand": ((1240, 170, 920), 1150, 82, 4, 92),
    "hand_front": ((1240, 170, 920), 1150, 20, 8, 92),
    "hand_back": ((1240, 170, 920), 1150, 150, 10, 92),
    "hand_inner": ((1240, 170, 920), 1150, -78, 6, 92),
    "hip": ((30, 150, 1520), 4700, 90, 3, 92),
    "hip_34": ((30, 150, 1520), 4700, 138, 10, 92),
    "hip_front": ((100, 150, 1450), 4700, 38, 4, 92),
    "hip_top": ((0, 0, 1850), 5200, 90, 62, 92),
    "belly": ((500, 0, 1150), 5200, 60, -24, 92),
    "leg": ((130, 190, 720), 4600, 90, 2, 92),
    "leg_front": ((130, 190, 720), 4600, 12, 4, 92),
    "leg_34": ((130, 190, 720), 4600, 45, 4, 92),
    "leg_back": ((130, 190, 720), 4600, 158, 6, 92),
    "leg_inner": ((130, 190, 720), 4600, -80, 4, 92),
    "knee": ((250, 190, 1060), 1900, 80, 4, 92),
    "knee_front": ((250, 190, 1060), 1900, 22, 4, 92),
    "ankle": ((-10, 190, 400), 1500, 85, 4, 92),
    "ankle_back": ((-10, 190, 400), 1500, 155, 8, 92),
    "foot": ((150, 200, 130), 1600, 52, 18, 92),
    "foot_side": ((150, 200, 150), 1600, 92, 4, 92),
    "foot_front": ((150, 200, 150), 1600, 6, 9, 92),
    "foot_inner": ((150, 200, 150), 1600, -62, 12, 92),
    "foot_back": ((80, 200, 170), 1600, 160, 10, 92),
    "foot_top": ((160, 200, 100), 1600, 90, 76, 92),
    "sole": ((170, 200, 0), 1600, 90, -84, 92),
    "tail": ((-1700, 0, 1680), 7600, 95, 4, 84),
    "tail_34": ((-1100, 0, 1700), 6400, 148, 12, 84),
    "tail_end": ((-3900, 0, 1650), 4200, 110, 6, 84),
    "trunk": ((420, 0, 1530), 6000, 90, 3, 84),
    "trunk_34": ((420, 0, 1530), 6000, 50, 8, 84),
    "flank": ((520, 200, 1400), 2700, 72, 3, 92),
    "back_top": ((300, 0, 1900), 6000, 90, 64, 84),
}
#: Where the light stands for a view: height above the horizon and direction in degrees, 90 = from the animal's left.
#: Otherwise it comes over the left shoulder of the camera, for pictures from below from below as well. From there the
#: thigh would throw a hard shadow on the tail that looks like an edge of its muscle, so the sides are lit from behind.
LIGHTS = {
    "side": (40, 118),
    "side_right": (40, 242),
    "tail": (40, 125),
    "hip": (38, 125),
    "trunk": (38, 125),
    "front": (44, 32),
    "back": (44, 150),
    "top": (50, 90),
    "below": (-46, 60),
}
#: The contact sheet: rows of pictures. For each its name, view, width, height and by how many degrees the mouth is open.
SHEET = (
    (("from the left, mouth shut", "side", 2400, 800, 0),),
    (
        ("from the front left, mouth open by 28 degrees", "hero", 1360, 840, 28),
        ("from the front", "front", 520, 840, 0),
        ("from behind", "back", 520, 840, 0),
    ),
    (("from above", "top", 1200, 400, 0), ("from below", "below", 1200, 400, 0)),
    (("head, mouth shut", "face", 1200, 780, 0), ("head, mouth open by 28 degrees", "face_34", 1200, 780, 28)),
    (
        ("left hand", "hand", 800, 640, 0),
        ("left foot", "foot", 800, 640, 0),
        ("crests and eyes", "crests", 800, 640, 0),
    ),
)
COLORS = {
    "hide": (0.33, 0.30, 0.265),
    "mouth": (0.34, 0.17, 0.15),
    "teeth": (0.46, 0.42, 0.33),
    "claws": (0.21, 0.165, 0.12),
    "crests": (0.30, 0.26, 0.21),
    "eyes": (0.04, 0.032, 0.025),
}


def load(path, gape=0.0):
    """The meshes of a file, with the mouth open by so many degrees."""
    skull, made = head_frame(), {}
    with np.load(path) as data:
        for name in COLORS:
            if f"{name}_v" in data:
                v = data[f"{name}_v"]
                if gape and f"{name}_jaw" in data:
                    share = data[f"{name}_jaw"][:, None]
                    v = v + share * (skull(jaws.turned(skull.back(v), np.zeros(3), gape)) - v)
                made[name] = v, data[f"{name}_f"]
    return made


def shot(path, made, view, size, samples):
    """One picture. path is only used on the way."""
    _, _, azimuth, elevation, _ = VIEWS[view]
    height, way = LIGHTS.get(view, (max(46 + 2 * min(elevation, 0), -50), azimuth - 50))
    light = (0, np.deg2rad(90 - height), np.deg2rad(way)), 2.7
    studio.clay(
        path, {name: (*mesh, COLORS[name]) for name, mesh in made.items()}, [VIEWS[view]], size, samples, 1, light
    )
    return Image.open(path).convert("RGB")


def shoot(path, made, rows, size, samples):
    """Pictures of the same size on one page. rows holds the views of each row."""
    studio.page([[shot(path, made, view, size, samples) for view in row] for row in rows]).save(path)


def sheet(path, mesh, samples):
    """The pictures of SHEET with their names."""
    made = {gape: load(mesh, gape) for gape in {one[-1] for row in SHEET for one in row}}
    page = []
    for row in SHEET:
        page.append([shot(path, made[gape], view, (wide, high), samples) for _, view, wide, high, gape in row])
        for picture, (name, *_) in zip(page[-1], row, strict=True):
            ImageDraw.Draw(picture).text((14, 10), name, fill=(30, 34, 40), font_size=24)
    studio.page(page).save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh", help="a mesh file or the name of a region")
    parser.add_argument("out")
    parser.add_argument("views", nargs="+", choices=("sheet", *VIEWS), metavar="view")
    parser.add_argument("--voxel", type=float)
    parser.add_argument("--gape", type=float, default=0, help="degrees by which the mouth of a finished mesh is open")
    parser.add_argument("--size", default="700x440")
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--columns", type=int, default=2)
    args = parser.parse_args()
    regions = ("all", *animal.REGIONS)
    if args.voxel and args.mesh not in regions:
        parser.error("--voxel is for a region, not for a finished mesh")
    if "sheet" in args.views:
        if len(args.views) > 1 or args.mesh in regions:
            parser.error("the sheet stands alone and needs a finished mesh")
        sheet(args.out, args.mesh, args.samples)
    else:
        made = animal.preview(args.mesh, args.voxel) if args.mesh in regions else load(args.mesh, args.gape)
        rows = [args.views[i : i + args.columns] for i in range(0, len(args.views), args.columns)]
        shoot(args.out, made, rows, tuple(int(n) for n in args.size.split("x")), args.samples)
