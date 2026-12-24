"""Quick clay pictures of the sculpt.

python clay.py OUT/form.npz picture.png view ... [--size WxH] [--samples N] [--columns N]
python clay.py OUT/form.npz picture.png sheet          the contact sheet: the whole animal, its head, a wing and a foot
python clay.py OUT/form.npz picture.png details        a second sheet with more close views
python clay.py OUT/form.npz picture.png side --bones   the skeleton in the bare body and the coat's outline, one view
python clay.py OUT/form.npz picture.png outline        coat and skin from the side and above, with the evidence's
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal  # noqa: E402
import bones  # noqa: E402
import plumage  # noqa: E402
from adult import HEAD, number  # noqa: E402
from sculptkit import studio, surface  # noqa: E402
from sculptkit.field import Field  # noqa: E402

#: Target in mm, distance in mm, azimuth (0 = from the front, 90 = from the animal's left), elevation, lens.
VIEWS = {
    "side": ((-165, 0, 365), 4350, 90, 2, 85),
    "right": ((-165, 0, 365), 4350, -90, 2, 85),
    "hero": ((20, 0, 372), 5000, 42, 6, 120),
    "hero_right": ((20, 0, 372), 5000, -42, 6, 120),
    "front": ((150, 0, 366), 5200, 0, 3, 230),
    "back": ((-100, 0, 366), 5200, 180, 5, 230),
    "rear34": ((-75, 0, 388), 5300, 140, 10, 120),
    "top": ((-165, 0, 400), 4350, 90, 89, 85),
    "below": ((-165, 0, 400), 4350, 90, -86, 85),
    "head": ((566, 0, 655), 900, 88, 3, 95),
    "head34": ((580, 0, 650), 900, 38, 6, 95),
    "head_front": ((590, 0, 655), 900, 3, 4, 95),
    "head_top": ((570, 0, 680), 900, 90, 78, 95),
    "eye": ((548, 30, 684), 200, 62, 6, 95),
    "cheek": ((520, 30, 655), 420, 75, 4, 90),
    "snout": ((650, 5, 645), 420, 45, 4, 95),
    "chin": ((590, 0, 625), 520, 50, -30, 90),
    "throat": ((470, 0, 600), 900, 60, -12, 90),
    "neck": ((430, 30, 560), 900, 80, 4, 85),
    "breast": ((330, 0, 420), 1000, 15, 0, 85),
    "back34": ((60, 0, 510), 1500, 110, 45, 85),
    "wing": ((106, 60, 292), 1050, 80, 3, 85),
    "wing_front": ((180, 60, 300), 1050, 25, 0, 85),
    "wing_low": ((130, 60, 290), 1050, 60, -35, 85),
    "wrist": ((225, 95, 320), 420, 62, 2, 85),
    "hand": ((186, 92, 256), 520, 38, -8, 85),
    "hand_in": ((178, 92, 252), 520, -24, -6, 85),
    "leg": ((20, 50, 130), 900, 75, 3, 85),
    "leg_back": ((20, 50, 130), 900, 160, 6, 85),
    "foot": ((75, 45, 48), 600, 58, 20, 85),
    "foot_in": ((78, 45, 45), 560, -70, 10, 85),
    "foot_top": ((92, 45, 22), 330, 14, 42, 46),
    "sole": ((80, 45, 5), 600, 90, -80, 85),
    "tail": ((-430, 0, 445), 2000, 110, 32, 85),
    "tail_root": ((-190, 0, 440), 1100, 100, 14, 85),
    "tail_tip": ((-880, 0, 440), 900, 110, 50, 85),
    "vent": ((-140, 0, 380), 1100, 150, -20, 85),
    "vent_side": ((-150, 0, 395), 900, 105, -8, 85),
    "rear_low": ((-90, 0, 352), 2900, 146, -16, 120),
    "nape": ((420, 0, 610), 760, 142, 38, 85),
    "ankle": ((30, 45, 120), 420, 105, 4, 85),
    "thigh_rear": ((-30, 50, 370), 1100, 138, 6, 85),
}
#: Rows of the two sheets: height in pixels, then the label, view and width of every picture.
SHEETS = {
    "sheet": (
        (620, ("from the left", "side", 1400), ("right front", "hero_right", 1000)),
        (620, ("from the front", "front", 600), ("from behind", "back", 600), ("left rear", "rear34", 1200)),
        (330, ("from above", "top", 1200), ("from below", "below", 1200)),
        (560, ("head", "head", 800), ("head, front three-quarter", "head34", 800),
               ("root of the tail", "tail_root", 800)),
        (560, ("folded wing", "wing", 800), ("hand", "hand", 800), ("hind foot", "foot", 800)),
    ),
    "details": (
        (560, ("head from the front", "head_front", 800), ("eye and cheek", "cheek", 800),
               ("chin and throat", "chin", 800)),
        (560, ("eye", "eye", 800), ("throat", "throat", 800), ("nape", "nape", 800)),
        (560, ("breast", "breast", 800), ("back", "back34", 800), ("rear quarter from below", "rear_low", 800)),
        (560, ("vent and root of the tail", "vent_side", 800), ("the same from below", "vent", 800),
               ("thigh and hips from behind", "thigh_rear", 800)),
        (560, ("tail", "tail", 800), ("end of the tail", "tail_tip", 800), ("wing from below", "wing_low", 800)),
        (560, ("hand, inner side", "hand_in", 800), ("ankle", "ankle", 800), ("foot, inner side", "foot_in", 800)),
        (560, ("foot from above", "foot_top", 800), ("sole", "sole", 800), ("wing from in front", "wing_front", 800)),
    ),
}  # fmt: skip
#: Where the light stands for views that would otherwise lie in the animal's own shadow: azimuth and height in degrees.
#: Seen from the side the body is lit from behind, which shows every raised feather, but the face from in front.
LIGHTS = {
    "side": (36, 38), "right": (-36, 38), "head": (36, 34), "cheek": (28, 32), "eye": (22, 30), "throat": (40, 12),
    "chin": (28, 8), "hand_in": (4, 6), "foot_top": (62, 24),
}  # fmt: skip
COLORS = {
    "hide": (0.17, 0.145, 0.12),
    "plumage": (0.155, 0.125, 0.092),
    "quills": (0.115, 0.092, 0.068),
    "claws": (0.028, 0.023, 0.019),
    "eyes": (0.012, 0.008, 0.005),
}


def sun(view, above=36, power=8.5):
    """The key light for a view: on the camera's side, well aside, and above, or below for pictures from there."""
    _, _, azimuth, elevation, _ = view
    height = -above if elevation < -15 else above
    turn = np.copysign(55 if abs(azimuth) < 50 else 68, azimuth)
    azimuth, height = {VIEWS[k]: v for k, v in LIGHTS.items()}.get(view, (azimuth + turn, height))
    return (0, np.deg2rad(90 - height), np.deg2rad(azimuth)), power


