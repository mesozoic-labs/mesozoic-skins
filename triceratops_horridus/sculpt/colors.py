"""The colors of the hide, chosen and not known: dark above and paler below, a dark face, two rust fields on the frill.

The pattern is worked out for the middle of each scale, so each scale gets one color and the borders of all patches run
between the scales. This is chosen.
"""

import numpy as np
from PIL import Image
from scipy.special import ndtri

import face
from regions import FACE
from sculptkit import atlas, parts
from sculptkit.pattern import mix, noise
from sculptkit.surface import step
from spec import SPEC

C = SPEC["colors"]
TONE = {
    name: np.array(value, np.float32)
    for name, value in C.items()
    if name not in ("basis", "notes") and np.size(value) == 3
}


def _fields(local, points):
    """The two display fields on the frill, from 0 to 1. Their edges differ from left to right."""
    c = C["fields"]
    turn, reach = np.deg2rad(c["turn"]), np.array(c["reach"], float)
    away = np.column_stack([local[:, 0] - c["at"][0], np.abs(local[:, 1]) - c["at"][1]])
    along = np.column_stack(
        [-np.cos(turn) * away[:, 0] + np.sin(turn) * away[:, 1], np.sin(turn) * away[:, 0] + np.cos(turn) * away[:, 1]]
    )
    far = np.linalg.norm(along / reach, axis=1) + 0.30 * noise(points, 190, 3, 61)
    return 1 - step(far, 1 - c["soft"], 1 + 0.4 * c["soft"])


def pattern(q, share, names, chance, kind, points):
    """The color of each scale. share holds the regions its middle belongs to, chance some random numbers of its own, and
    kind is 0 for ordinary scales.

    points are the middles as they are on the animal, so that left and right differ.
    """

    def part(*wanted):
        return sum(share[:, names.index(name)] for name in wanted)

    height, up = q.height, q.n[:, 2]
    blotch = noise(points, 260, 3, 51)
    # Trunk, neck and tail from the belly to the back. On the throat the pale ends lower than on the belly.
    behind, ahead, lower = C["throat"]
    pale = height + 0.10 * blotch + lower * step(points[:, 0], behind, ahead)
    color = mix(np.tile(TONE["belly"], (len(points), 1)), TONE["flank"], step(pale, *C["belly_reaches"]))
    dark = step(height + 0.16 * blotch, *C["back_reaches"]) * step(up, -0.1, 0.5)
    color = mix(color, TONE["back"], dark)
    # Irregular darker saddles across the back, each some 0.3 to 0.6 m wide.
    saddle = noise(points + 90 * blotch[:, None], 430, 2, 52, stretch=(1, 2.4, 2.8))
    saddle = step(saddle, 0.02, 0.26) * step(height, 0.34, 0.66)
    color *= (1 - C["saddle"] * saddle)[:, None]
    # The insides of the legs are as pale as the belly, the outsides darken a little toward the ground.
    limb = part("outer thigh", "web before thigh and groin", "shin", "knee", "ankle", "top of the foot and toes", "upper arm", "forearm", "armpit and inside of the elbow", "back of the hand", "sole")  # fmt: skip
    inside = step(-q.n[:, 1], -0.1, 0.55)
    leg = mix(np.tile(TONE["flank"], (len(points), 1)), mix(TONE["flank"], TONE["belly"], np.full(1, 0.75)), inside)
    leg = leg * (1 - 0.16 * (1 - step(q.z, 250, 900)))[:, None]
    color = mix(color, leg, limb)
    # The head: a dark mask from the snout to the eye, paler cheeks and jaws.
    local = q.head
    head = part("throat and lower jaw", *FACE)
    away = np.linalg.norm(local - face.EYE, axis=1)
    mask = np.maximum(
        step(local[:, 0] + 0.55 * (local[:, 2] - 250) + 60 * blotch, -560, -330) * step(local[:, 2], 0, 70),
        0.85 * (1 - step(away + 40 * noise(points, 90, 3, 53), 70, 215)),
    )
    skin = mix(np.tile(TONE["cheek"], (len(points), 1)), TONE["mask"], 0.88 * mask)
    skin = mix(
        skin, mix(TONE["cheek"], TONE["belly"], np.full(1, 0.45)), part("throat and lower jaw") * step(-up, 0.0, 0.7)
    )
    color = mix(color, skin, head)
    # The frill, warmer, with its two fields. Near their edge single scales already have the other color.
    frill = part("frill, upper surface", "frill edge", "frill, under side")
    over = part("frill, upper surface")
    ground = np.tile(TONE["frill"], (len(points), 1)) * (1 + 0.16 * noise(points, 120, 3, 54))[:, None]
    fields = _fields(local, points) * step(over, 0.45, 0.9)
    fields = step(fields + 0.42 * (chance[:, 3] - 0.5) * (kind == 0), 0.32, 0.72)
    ground = mix(ground, TONE["field"], 0.8 * fields)
    color = mix(color, ground, frill)
    # No two scales are alike.
    single = C["uneven"] * ndtri(np.clip(chance[:, 4], 0.02, 0.98))
    color *= (1 + single + 0.07 * noise(points, 95, 2, 55) + 0.05 * noise(points, 700, 2, 56))[:, None]
    color *= 1 + 0.035 * (chance[:, 5:6] - 0.5) * np.array([1.0, 0.1, -1.0])
    return np.clip(color, 0.02, 0.9).astype(np.float32)


def ground(q, share, names, points):
    """The same pattern as it runs on from point to point, without the differences between single scales."""
    even = np.full((len(points), 6), 0.5)
    return pattern(q, share, names, even, np.ones(len(points)), points)


def eye_image(size=1024, look="color"):
    """Both eyes: a warm brown iris with a dark rim, a round pupil, and the fleshy corner in front.

    The iris is painted lighter than it would be, because brow and lids shade it. The image counts angles from the line of
    sight. To the left in it is the front of the head, on both sides. The bright spot of the mirrored sky is painted as well,
    weaker in the image for Blender (look "color"), which adds its own reflections, than in the one for MuJoCo.
    """
    c = SPEC["eye"]
    pupil, iris = (np.rad2deg(np.arcsin(c[name] / c["diameter"])) for name in ("pupil", "iris"))
    white = 0.62 * TONE["mask"] * (1.0, 0.86, 0.78)
    image = parts.eye_image(
        TONE["iris"], TONE["iris_edge"], white=white, pupil=pupil, iris=iris, size=size, fibers=0.42, shadow=0.5
    )
    image = image.astype(np.float32) / 255
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    away, turn = 180 * np.hypot(x, y), np.arctan2(y, -x)
    # The third eyelid shows as a moist fold in the front corner. The rest of the white is stained brown.
    fold = step(away * np.cos(turn), iris * 1.03, iris * 1.16) * (1 - step(np.abs(turn), 0.5, 1.0))
    image = mix(image.reshape(-1, 3), TONE["nostril"] * (1.25, 0.95, 0.90), 0.8 * fold.ravel()).reshape(size, size, 3)
    c = C["glint"]
    for (ahead, up), radius, strength in c["spots"]:
        # Longer than high, as a strip of bright sky over the horizon would be, and without a hard edge.
        far = np.hypot((180 * -x - ahead) / 1.25, (180 * y - up) / 0.88).ravel()
        share = c["shares"][look] * strength * (1 - step(far, 0.3 * radius, 1.3 * radius))
        image = mix(image.reshape(-1, 3), np.array(c["color"]), share).reshape(size, size, 3)
    return Image.fromarray(atlas.as_bytes(image))
