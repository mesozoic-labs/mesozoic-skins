"""Quick gray pictures of the sculpt.

python clay.py OUT/form.npz picture.png view [view ...] [--size WxH] [--samples N] [--columns N]

VIEWS has the names of the views. In place of one there may be a whole sheet: "whole" shows the animal from all sides and the web
between its arms, "details" everything close.
"""

import argparse
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import skeleton  # noqa: E402
from sculptkit import studio, surface  # noqa: E402

#: Lamps as turned in Blender, and their power: from above on its right, on its left and behind it on its left, from below, and
#: two that shine from behind into the web.
DAY, LEFT, REAR = ((0.75, 0.25, 0.5), 3.2), ((0.75, 0, 2.5), 2.7), ((0.75, 0, 3.93), 3.2)
BELOW, INTO, STRAIGHT = ((2.5, 0.35, 0.3), 3.4), ((0.15, -1.35, 0.2), 4.2), ((0.0, -1.42, 0.16), 3.6)


def _inside(name, distance_out, distance, lens, turn=(0, 0), lamp=(0.5, 0.35), alone=True):
    """A look at the side of an arm that carries the suckers, usually with all other arms taken away.

    turn moves the camera along the arm and to the side of it, lamp moves the light, both as shares of the distance.
    """
    arm = skeleton.arms()[name]
    out, side = arm.at(distance_out, "out"), arm.at(distance_out, "side")
    along = np.cross(side, out)
    target = arm.at(distance_out) - 0.45 * arm.at(distance_out, "tall") * out
    look, shine = (-out + a * along + b * side for a, b in (turn, lamp))
    look, shine = look / np.linalg.norm(look), shine / np.linalg.norm(shine)
    azimuth, elevation = np.rad2deg(np.arctan2(look[1], look[0])), np.rad2deg(np.arcsin(look[2]))
    # A lamp shines along its own -z: first tip it over y, then turn it round z.
    angle = (0.0, np.arccos(shine[2]), np.arctan2(shine[1], shine[0]))
    return target, distance, azimuth, elevation, lens, (angle, 3.4), {"arm": skeleton.ARMS.index(name)} if alone else {}


