"""Quick gray pictures of the sculpt.

python clay.py OUT/form.npz picture.png view [view ...] [--size WxH] [--samples N] [--columns N]

VIEWS has the names of the views. A sheet stands alone in their place: "clay" shows the animal from all sides and what
one looks at closely, "inside" what lies in the body.
"""

import argparse
import os
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import skeleton
from sculptkit import atlas, studio

#: Between the arms light falls only from where one looks.
INTO = "crown", "mouth", "suckers"


def _lamp(view, power=4.2):
    """The sun of a view: over the shoulder of whoever looks, from the left."""
    azimuth, elevation = VIEWS[view][2:4]
    height, aside = (elevation + 16, 76) if view in INTO else (max(46 + 2 * min(elevation, 0), -50), 40)
    return np.deg2rad((90 - height, 0, azimuth + aside)), power


def _arm(name, s, distance, lens, turn=(0.0, 0.0)):
    """A look at the side of an arm that carries the suckers. turn moves the camera along the arm and beside it, in
    shares of the distance."""
    arm = skeleton.arms()[name]
    out, side = arm.at(s, "out"), arm.at(s, "side")
    look = -out + turn[0] * np.cross(side, out) + turn[1] * side
    look /= np.linalg.norm(look)
    azimuth, elevation = np.rad2deg(np.arctan2(look[1], look[0])), np.rad2deg(np.arcsin(look[2]))
    return arm.at(s) - 0.4 * arm.at(s, "tall") * out, distance, azimuth, elevation, lens


#: Target in mm, distance in mm, azimuth (0 looks into the crown, 90 at its left side, 180 at the mantle tip),
#: elevation, lens.
VIEWS = {
    "left": ((28, 0, 0), 640, 90, 3, 60),
    "right": ((28, 0, 0), 640, -90, 3, 60),
    "front34": ((50, -8, -24), 660, 42, 16, 60),
    "rear34": ((8, 0, 0), 560, 140, 22, 60),
    "front": ((0, 0, 1), 980, 0, 2, 85),
    "back": ((0, 0, 18), 760, 180, 6, 85),
    "top": ((28, 0, 0), 640, 90, 89, 60),
    "below": ((28, 0, 0), 640, 90, -86, 60),
    "head_side": ((-14, 0, -1), 165, 88, 4, 70),
    "head_34": ((-10, 0, 0), 175, 46, 20, 70),
    "head_top": ((-8, 0, 0), 185, 90, 78, 70),
    "head_right": ((-14, 0, -1), 165, -84, 10, 70),
    "mantle": ((-88, 0, 2), 250, 128, 26, 70),
    "fin": ((-112, 25, 8), 85, 112, 48, 70),
    "eye": ((-15.6, 19, 8), 62, 76, 14, 70),
    "funnel": ((-26, 4, -13), 110, 58, -36, 70),
    "opening": ((-32, 14, -8), 80, 78, -12, 70),
    "crown": ((16, 0, 0), 200, 14, -8, 60),
    "mouth": ((4, 0, 0), 88, 4, 3, 70),
    "web": ((22, 14, 12), 95, 60, 40, 60),
    "suckers": _arm("left_2", 62, 120, 60, (0.35, 0.3)),
    "stalks": _arm("left_2", 48, 62, 70, (0.1, -1.6)),
    "tip": ((165, 46, 20), 95, 62, 18, 60),
}  # fmt: skip
LABELS = {
    "left": "left side", "right": "right side", "front34": "front three-quarter", "rear34": "rear three-quarter",
    "front": "front", "back": "back", "top": "from above", "below": "from below", "head_side": "head, left",
    "head_34": "head, front three-quarter", "head_top": "head from above", "mantle": "mantle", "fin": "left fin",
    "eye": "left eye", "funnel": "funnel, from below", "opening": "edge of the mantle", "crown": "crown",
    "mouth": "mouth and first suckers", "web": "web", "suckers": "suckers of one arm",
    "stalks": "suckers from the side", "tip": "arm tips",
}  # fmt: skip
#: Whole sheets: the height of each row and the views in it, which share the width evenly.
SHEETS = {
    "clay": (
        (620, "left", "front34"),
        (560, "front", "back"),
        (560, "top", "below"),
        (560, "head_side", "head_34"),
        (460, "mantle", "fin", "eye"),
        (460, "funnel", "opening", "web"),
        (520, "crown", "mouth"),
        (460, "suckers", "stalks", "tip"),
    ),
}
WIDE = 2400
COLORS = {
    "hide": (0.30, 0.265, 0.235), "suckers": (0.30, 0.265, 0.235), "eyes": (0.013, 0.015, 0.022),
    "fins": (0.30, 0.265, 0.235),
}  # fmt: skip


