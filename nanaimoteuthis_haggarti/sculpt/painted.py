"""Measure the painted skin and print it beside what is wanted: python painted.py OUT"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import charts  # noqa: E402
import check  # noqa: E402
import tones  # noqa: E402
from sculptkit import atlas, surface  # noqa: E402

Image.MAX_IMAGE_PIXELS = None


class Skin:
    """The three large images on the sculpture."""

    def __init__(self, out):
        self.form, self.skin = np.load(out / "form.npz", allow_pickle=True), np.load(out / "skin.npz")
        self.v, self.names = self.form["hide_v"], ("body", "outside", "inside")
        self.color, self.relief, folder = {}, {}, out / "textures"
        for name in self.names:
            self.color[name] = np.asarray(Image.open(folder / f"{name}_color.png").convert("RGB"))
            high = np.asarray(Image.open(folder / f"{name}_relief.png"), np.float32) / 65535
            self.relief[name] = high * float(self.skin[f"{name}_depth"]) * 1000

    def look(self, image, uv):
        """The values of an image at places on it, smoothly between pixels."""
        tall, wide = image.shape[:2]
        x, y = np.clip(uv[:, 0] * wide - 0.5, 0, wide - 1.001), np.clip((1 - uv[:, 1]) * tall - 0.5, 0, tall - 1.001)
        i, j = y.astype(int), x.astype(int)
        a, b = (y - i)[:, None], (x - j)[:, None]
        pick = lambda i, j: image[i, j].reshape(len(i), -1).astype(np.float32)  # noqa: E731
        above, below = pick(i, j) * (1 - b) + pick(i, j + 1) * b, pick(i + 1, j) * (1 - b) + pick(i + 1, j + 1) * b
        return above * (1 - a) + below * a

    def tones(self, name, uv):
        return tones.lab(self.look(self.color[name], uv) / 255)


def fineness(skin):
    hide = {name: skin.form[f"hide_{name}"] for name in ("v", "f", "part", "far", "inside", "across")}
    parts = charts.cut(hide)
    for name, low in zip(skin.names, (1.0, 2.0, 3.3)):
        f, uv, dense = skin.skin[f"{name}_f"], skin.skin[f"{name}_uv"], parts[name][2]
        size = len(skin.color[name])
        fine = charts.pixels(skin.v, f, uv, size)[dense == 1]
        check.row(f"{name}: skin to a pixel of {size}, mostly", np.median(fine), low, "mm.", 0, low)
        check.row(
            f"{name}: the same where it is coarsest (95 %)", np.percentile(fine, 95), 1.3 * low, "mm.", 0, 1.3 * low
        )
        check.row(f"{name}: share of the image that is used", 100 * atlas.covered(uv), 50, "%", 50, 100)
    count = sum(len(skin.skin[f"{name}_f"]) for name in skin.names)
    check.row("triangles that lie in one of the images", count, len(hide["f"]), "", len(hide["f"]), len(hide["f"]))


def seams(skin):
    """Color and height on both sides of every cut, at five places along each edge. Two tones that are less than 2 apart look
    the same."""
    f = np.vstack([skin.skin[f"{name}_f"] for name in skin.names])
    uv = np.concatenate([skin.skin[f"{name}_uv"] for name in skin.names])
    image = np.repeat(np.arange(3), [len(skin.skin[f"{name}_f"]) for name in skin.names])
    edge = np.concatenate([f[:, [i, (i + 1) % 3]] for i in range(3)])
    place = np.concatenate([uv[:, [i, (i + 1) % 3]] for i in range(3)])
    image = np.tile(image, 3)
    turned = edge[:, 0] > edge[:, 1]
    edge[turned], place[turned] = edge[turned][:, ::-1], place[turned][:, ::-1]
    order = np.lexsort(edge.T)
    edge, place, image = edge[order], place[order], image[order]
    one = np.flatnonzero((edge[1:] == edge[:-1]).all(1))
    cut = one[(image[one] != image[one + 1]) | (np.abs(place[one] - place[one + 1]).max((1, 2)) > 1e-6)]
    t = np.linspace(0.1, 0.9, 5)
    tone, high = [], []
    for side in (cut, cut + 1):
        spots = (place[side][:, None, 0] * (1 - t[:, None]) + place[side][:, None, 1] * t[:, None]).reshape(-1, 2)
        own = np.repeat(image[side], len(t))
        c, h = np.zeros((len(spots), 3)), np.zeros(len(spots))
        for k, name in enumerate(skin.names):
            c[own == k] = skin.tones(name, spots[own == k])
            h[own == k] = skin.look(skin.relief[name], spots[own == k])[:, 0]
        tone.append(c), high.append(h)
    middle = skin.v[edge[cut]].mean(1)
    far = np.repeat(np.linalg.norm(middle - charts.skeleton.MOUTH, axis=1), len(t))
    off = np.linalg.norm(tone[0] - tone[1], axis=1)
    kind = np.repeat(3 * np.minimum(image[cut], image[cut + 1]) + np.maximum(image[cut], image[cut + 1]), len(t))
    for name, own in (
        ("along back, belly and fin roots", kind == 0),
        ("from arm to arm outside", kind == 4),
        ("from arm to arm inside", (kind == 8) & (far > charts.TUBE)),
        ("from outside to inside", kind == 5),
        ("from head to web outside", kind == 1),
        ("from head to web inside", kind == 2),
    ):
        if own.any():
            check.row(f"step in color {name}, on average", off[own].mean(), 0, "dE", 0, 2)
            check.row(f"step in color {name}, 99 %", np.percentile(off[own], 99), 0, "dE", 0, 5)
    return tone, high, kind, middle


def colors(skin):
    """The lightness of the painted animal where it shows each of the colors of the evidence best."""
    v, part, inside = skin.v, skin.form["hide_part"], skin.form["hide_inside"]
    far, across, normal = skin.form["hide_far"], skin.form["hide_across"], surface.normals(v, skin.form["hide_f"])
    aside, web = np.minimum(across, 3 - across), part >= 0
    trunk = ~web & ~inside & (part == -1) & (v[:, 0] > 150) & (v[:, 0] < 1300) & (np.abs(v[:, 1]) < 560)
    blade = (part < -1) & (np.abs(v[:, 1]) > 800)
    out = far > 1500
    for name, own in (
        ("back", trunk & (normal[:, 2] > 0.85)),
        ("belly", trunk & (normal[:, 2] < -0.85)),
        ("fin_upper", blade & (normal[:, 2] > 0.8)),
        ("fin_lower", blade & (normal[:, 2] < -0.8)),
        ("web_outside", web & ~inside & out & (aside > 1.1) & (v[:, 2] > 0)),
        ("web_bands", web & ~inside & out & (aside < 0.4) & (v[:, 2] > 0)),
        ("web_inside", web & inside & (far > 1200) & (far < 2600) & (aside > 1.1)),
        ("beside_suckers", web & inside & out & (aside < 0.25)),
    ):
        found = []
        for image in skin.names:
            f, uv = skin.skin[f"{image}_f"], skin.skin[f"{image}_uv"]
            some = own[f].all(1)
            if some.any():
                found.append(skin.tones(image, uv[some].mean(1)))
        want = tones.own(name)
        got = np.vstack(found).mean(0)
        check.row(f"lightness: {name.replace('_', ' ')}", got[0], want[0], "L*", want[0] - 7, want[0] + 4)
        shade = np.linalg.norm(got[1:] - want[1:])
        check.row(f"tone: {name.replace('_', ' ')}, off by", shade, 0, "dE", 0, 6)


def main(out):
    skin = Skin(Path(out))
    fineness(skin), seams(skin), colors(skin)
    check.table()


if __name__ == "__main__":
    main(sys.argv[1])