#: Target in mm, distance in mm, azimuth (0 = from the front, 90 = from its left, 180 = into the arms), elevation, lens, lamp
#: and what to leave away: everything behind some x, so that light falls into the mouth, or all arms but one.
VIEWS = {
    "side": ((-2050, 0, -260), 14500, 90, 3, 60, LEFT),
    "right34": ((-1600, -110, 330), 11500, -42, 16, 60, DAY),
    "left34": ((-1740, 270, 330), 12500, 42, 20, 60, LEFT),
    "front": ((0, 0, 120), 10900, 0, 4, 85, DAY),
    "back": ((-4000, 200, -150), 13500, 180, 6, 80, INTO),
    "back34": ((-2300, 0, -100), 15500, 140, 14, 60, REAR),
    "top": ((-2050, 180, 0), 14800, 90, 88, 60, DAY),
    "below": ((-2050, 180, -60), 14900, 90, -70, 60, BELOW),
    "head_side": ((560, 0, -40), 5600, 90, 2, 70, LEFT),
    "head_34": ((520, 60, -20), 5600, 40, 27, 70, LEFT),
    "head_right": ((560, 0, -40), 5600, -80, 8, 70, DAY),
    "head_top": ((560, 0, 0), 6000, 90, 80, 70, DAY),
    "mantle": ((1150, 0, -20), 4200, 28, 14, 70, DAY),
    "mantle_back": ((800, 0, 60), 5200, 128, 30, 70, DAY),
    "fin": ((720, 900, 150), 3200, 62, 52, 60, DAY),
    "fin_edge": ((620, 1150, 200), 2600, 150, 14, 60, DAY),
    "fin_root": ((720, 640, 130), 2500, 95, 74, 60, DAY),
    "fin_root_front": ((760, 600, 90), 2400, 24, 10, 60, DAY),
    "fin_root_rear": ((680, 600, 90), 2400, 150, 12, 60, DAY),
    "eye": ((45, 520, 35), 1250, 84, 5, 75, DAY),
    "pleats": ((-1500, 480, 0), 4300, 74, 12, 60, LEFT),
    "pleats_right": ((-2300, -480, -100), 4300, -78, 16, 60, DAY),
    "pleats_begin": ((-420, 460, 20), 2500, 72, 12, 60, LEFT),
    "eye_34": ((45, 520, 35), 1250, 50, 22, 75, DAY),
    "slit": ((215, 0, -420), 1150, 100, -40, 60, BELOW),
    "slit_end": ((225, -140, -400), 620, -128, -48, 60, BELOW),
    "funnel": ((80, 0, -470), 1500, 128, -38, 70, BELOW),
    "funnel_side": ((60, 0, -470), 1700, 78, -14, 70, BELOW),
    "crown": ((-4350, 150, -150), 7600, 172, 4, 50, INTO),
    "crown_below": ((-3850, 0, 150), 8800, 150, -30, 50, INTO),
    "web_edge": ((-4080, 250, -360), 11400, 101, 6, 60, REAR),
    "web_sector": ((-4150, 1250, 470), 5500, 116, 30, 55, REAR),
    "mouth": ((-400, 0, 0), 1200, 178, 3, 52, STRAIGHT, {"behind": -1300}),
    "mouth_near": ((-262, 0, 0), 620, 176, 6, 60, STRAIGHT, {"behind": -760}),
    "suckers": _inside("left_3", 2900, 2300, 50, turn=(0.35, 0.45)),
    "suckers_first": _inside("left_3", 520, 560, 60, turn=(-1.1, 0.2), lamp=(-0.4, 1.0)),
    "suckers_near": _inside("left_3", 3100, 1100, 60, turn=(0.5, -0.8), lamp=(-0.3, -0.7)),
    "feet": _inside("left_3", 2750, 700, 60, turn=(-1.2, 0.2), lamp=(-0.6, 0.8)),
    "suckers_outer": _inside("left_3", 4100, 700, 60, turn=(-1.1, 0.3), lamp=(-0.6, 0.8)),
    "arm_tip": _inside("right_2", 5100, 2100, 50, turn=(0.5, 0.5), alone=False),
}
#: What stands in the corner of a picture where the name of the view would not say it plainly.
LABELS = {
    "side": "left side", "right34": "right front", "left34": "left front", "back34": "left rear", "top": "from above",
    "below": "from below", "crown": "web between the arms: into the open crown from behind",
    "crown_below": "web between the arms: into the open crown from below",
    "web_edge": "web between the arms: scalloped edge at the arm tips", "web_sector": "web between the arms: one sector, close",
    "head_side": "head and mantle", "head_34": "head and fins", "mantle": "mantle", "eye": "left eye", "fin": "left fin",
    "fin_root": "root of the fin, from above", "fin_root_front": "root of the fin, from the front",
    "fin_root_rear": "root of the fin, from behind", "pleats_begin": "pleats of the web begin behind the eye",
    "pleats": "pleats of the web, left", "pleats_right": "pleats of the web, right", "slit": "slit of the mantle, over the funnel",
    "funnel": "funnel, from below", "mouth": "mouth between the arm bases", "mouth_near": "lips and beak",
    "suckers_first": "first suckers and cirri", "feet": "feet of the cirri, stalked suckers",
    "suckers_outer": "barrel-shaped suckers farther out", "suckers": "suckers and cirri of one arm",
    "arm_tip": "arm tip beyond the web",
}  # fmt: skip
#: Whole sheets: the height of each row and the views in it, which share the width evenly.
SHEETS = {
    "whole": (
        (640, "side", "right34"),
        (820, "crown", "crown_below"),
        (680, "web_edge", "web_sector"),
        (580, "top", "below"),
        (480, "front", "back", "left34"),
    ),
    "details": (
        (480, "head_side", "head_34", "mantle"),
        (480, "eye", "fin", "fin_root"),
        (480, "fin_root_front", "fin_root_rear", "slit"),
        (480, "pleats_begin", "pleats", "pleats_right"),
        (480, "funnel", "mouth", "mouth_near"),
        (480, "suckers_first", "feet", "suckers_outer"),
        (600, "suckers", "arm_tip"),
    ),
}
WIDE = 2400
COLORS = {
    "hide": (0.42, 0.38, 0.34), "suckers": (0.52, 0.45, 0.39), "cirri": (0.34, 0.2, 0.17), "eyes": (0.013, 0.015, 0.022),
    "beak": (0.05, 0.035, 0.03),
}  # fmt: skip


