"""Measure the paint of a finished build: python painted.py OUT"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import adult
import body
import check
import skin
from sculptkit import atlas, steps, tones
from sculptkit.measure import Paint, stays_below

#: How many mm of skin one pixel of an image may show at most in the middle, and over 95 % of the skin. What is hidden
#: in the pocket of the mantle, the funnel and the eye sockets has larger ones.
FINE = {"body": (0.06, 0.10), "arms": (0.075, 0.10)}


def load(out):
    """The sculpture, and its large images."""
    form, painted, images = steps.load(out / "form.npz"), steps.load(out / "skin.npz"), {}
    for name in FINE:
        pixels = np.asarray(Image.open(out / "textures" / f"{name}_color.jpg"))
        images[name] = painted[f"{name}_f"], painted[f"{name}_uv"], pixels
    return form, Paint(form["hide_v"], images)


def fineness(paint, hide_f):
    for name, (f, uv, pixels) in paint.images.items():
        fine, area = atlas.pixels(paint.v, f, uv, len(pixels)), paint.area(f)
        for share, most in zip((0.5, 0.95), FINE[name]):
            step = 1000 * stays_below(fine, area, share)
            check.row(
                f"{name}: {share:.0%} of the skin has less to a pixel than", step, 1000 * most, "um", 0, 1000 * most
            )
        check.row(f"{name}: share of the image that is used", 100 * atlas.covered(uv), 55, "%", 50, 100)
    count = sum(len(f) for f, *_ in paint.images.values())
    check.row("triangles that lie in one of the images", count, len(hide_f), "", len(hide_f), len(hide_f))


def seams(paint):
    """The color on both sides of every cut. One runs along the inner edge of the lids, where the skin ends and the dark
    lining of the socket begins, so there the sides differ. Elsewhere single color cells make the largest steps."""
    edge, sides, off = paint.seams()
    ends = paint.v[edge]
    long = np.linalg.norm(ends[:, 0] - ends[:, 1], axis=1)
    kind = 2 * sides[:, 0] + sides[:, 1]
    lids = body.from_eye(ends.mean(1)) < 0.5 * adult.value("eye", "ball") + 1
    for name, own in (
        ("on the body", (kind == 0) & ~lids), ("on the arms", kind == 3), ("from the body to the arms", kind == 1),
    ):  # fmt: skip
        for share, limit in ((0.5, 2), (0.99, 7)):
            step = stays_below(off[own], long[own], share)
            check.row(f"step in color {name}, {share:.0%}", step, 0, "dE", 0, limit)


def colors(form, paint):
    """The painted animal where it shows each of the colors of adult.json best, as one sees it from a little way off."""
    hide = {name: form[f"hide_{name}"] for name in ("v", "f", "part", "far", "turn", "inside")}
    normal, s, _ = skin.prepare(hide)
    x, free = hide["v"][:, 0], (s["arm"] > 0.99) & (s["web"] < 0.02)
    trunk = (s["arm"] < 0.01) & (s["within"] < 0.01) & (s["bore"] < 0.01) & (s["tube"] < 0.01) & (x > -110) & (x < -48)
    outer = s["inner"] < 0.02
    regions = {
        "back": trunk & (s["up"] > 0.8),
        "side": trunk & (np.abs(s["up"] + 0.03) < 0.09),
        "belly": trunk & (s["up"] < -0.9),
        "head_top": (x > -22) & (x < -9) & (s["up"] > 0.8) & (s["eye"] > 5),
        "arm_back": free & outer & (s["up"] > 0.8) & (s["far"] < 70) & (s["low"] < 0.05),
        "arm_far": free & outer & (s["up"] > 0.8) & (s["far"] > 110) & (s["end"] > 45),
        "web_outside": outer & (s["web"] > 0.6) & (s["left"] > 8) & (s["tube"] < 0.01),
        "sucker_side": free & (s["inner"] > 0.98) & (s["far"] < 110),
        "web_inside": (s["web"] > 0.9) & (s["inner"] > 0.98) & (s["left"] > 2),
        "funnel": (s["tube"] > 0.98) & (s["bore"] < 0.01) & (normal[:, 2] < -0.5) & (s["tube_end"] > 2.5),
    }
    for name, got in paint.shown(regions).items():
        want = tones.lab(adult.value("colors", name) / 255)
        check.row(f"lightness: {name.replace('_', ' ')}", got[0], want[0], "L*", want[0] - 7, want[0] + 5)
        shade = np.linalg.norm(got[1:] - want[1:])
        check.row(f"tone: {name.replace('_', ' ')}, off by", shade, 0, "dE", 0, 6)


def main(out):
    form, paint = load(out)
    fineness(paint, form["hide_f"]), seams(paint), colors(form, paint)
    check.pupil(out, form["eyes_v"], form["eyes_f"])
    check.TABLE.show()


if __name__ == "__main__":
    main(steps.folder(__doc__))
