"""Paint the eyes: a deep amber iris with a dark rim, in the shadow of the upper lid."""

import numpy as np

from adult import number
from markings import TONE
from sculptkit import parts
from sculptkit.pattern import noise
from sculptkit.surface import step


def picture(size):
    """The eyeball seen along its line of sight, as parts.eyeball() lays it out, and a copy with a spot of light on it.

    The renders mirror the sky in the wet cornea. MuJoCo and the website do not, and without a light an eye looks dead.
    """
    pupil, iris = number("eye", "pupil"), number("eye", "iris")
    color = parts.eye_image(TONE["iris"], TONE["iris_rim"], TONE["lid"] * 0.55, pupil, iris, size=size, fibers=0.42,
                            shadow=0.0) / 255  # fmt: skip
    y, x = np.mgrid[0:size, 0:size]
    x, y = ((x + 0.5) / size * 2 - 1) * 180, (1 - (y + 0.5) / size * 2) * 180  # Degrees from the line of sight.
    away, turn = np.hypot(x, y), np.arctan2(y, x)
    ring = np.column_stack([3 * np.cos(turn).ravel(), 3 * np.sin(turn).ravel(), away.ravel() / 3.4])
    inside = step(away, pupil, pupil + 2) * (1 - step(away, iris - 4, iris))
    # Fine rings and darker flecks lie across the fibers. Light that falls in from above gathers in the lower half.
    color = color * (1 + 0.22 * inside * noise(ring, 1, 2, 5).reshape(size, size))[..., None]
    glow = np.exp(-((x / 34) ** 2) - ((y + 27) / 13) ** 2) * inside
    color = color * (1 + 0.55 * glow)[..., None]
    # The lids lie close around the ball: their shadow is deepest above and narrow below.
    color = color * (1 - 0.78 * step(y + 0.10 * np.abs(x), -2, 34))[..., None]
    color = color * (1 - 0.45 * step(away, 33, 48))[..., None]
    light = 1 - step(np.hypot((x + 4) / 1.25, y - 17), 2.2, 4.6)
    small = 0.35 * (1 - step(np.hypot(x - 9, y + 13), 0.8, 3.0))
    lit = color + (np.array([1.0, 0.97, 0.92]) - color) * np.maximum(0.88 * light, small)[..., None]
    return {"color": color, "mujoco": lit}