def _round_shadows(shoot):
    """Without this the edge of a shadow on a small round thing follows its flat triangles and looks torn."""

    def shot(*how, **more):
        for thing in bpy.context.scene.objects:
            if thing.type == "MESH":
                thing.cycles.shadow_terminator_geometry_offset, thing.cycles.shadow_terminator_offset = 0.6, 0.05
        shoot(*how, **more)

    return shot


studio.shoot = _round_shadows(studio.shoot)


def _nearest(v):
    """The arm that each point is nearest to."""
    lines = [arm.point[arm.along < 1200] for arm in skeleton.arms().values()]
    return np.argmin([cKDTree(line).query(v)[0] for line in lines], axis=0)


def meshes(path, arm=None, behind=None):
    """The parts in a form file, or only what belongs to one arm, or lies before some x in mm."""
    form, parts = np.load(path), {}
    for name, color in COLORS.items():
        if f"{name}_v" not in form:
            continue
        v, f = form[f"{name}_v"], form[f"{name}_f"]
        if arm is not None:
            if f"{name}_part" not in form:
                continue
            mine = form[f"{name}_part"] == arm
            if name == "hide":
                # The skin is numbered by the webs, each from the middle of one arm to the middle of the next.
                mine |= form["hide_part"] == (arm - 1) % 8
                mine |= form["hide_inside"] & (form["hide_part"] < 0) & (_nearest(v) == arm)
            f = f[mine[f].any(1)]
        if behind is not None:
            # The skin is cut there, but suckers and cirri stay or go whole.
            _, piece = surface.pieces(f, len(v)) if name in ("suckers", "cirri") else (0, np.arange(len(v)))
            last = np.full(piece.max() + 1, np.inf)
            np.minimum.at(last, piece, v[:, 0])
            f = f[last[piece][f].min(1) > behind]
        if len(f):
            used, f = np.unique(f, return_inverse=True)
            parts[name] = v[used], f.reshape(-1, 3), color
    return parts


def picture(path, form, view, size, samples):
    """One view with its own lamp and its name in the corner. view is a name or a tuple as in VIEWS."""
    named = isinstance(view, str)
    *place, lamp, less = (*(VIEWS[view] if named else view), {})[:7]
    studio.clay(path, meshes(form, **less), [place], size=size, samples=samples, light=lamp)
    with Image.open(path) as shot:
        shot = shot.convert("RGB")
    if named:
        ImageDraw.Draw(shot).text(
            (14, 8),
            LABELS.get(view, view.replace("_", " ")),
            (24, 26, 30),
            ImageFont.load_default(26),
            stroke_width=2,
            stroke_fill=(172, 178, 184),
        )
    return shot


def sheet(path, form, rows, wide=WIDE, samples=24):
    """Several views in one picture. rows holds the height of each row and its views, which share the width evenly."""
    out = Image.new("RGB", (wide, sum(high for high, *_ in rows)))
    # Blender would look for a short path beside its own file.
    single, top = os.path.abspath(f"{path}.one.png"), 0
    for high, *views in rows:
        for i, view in enumerate(views):
            size = (wide // len(views), high)
            out.paste(picture(single, form, view, size, samples), (i * size[0], top))
        top += high
    os.remove(single)
    out.save(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("form"), p.add_argument("picture"), p.add_argument("views", nargs="+")
    p.add_argument("--size", default="800x520"), p.add_argument("--samples", type=int, default=24)
    p.add_argument("--columns", type=int, default=3)
    a = p.parse_args()
    if a.views[0] in SHEETS:
        sheet(a.picture, a.form, SHEETS[a.views[0]], samples=a.samples)
    else:
        (w, h), n = map(int, a.size.split("x")), min(a.columns, len(a.views))
        rows = [(h, *a.views[i : i + n]) for i in range(0, len(a.views), n)]
        sheet(a.picture, a.form, rows, w * n, a.samples)