def meshes(path):
    """The parts in a form file."""
    form = np.load(path)
    return {
        name: (form[f"{name}_v"], form[f"{name}_f"], color) for name, color in COLORS.items() if f"{name}_v" in form
    }


@contextmanager
def light_of(path):
    """In here studio.clay() lights each part the way the form file says, where it does: the feet of the suckers like
    the skin around them."""
    form, plain = np.load(path), atlas.make_mesh
    atlas.make_mesh = lambda name, v, f: plain(name, v, f, normals=form[f"{name}_n"] if f"{name}_n" in form else None)
    try:
        yield
    finally:
        atlas.make_mesh = plain


def labeled(shot, text):
    ImageDraw.Draw(shot).text(
        (14, 8), text, (24, 26, 30), ImageFont.load_default(26), stroke_width=2, stroke_fill=(172, 178, 184)
    )
    return shot


def picture(path, form, view, size, samples):
    """One view with its name in the corner."""
    place = VIEWS[view]
    with light_of(form):
        studio.clay(path, meshes(form), [place], size=size, samples=samples, light=_lamp(view))
    with Image.open(path) as shot:
        return labeled(shot.convert("RGB"), LABELS.get(view, view.replace("_", " ")))


def look_through(path, form, size, samples):
    """The left side with everything from inside.py seen through the skin."""
    import inside

    view, shots = VIEWS["left"], []
    bones = {name: (*getattr(inside, name)(), (0.8, 0.8, 0.8)) for name in ("blades", "organs", "lines", "eyeballs")}
    bones["crusts"] = *inside.crusts(), (0.75, 0.42, 0.20)
    for parts in (meshes(form), bones):
        studio.clay(path, parts, [view], size=size, samples=samples, light=_lamp("left"))
        with Image.open(path) as shot:
            shots.append(np.asarray(shot.convert("RGB"), float))
    return labeled(studio.see_through(*shots, view, 50), "what lies inside, seen from the left; bar 50 mm")


def sheet(path, form, rows, wide=WIDE, samples=24):
    """Several views in one picture. rows holds the height of each row and its views, which share the width evenly."""
    single = f"{path}.one.png"
    page = [[picture(single, form, view, (wide // len(row), high), samples) for view in row] for high, *row in rows]
    os.remove(single)
    studio.page(page).save(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("form"), p.add_argument("picture")
    p.add_argument("views", nargs="+", choices=[*VIEWS, *SHEETS, "inside"], metavar="view")
    p.add_argument("--size", default="800x520"), p.add_argument("--samples", type=int, default=24)
    p.add_argument("--columns", type=int, default=3)
    a = p.parse_args()
    w, h = map(int, a.size.split("x"))
    if {*a.views} & {*SHEETS, "inside"} and len(a.views) > 1:
        p.error("a sheet stands alone")
    if a.views[0] == "inside":
        look_through(a.picture, a.form, (w, h), a.samples).save(a.picture)
    elif a.views[0] in SHEETS:
        sheet(a.picture, a.form, SHEETS[a.views[0]], samples=a.samples)
    else:
        n = min(a.columns, len(a.views))
        rows = [(h, *a.views[i : i + n]) for i in range(0, len(a.views), n)]
        sheet(a.picture, a.form, rows, w * n, a.samples)
