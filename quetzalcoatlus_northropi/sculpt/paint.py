"""Countershading, filament-like strokes, eye markings and the fine structure of the wing membranes.

All colors are choices. Work on the surface in millimeters, so the texture can cross a UV seam.
"""

import numpy as np
from PIL import Image

import form
from sculptkit import atlas, parts, surface
from sculptkit.pattern import color, mix, noise, shade, wrinkles
from sculptkit.surface import step

SIZES = {"hide": 2048, "bill": 1024, "crest": 768, "arms": 1536, "membrane": 2048, "eyes": 384}


def coat(base, tint, share):
    return mix(base, color(tint), share)


def stroke(x, width):
    return np.exp(-((x / width) ** 2))


def hide(s):
    x, y, z = s.p.T
    cloud = noise(s.p, 63, 4, 10)
    hair = noise(s.p, 2.1, 2, 46, (6, 1, 1)) + 0.4 * noise(s.p, 1.4, 2, 43)
    fur = noise(s.p, 6, 3, 70, (5, 1, 1))
    d = s.n[:, 2] + 0.30 * cloud + 0.16 * fur + 0.1 * hair
    neck = step(x, 260, 650)
    base = shade(
        d,
        [
            (-1, "#e1ccaa"),
            (-0.4, "#f4debb"),
            (-0.20, "#ccb692"),
            (-0.13, "#594735"),
            (0.03, "#36494b"),
            (0.6, "#365d63"),
            (1, "#15333d"),
        ],
    )
    # A pale throat, then a line of dark lozenges on the neck.
    base = coat(base, "#dac4a4", neck * step(-d, -0.55, -0.33))
    bars = np.cos(0.039 * (x + z * 0.52) + 0.90 * cloud + 3 * d)
    neck_mark = step(bars, 0.18, 0.76) * step(d, -0.37, 0.26) * step(-x, -1810, -1570)
    base = coat(base, "#30474a", neck * neck_mark)
    base = coat(base, "#8e5536", step(d, 0.70, 0.86) * step(x, 640, 1700))
    base = coat(base, "#d8ac69", step(d + 0.42 * cloud, 0.65, 0.82) * step(-x, -440, 90) * 0.63)
    # A dark mask, ivory brow and rust rim around an amber iris.
    ex, _, ez = np.array(form.EYE) * 1000
    eye = np.hypot((x - ex) / 54, (z - ez) / 49)
    head = step(x + 28 * cloud, 1690, 1860)
    stripe = z - 463 - (ex - x) * 0.068 + cloud * 14
    base = coat(base, "#173536", head * step(-abs(stripe), -64, -36))
    base = coat(base, "#f6d695", head * stroke(stripe - 59, 18))
    base = coat(base, "#af5526", step(-eye + cloud * 0.08, -1.12, -0.94))
    base = coat(base, "#261e1b", step(-eye, -0.89, -0.75))
    base = coat(base, "#2d2524", step(x, 1870, 1940) * stroke(z - 301 + 0.22 * (x - 2000), 5))
    folds = wrinkles(s.p, 4, [1, 0, 0], 42)
    grain = hair * 0.21 + fur * 0.15 + cloud * 0.18 - folds * 0.17
    return {"color": base * (1 + grain[:, None]), "relief": 0.78 * hair + 0.45 * fur - 0.48 * folds}


def bill(s):
    x, y, z = s.p.T
    height = z - form.mouth(x / 1000) * 1000
    grain = noise(s.p, 2.5, 3, 47, (17, 1, 1))
    patch = noise(s.p, 39, 4, 42, (2, 1, 1))
    base = shade(
        x + 105 * patch,
        [
            (2080, "#a34d2b"),
            (2280, "#bb6638"),
            (2530, "#e3ac58"),
            (3160, "#d6aa6c"),
            (3640, "#674937"),
            (3840, "#322e2b"),
        ],
    )
    base = coat(base, "#f4e2af", step(-height, -4, 24) * 0.5)
    # A closed mouth, pale horn along the cutting edge, a narrow nasal opening.
    line = stroke(height, 4.0 + 3 * step(-x, -3370, -2150))
    base = coat(base, "#f6d391", stroke(height - 11, 6) * 0.60)
    base = coat(base, "#271e19", line)
    nose = np.hypot((x - 2316) / 55, (z - 417 + 0.29 * (x - 2316)) / 14)
    base = coat(base, "#f0bb79", stroke(nose - 1.13, 0.21))
    base = coat(base, "#382829", step(-nose, -1, -0.72))
    lines = wrinkles(s.p, 5.1, (0.45, 0, 1), 74)
    return {
        "color": base * (1 + (0.17 * patch + 0.17 * grain - 0.13 * lines)[:, None]),
        "relief": 0.4 * grain - lines * 0.14 - 1.7 * line - 2.2 * stroke(nose, 0.93),
    }


