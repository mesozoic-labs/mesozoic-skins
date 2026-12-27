"""The colors of the hide, chosen and not known: dark above and paler below, a dark face, a pale throat.

The pattern is worked out for the middle of each scale, so each scale gets one color and the borders of all patches run
between the scales. This is chosen.
"""

import numpy as np
from PIL import Image
from scipy.special import ndtri

import regions
from adult import SPEC
from bosses import DOME
from ossicles import GRAIN
from sculptkit import atlas, parts
from sculptkit.pattern import color as from_text
from sculptkit.pattern import mix, noise, shade
from sculptkit.surface import step

C = SPEC["colors"]
TONE = {name: from_text(value) for name, value in C.items() if isinstance(value, str) and value.startswith("#")}


def _trunk(q, points):
    """Neck, trunk and tail from the belly to the back, with darker saddles across the back that fray out below."""
    wide, near = noise(points, 190, 3, 51), noise(points, 70, 2, 57)
    height = q.height + C["wander"] * (1.5 * wide + 0.8 * near)
    color = shade(height, [(at, TONE[name]) for at, name in C["heights"]])
    x, saddle = points[:, 0] + C["saddles_sway"] * wide, np.zeros(len(points))
    for at, half in C["saddles"]:
        saddle = np.maximum(saddle, np.exp(-(((x - at) / half) ** 2) / 1.3))
    saddle *= step(height + 0.14 * noise(points, 110, 3, 52), *C["saddles_end"])
    return color * (1 + 0.35 * C["saddle"] - 1.35 * C["saddle"] * saddle)[:, None]


def pattern(q, share, chance, kind):
    """The color of each scale. share holds the regions its middle belongs to, chance some random numbers of its own, and
    kind is 0 for ordinary scales. Left and right differ, because the noise belongs to places on the animal.
    """
    points, up = q.there, q.n[:, 2]

    def part(*wanted):
        return regions.of(share, *wanted)

    broad, small = noise(points, 230, 3, 53), noise(points, 48, 3, 54)
    color = _trunk(q, points)
    # The tail: pale below to its middle, and its last quarter dark all round.
    under = part("under side of the tail and vent")
    color = mix(color, TONE["tail_under"], 0.75 * under * step(-up + 0.4 * broad, 0.05, 0.7))
    color = mix(color, TONE["tail_end"], step(-points[:, 0] + 160 * broad, 1700, 2250))
    # Throat and under side of the neck, pale. Where the neck widens to the breast this runs out into the flank.
    pale = np.maximum(
        part("under side of the neck"), step(0.34 - q.height + 0.10 * broad, 0, 0.26) * part("side of the neck")
    )
    color = mix(color, TONE["throat"], 0.85 * pale)
    # The legs: outside a little darker than the flank and darker still toward the ground, inside as pale as the belly.
    limb, z = part(*regions.HIND, *regions.FORE, "band above the hooves"), q.z + 70 * broad
    leg = shade(
        z, [(90, TONE["foot_skin"]), (330, TONE["leg_lower"]), (560, TONE["leg_lower"]), (900, TONE["leg_upper"])]
    )
    leg = leg * (1 + 0.16 * noise(points, 85, 3, 55) * step(z, 450, 800))[:, None]  # Faint mottling.
    # The webs of skin behind the arm and before the thigh go over into the leg outside. Inside that before the thigh is
    # pale. The other one stays dark there too: its free edge curls inward, and would be a pale fleck beside the elbow.
    arm, thigh = part("behind the arm and armpit"), part("groin and web before the thigh")
    inside = step(-q.n[:, 1], 0.15, 0.65)
    color = mix(color, leg, np.maximum(limb, arm * (0.90 - 0.15 * inside) + 0.30 * thigh * (1 - inside)))
    color = mix(color, TONE["leg_inner"], 0.75 * np.maximum(limb, 0.3 * arm + thigh) * inside * step(z, 330, 760))
    # Breast and arm meet in a fold. The arm that swings ahead turns the skin before it up to the sun, where the tone of
    # the belly would be a pale fleck. So beside the arm the breast is nearly as dark as the flank.
    chest = part("chest and foot of the neck in front") * step(q.y, 60, 160)
    color = mix(color, TONE["flank"], 0.65 * chest)
    # The head: a dark mask on snout, brow and top, paler cheeks, a pale throat.
    head = np.clip(part(*regions.HEAD), 0, 1)
    hx, hz = q.head[:, 0], q.head[:, 2]
    line = np.interp(hx, (-420, -330, -236, -180, -70), (38, 30, 6, 10, -6))
    mask = step(hz - line + 16 * noise(points, 60, 3, 56) + 8 * noise(points, 16, 2, 58), -12, 22)
    jowl = step(-22 - hz + 14 * noise(points, 50, 2, 59), -8, 34)
    face = mix(np.tile(TONE["cheek"], (len(points), 1)), TONE["throat"], 0.55 * jowl)
    color = mix(color, mix(face, TONE["head_mask"], 0.92 * mask), head)
    chin = part("throat under the lower jaw")
    color = mix(color, mix(TONE["throat"], TONE["cheek"], np.clip(0.25 + 0.9 * broad, 0, 0.6)), 0.9 * chin)
    # The collars of plates and spikes, dark and dusty.
    color = mix(color, TONE["collar"], 0.8 * part("collar at the foot of a plate", "collar at the foot of a spike"))
    color = mix(color, color * 0.92, kind == DOME)
    # The flat scales have no dark seams on them, so their own tone is a little darker. From afar they do not stand out.
    ossicle = TONE["neck_ossicle"] * (1 + 0.10 * broad)[:, None]
    color = mix(color, ossicle, 0.20 * (kind == GRAIN)) * (1 - 0.06 * (kind == GRAIN))[:, None]
    # No two scales are alike.
    single = C["uneven"] * ndtri(np.clip(chance[:, 4], 0.02, 0.98))
    color = color * (1 + single + 0.10 * small + 0.07 * broad)[:, None]
    color *= 1 + 0.05 * (chance[:, 5:6] - 0.5) * np.array([1.0, 0.1, -1.0])
    return np.clip(color, 0.02, 0.9).astype(np.float32)


