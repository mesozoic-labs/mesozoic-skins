"""Measure the painted skin and print it beside what is wanted: python painted.py OUT"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import adult
import charts
import check
from sculptkit import atlas, steps, surface
from sculptkit.measure import Paint, stays_below


def load(out):
    """The sculpture, and its three large images."""
    form, skin, images = steps.load(out / "form.npz"), steps.load(out / "skin.npz"), {}
    for name in ("body", "outside", "inside"):
        pixels = np.asarray(Image.open(out / f"textures/{name}_color.png").convert("RGB"))
        images[name] = skin[f"{name}_f"], skin[f"{name}_uv"], pixels
    return form, Paint(form["hide_v"], images)


def fineness(form, paint):
    hide = {name: form[f"hide_{name}"] for name in ("v", "f", "part", "far", "inside", "across")}
    parts, count = charts.cut(hide), 0
    for (name, (f, uv, pixels)), low in zip(paint.images.items(), (1.0, 2.0, 3.4)):
        size, dense, count = len(pixels), parts[name][2], count + len(f)
        fine, area = atlas.pixels(paint.v, f, uv, size), paint.area(f)
        for part, own, high in (
            ("", dense == 1, low),
            (" in the tube round the mouth", dense < 1, low / charts.COARSE),
        ):
            if own.any():
                got = [stays_below(fine[own], area[own], share) for share in (0.5, 0.95)]
                check.row(f"{name}{part}: skin to a pixel of {size}, middle value", got[0], high, "mm.", 0, high)
                check.row(f"{name}{part}: 95 % of the skin has less than", got[1], 1.3 * high, "mm.", 0, 1.3 * high)
        check.row(f"{name}: share of the image that is used", 100 * atlas.covered(uv), 50, "%", 50, 100)
    check.row("triangles that lie in one of the images", count, len(hide["f"]), "", len(hide["f"]), len(hide["f"]))


def seams(paint):
    """The color on both sides of every cut. Where the largest steps lie, on the free tips of the arms, the outside
    turns into the inside within a few millimeters. Steps in height do not matter, because the light only follows how
    steep the relief is within each image."""
    edge, sides, off = paint.seams()
    ends = paint.v[edge]
    long = np.linalg.norm(ends[:, 0] - ends[:, 1], axis=1)
    far = np.linalg.norm(ends.mean(1) - charts.skeleton.MOUTH, axis=1)
    kind = 3 * sides[:, 0] + sides[:, 1]
    for name, own in (
        ("along back, belly and fins", kind == 0),
        ("from arm to arm outside", kind == 4),
        ("from arm to arm inside", (kind == 8) & (far > charts.TUBE)),
        ("from outside to inside", kind == 5),
        ("from head to web outside", kind == 1),
        ("from head to web inside", kind == 2),
    ):
        if own.any():
            for share, limit in ((50, 1.5), (99, 5)):
                step = stays_below(off[own], long[own], share / 100)
                check.row(f"step in color {name}, {share} %", step, 0, "dE", 0, limit)


def colors(form, paint):
    """The painted animal where it shows each of the colors of adult.json best."""
    v, part, inside = paint.v, form["hide_part"], form["hide_inside"]
    far, across, normal = form["hide_far"], form["hide_across"], surface.normals(v, form["hide_f"])
    aside, web = np.minimum(across, 3 - across), part >= 0
    trunk = ~web & ~inside & (part == -1) & (v[:, 0] > 150) & (v[:, 0] < 1300) & (np.abs(v[:, 1]) < 560)
    blade = (part < -1) & (np.abs(v[:, 1]) > 800)
    out = far > 1500
    regions = {
        "back": trunk & (normal[:, 2] > 0.85),
        "belly": trunk & (normal[:, 2] < -0.85),
        "fin_upper": blade & (normal[:, 2] > 0.8),
        "fin_lower": blade & (normal[:, 2] < -0.8),
        "web_outside": web & ~inside & out & (aside > 1.1) & (v[:, 2] > 0),
        "web_bands": web & ~inside & (far > 800) & ~out & (aside < 0.4),
        "web_inside": web & inside & (far > 800) & (far < 1700) & (aside > 1.1),
        "beside_suckers": web & inside & out & (aside < 0.25),
    }
    for name, got in paint.shown(regions).items():
        want = adult.tone(name)
        check.row(f"lightness: {name.replace('_', ' ')}", got[0], want[0], "L*", want[0] - 7, want[0] + 4)
        shade = np.linalg.norm(got[1:] - want[1:])
        check.row(f"tone: {name.replace('_', ' ')}, off by", shade, 0, "dE", 0, 6)


def main(out):
    form, paint = load(out)
    fineness(form, paint), seams(paint), colors(form, paint)
    check.TABLE.show()


if __name__ == "__main__":
    main(steps.folder(__doc__))
