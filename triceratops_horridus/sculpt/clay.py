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
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion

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


def _figure(picture):
    """Where a picture shows something, and not only the even sky behind it."""
    return binary_erosion(binary_dilation(np.abs(picture - picture[2, 2]).max(-1) > 5))


def _see_through(path, made, view, size, samples):
    """The skeleton inside the body, both with an outline, and a bar of one meter."""
    body = {name: (*mesh, FLESH if name == "hide" else COLORS[name]) for name, mesh in made.items()}
    inside = {name: (*mesh, BONE) for name, mesh in skeleton.standing().items()}
    flesh, bone = (np.asarray(_shot(path, meshes, view, size, samples), float) for meshes in (body, inside))
    whole, solid = _figure(flesh), _figure(bone)
    picture = np.full(flesh.shape, 228.0)
    picture[whole] = 0.6 * flesh[whole] + 0.4 * np.array([222, 176, 156])
    picture[solid] = bone[solid] * (1.13, 1.08, 0.95)
    for shape, color in ((whole, (84, 74, 62)), (solid, (92, 62, 48))):
        picture[binary_dilation(shape) & ~binary_erosion(shape)] = color
    page = Image.fromarray(np.clip(picture, 0, 255).astype(np.uint8))
    pen, (_, distance, _, _, lens), left, low = ImageDraw.Draw(page), view, size[0] // 60, size[1] - size[0] // 60
    pen.line([(left, low), (left + 1000 * max(size) * lens / 36 / distance, low)], fill=(60, 52, 44), width=4)
    pen.text((left, low - 30), "1 m", fill=(60, 52, 44), font_size=20)
    return page


def shoot(path, made, views, size=(900, 560), samples=16, columns=2, bones=False):
    """One picture with a view in each of its cells, of the animal or of the skeleton inside it."""
    colored = {name: (*mesh, COLORS[name]) for name, mesh in made.items()}
    shots, single = [], f"{path}.one.png"
    for view in views:
        view = VIEWS[view] if isinstance(view, str) else view
        shots.append((_see_through if bones else _shot)(single, made if bones else colored, view, size, samples))
    os.remove(single)
    columns = min(columns, len(shots))
    sheet = Image.new("RGB", (size[0] * columns, size[1] * -(-len(shots) // columns)))
    for i, shot in enumerate(shots):
        sheet.paste(shot, (size[0] * (i % columns), size[1] * (i // columns)))
    sheet.save(path)


def sheet(path, made, rows, samples=32):
    """Views of the whole animal in one picture."""
    strips, single = [], f"{path}.row.png"
    for size, views in rows:
        shoot(single, made, views, size, samples, columns=len(views))
        strips.append(Image.open(single).convert("RGB"))
    os.remove(single)
    whole = Image.new("RGB", (strips[0].width, sum(strip.height for strip in strips)))
    for i, strip in enumerate(strips):
        whole.paste(strip, (0, sum(s.height for s in strips[:i])))
    whole.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh", help="a mesh file or the name of a region")
    parser.add_argument("out", type=os.path.abspath)  # Blender does not save to a bare file name.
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
    if args.views[0] in SHEETS:
        sheet(args.out, made, SHEETS[args.views[0]], args.samples)
    else:
        shoot(args.out, made, args.views, size, args.samples, args.columns, args.bones)