def eye_image(size=1024, look="color"):
    """Both eyes: a brown iris that darkens softly toward its rim, a round pupil, and the fleshy corner in front.

    The image counts angles from the line of sight. To the left in it is the front of the head, on both sides. One small
    bright spot of mirrored sky is painted in the image for MuJoCo, whose renderer has no reflections. Blender adds its
    own.
    """
    c = SPEC["eye"]
    pupil, iris = (np.rad2deg(np.arcsin(c[name] / c["diameter"])) for name in ("pupil", "iris"))
    white = 0.55 * TONE["head_mask"] * (1.1, 0.9, 0.8)
    image = parts.eye_image(
        TONE["iris"], TONE["iris_rim"], white=white, pupil=pupil, iris=iris, size=size, fibers=0.38, shadow=0.3
    )
    image = image.astype(np.float32) / 255
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    away, turn = 180 * np.hypot(x, y), np.arctan2(y, -x)
    fold = step(away * np.cos(turn), iris * 1.03, iris * 1.18) * (1 - step(np.abs(turn), 0.5, 1.0))
    image = mix(image.reshape(-1, 3), 1.6 * TONE["nostril"], 0.7 * fold.ravel()).reshape(size, size, 3)
    if look != "color":
        far = np.hypot((180 * -x - 6) / 1.2, 180 * y - 9).ravel()
        glint = 0.9 * (1 - step(far, 1.6, 5.5))
        image = mix(image.reshape(-1, 3), np.array((0.93, 0.94, 0.93)), glint).reshape(size, size, 3)
    return Image.fromarray(atlas.as_bytes(image))