def animal_meshes(form):
    return {k: (form[f"{k}_v"], form[f"{k}_f"], color) for k, color in COLORS.items()}


def shot(path, meshes, view, size, samples):
    """One picture as an array. path is only used on the way."""
    studio.clay(path, meshes, [view], size=size, samples=samples, light=sun(view))
    return np.asarray(Image.open(path).convert("RGB")).astype(float)


def _figure(picture):
    """Where a picture shows something, and not only the even sky behind it."""
    return binary_erosion(binary_dilation(np.abs(picture - picture[2, 2]).max(-1) > 5))


def see_through(form, path, view, size, samples):
    """The skeleton inside the bare body. A line shows how far the coat reaches."""
    coated = animal_meshes(form)
    bare = {
        "flesh": (form["flesh_v"], form["flesh_f"], (0.36, 0.17, 0.12)),
        "claws": coated["claws"],
        "eyes": coated["eyes"],
    }
    white = {name: (v, f, (0.80, 0.75, 0.62)) for name, v, f in bones.meshes()}
    flesh, bone = (shot(path, meshes, view, size, samples) for meshes in (bare, white))
    coat = shot(path, coated, view, size, 1)  # Only its outline is used.
    whole, body, inside = _figure(coat), _figure(flesh), _figure(bone)
    picture = np.full(flesh.shape, 228.0)
    picture[whole] = (206, 199, 188)
    picture[body] = 0.6 * flesh[body] + 0.4 * np.array([222, 176, 156])
    picture[inside] = bone[inside] * (1.13, 1.08, 0.95)
    for shape, color in ((whole, (84, 74, 62)), (inside, (92, 62, 48))):
        picture[binary_dilation(shape) & ~binary_erosion(shape)] = color
    page = Image.fromarray(np.clip(picture, 0, 255).astype(np.uint8))
    pen, (_, distance, _, _, lens) = ImageDraw.Draw(page), view
    left, low = 30, size[1] - 30
    pen.line([(left, low), (left + 200 * max(size) * lens / 36 / distance, low)], fill=(60, 52, 44), width=4)
    pen.text((left, low - 28), "200 mm", fill=(60, 52, 44), font_size=20)
    page.save(path)