def crest(s):
    x, _, z = s.p.T
    cloud = noise(s.p, 18, 4, 44)
    angle = np.arctan2(x - 2340, z - 337)
    ridge = np.sin(153 * angle + 0.66 * cloud)
    grain = noise(s.p, 2.4, 2, 55, (1, 1, 3))
    distance = np.hypot(x - 2340, z - 337) + 13 * cloud + 7 * ridge
    base = shade(
        distance,
        [
            (125, "#c67837"),
            (240, "#eda948"),
            (335, "#de652e"),
            (490, "#9c331b"),
            (560, "#6c241b"),
            (578, "#fab550"),
            (604, "#392327"),
        ],
    )
    return {
        "color": base * (1 + (0.12 * grain + 0.13 * cloud + 0.09 * ridge)[:, None]),
        "relief": ridge * 0.46 + grain * 0.32,
    }


def membrane(s):
    x, y, _ = s.p.T
    front, back, _ = (1000 * form.OUTLINE(np.clip(y / 1000, 0.085, form.TIP))).T
    t = np.clip((front - x) / (front - back), 0, 1)
    cloud, fine = noise(s.p, 109, 4, 786), noise(s.p, 15, 3, 632)
    # Fine supporting fibers diverge toward the trailing edge. A looser set of irregular lines suggests blood vessels.
    fan = y + (x + 165) * (0.38 - y * 0.00022) + 10 * cloud + 1.6 * fine
    thread = np.sin(0.43 * fan) + 0.44 * np.sin(0.79 * fan)
    vein = stroke(noise(np.column_stack([x / 3, fan, np.zeros_like(x)]), 51, 3, 39), 0.052)
    upper = step(s.n[:, 2], -0.45, 0.45)
    # Warm translucent-looking skin, darker toward the spars and the tips.
    base = shade(
        t + 0.08 * cloud,
        [(0, "#383d38"), (0.19, "#875d43"), (0.39, "#af7047"), (0.7, "#d49e6a"), (0.94, "#e4c48e"), (1, "#9b6d45")],
    )
    base = coat(base, "#f4d9ac", (1 - upper) * 0.38)
    margin = t + 0.034 * cloud + 0.021 * fine + 0.06 * np.sin(y * 0.015 + x * 0.002)
    sweep = y + (1 - t) * 470 + 88 * cloud + 21 * fine + 160 * np.sin(9.1 * t + 0.5 * cloud)
    band = step(sweep, 2980, 3160) * step(-sweep, -3470, -3350)
    base = coat(base, "#683f2b", 0.74 * band)
    base = coat(base, "#fae4af", 0.82 * step(sweep, 3390, 3570))
    base = coat(base, "#293e42", step(sweep, 3780, 3990))
    spots = np.sin(fan * 0.026 + cloud * 2) * 0.26 + 0.8 * cloud + fine * 0.26
    base = coat(base, "#f5d7a0", step(spots, 0.31, 0.46) * 0.65 * step(-y, -4400, -3900))
    base = coat(base, "#273331", step(margin, 0.846, 0.96))
    base = coat(base, "#574130", step(t, 0.98, 1))
    base = coat(base, "#5d3326", vein * 0.22 * step(-y, -3810, -2570))
    grain = 0.13 * cloud + 0.11 * fine + 0.045 * thread
    return {"color": base * (1 + grain[:, None]), "relief": thread * 0.22 + fine * 0.26 + vein * 0.31}


def arms(s):
    x, y, _ = s.p.T
    large = noise(s.p, 55, 4, 10)
    grain = noise(s.p, 3.4, 3, 37, (1, 2.7, 1))
    d = s.n[:, 2] + 0.18 * large + 0.12 * grain
    base = shade(d, [(-0.7, "#ddc596"), (-0.2, "#896244"), (0.0, "#3d4140"), (0.58, "#284c52"), (1, "#22333b")])
    fleck = step(large + 0.33 * grain, 0.24, 0.52)
    base = coat(base, "#dfb26f", 0.63 * fleck)
    feet = step(-x, 1240, 1860)
    fingers = step(x, 393, 465)
    base = coat(base, "#a96737", np.maximum(feet, fingers) * 0.9)
    base = coat(base, "#32291b", np.maximum(step(-x, 2140, 2220), step(x, 505, 547)))
    wrinkles_ = wrinkles(s.p, 4, (1, 0.5, 0), 11)
    return {
        "color": base * (1 + (0.17 * large + 0.25 * grain - 0.24 * wrinkles_)[:, None]),
        "relief": 0.41 * grain - 0.49 * wrinkles_,
    }


def paint(folder, name, v, f, uv, scale):
    folder.mkdir(parents=True, exist_ok=True)
    size = max(1, round(SIZES[name] * scale))
    if name == "eyes":
        image = parts.eye_image((0.98, 0.69, 0.21), (0.69, 0.28, 0.04), pupil=22, iris=54, size=size)
        Image.fromarray(image).save(folder / "eyes_color.png")
        return 0
    brushes = {"arms": arms, "bill": bill, "crest": crest, "membrane": membrane, "hide": hide}
    images = atlas.bake(1000 * v, f, uv, size, brushes[name], surface.normals(v, f), chunk=500_000)
    return atlas.save_images(folder, name, images)