def outlines(form, path, scale=1.35):
    """The coat and the skin from the side and above. Dots show the evidence's skin, rings the coat over it."""
    left, right = -1020, 715

    def panel(shapes, across, low, high, flip=1):
        page = Image.new("RGB", (int((right - left) * scale), int((high - low) * scale)), (240, 238, 233))
        pen = ImageDraw.Draw(page)

        def put(p):
            return np.column_stack([(p[:, 0] - left) * scale, (high - flip * p[:, across]) * scale])

        for v, f, tone in shapes:
            for triangle in put(v)[f].reshape(-1, 6).tolist():
                pen.polygon(triangle, fill=tone)
        return page, pen, put

    def ring(pen, places, size, **colors):
        for x, y in places:
            pen.ellipse((x - size, y - size, x + size, y + size), **colors)

    skin, coat = [], []
    for way in (1, -1):  # The upper line, then the lower one.
        body = [(q[0], 0, q[1] if way > 0 else q[2]) for q in number("check", "body") if q[0] < 470]
        skull = [(q[0], 0, q[1] if way > 0 else q[2]) for q in number("check", "head") if q[0] > 2]
        line = np.vstack([body, HEAD(np.array(skull))])
        line = line[np.argsort(line[:, 0])]
        along = np.gradient(line, axis=0)
        away = way * np.column_stack([-along[:, 2], along[:, 1], along[:, 0]])
        high = np.array([plumage.SIZES[k][3] for k in plumage.part(line)]) * (plumage.bare(line) < 0.5)
        skin.append(line), coat.append(line + (high / np.linalg.norm(away, axis=1))[:, None] * away)
    skin, coat = np.vstack(skin), np.vstack(coat)
    whole = [(form[f"{k}_v"], form[f"{k}_f"], (201, 190, 172)) for k in ("plumage", "quills")]
    side = [*whole, (form["flesh_v"], form["flesh_f"], (150, 112, 96))]
    page, pen, put = panel(side, 2, -8, 770)
    ring(pen, put(coat), 4, outline=(28, 88, 150), width=2)
    ring(pen, put(skin), 3, fill=(20, 20, 20))
    trunk = Field(grain=1.6)
    trunk.volume(*animal.trunk(), blend=20)
    trunk.volume(*animal.head.solid(), blend=11)
    bare = surface.extract(trunk, animal.LOW, animal.HIGH, 5.0)
    table = number("check", "body")
    wide = np.vstack([np.column_stack([table[:, 0], s * table[:, 3], 0 * table[:, 0]]) for s in (1, -1)])
    above, pen, put = panel([*whole, (*bare, (150, 112, 96))], 1, -170, 170)
    ring(pen, put(wide), 3, fill=(20, 20, 20))
    sheet = Image.new("RGB", (page.width, page.height + above.height + 6), (90, 90, 90))
    sheet.paste(page, (0, 0)), sheet.paste(above, (0, page.height + 6))
    pen = ImageDraw.Draw(sheet)
    for y, text in (
        (10, "coat (light), skin (dark); evidence: skin (dots), coat over it (rings)"),
        (
            page.height + 14,
            "from above, without the arms: half widths of trunk, neck and tail. The thighs stand out beyond them",
        ),
    ):
        pen.text((14, y), text, fill=(30, 30, 30), font_size=22)
    sheet.save(path)


def contact_sheet(form, path, rows, samples):
    """Pictures of several sizes on one page."""
    page = Image.new("RGB", (max(sum(cell[2] for cell in row[1:]) for row in rows), sum(row[0] for row in rows)))
    pen, top = ImageDraw.Draw(page), 0
    for height, *cells in rows:
        left = 0
        for label, view, width in cells:
            picture = shot(path, animal_meshes(form), VIEWS[view], (width, height), samples)
            page.paste(Image.fromarray(picture.astype(np.uint8)), (left, top))
            pen.text((left + 12, top + 8), label, fill=(30, 34, 40), font_size=20)
            left += width
        top += height
    page.save(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("form")
    p.add_argument("picture")
    p.add_argument("views", nargs="+", choices=[*VIEWS, *SHEETS, "outline"], metavar="view")
    p.add_argument("--size", default="800x520")
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--columns", type=int, default=2)
    p.add_argument("--bones", action="store_true")
    a = p.parse_args()
    if (a.bones or {*a.views} & {*SHEETS, "outline"}) and len(a.views) > 1 or a.bones and a.views[0] not in VIEWS:
        p.error("a sheet, the outline and a picture with --bones each stand alone")
    (width, height), form = (int(n) for n in a.size.split("x")), np.load(a.form)
    a.picture = str(Path(a.picture).resolve())  # Blender does not know the folder that this script was started in.
    if a.views[0] == "outline":
        outlines(form, a.picture)
        return
    if a.bones:
        see_through(form, a.picture, VIEWS[a.views[0]], (width, height), a.samples)
        return
    lines = [a.views[i : i + a.columns] for i in range(0, len(a.views), a.columns)]
    rows = SHEETS.get(a.views[0]) or [(height, *((name, name, width) for name in line)) for line in lines]
    contact_sheet(form, a.picture, rows, a.samples)


if __name__ == "__main__":
    main()
