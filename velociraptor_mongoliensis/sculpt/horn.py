"""Paint the claws: dark horn that grows in thin layers from the root, scratched and worn paler where it meets the ground."""

import numpy as np

from markings import TONE
from sculptkit import feathers
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

ROWS, AROUND = 23, 22  # As claws.Claw.mesh() lays out its points.


def lay_out(form, size):
    """Each claw's own place in the image. Returns UVs for the corners of the triangles, and per vertex the claw's number
    and size, and how far around it each point lies."""
    v, f, old = form["claws_v"], form["claws_f"], form["claws_uv"]
    each = ROWS * AROUND + 2
    claw = np.arange(len(v)) // each
    count = claw[-1] + 1
    rings = np.stack([v[i * each : i * each + ROWS * AROUND].reshape(ROWS, AROUND, 3) for i in range(count)])
    girth = np.linalg.norm(np.diff(np.concatenate([rings, rings[:, :, :1]], 2), axis=2), axis=3).sum(2).max(1)
    length = np.linalg.norm(np.diff(rings[:, :, 0], axis=1), axis=2).sum(1)
    corner, span, scale = feathers.lay_out(girth, length, 4, size)
    uv = old[f]
    # The last strip closes the ring: there the image goes on to its edge and does not run back to the start.
    wraps = (np.ptp(uv[..., 0], axis=1) > 0.5)[:, None]
    uv[..., 0] = np.where(wraps & (uv[..., 0] < 0.5) & (uv[..., 1] < 1), uv[..., 0] + 1, uv[..., 0])
    return corner[claw[f]] + uv * span[claw[f]], claw, length, scale


class Horn:
    """The painter of the claws, for atlas.bake()."""

    def __init__(self, length, rng):
        self.length = length
        self.chance = rng.random((len(length), 6)).astype(np.float32)

    def __call__(self, spot):
        k = np.rint(spot.claw).astype(int)
        t, turn, r = spot.along, 2 * np.pi * spot.around, self.chance[k]
        s = t * self.length[k]
        level = np.cos(turn)  # 1 on the upper edge, -1 on the keel.
        q = np.column_stack([np.cos(turn), np.sin(turn), np.zeros(len(t))])
        grain = noise(q * 7 + np.column_stack([0 * s, 9.1 * k, s / 22]), 1, 3, 171)
        fine = noise(q * 24 + np.column_stack([0 * s, 9.1 * k, s / 16]), 1, 2, 172)
        # Growth lines lean toward the tip on the keel, and stand closer near the root.
        line = s + 2.5 * (1 - level) + 1.2 * noise(q * 1.5 + 9.1 * k[:, None], 1, 2, 173)
        rings = noise(np.column_stack([line / np.interp(t, [0, 0.4], [0.9, 2.2]), 3.7 * k, 0 * s]), 1, 2, 174)
        broad = noise(np.column_stack([line / 9, 5.3 * k, 0 * s]), 1, 2, 175)

        color = mix(TONE["horn_root"], TONE["horn"], step(t + 0.10 * grain + 0.06 * broad, 0.02, 0.36))
        color = color * (1 + 0.30 * grain + 0.16 * fine + 0.16 * rings + 0.22 * broad)[:, None]
        # Worn where it touches things: along the keel, on the tip, and in single scratches.
        scratch = step(
            noise(np.column_stack([q[:, 0] * 9 + 0.12 * s, q[:, 1] * 9, s / 30 + 7.7 * k]), 1, 2, 176), 0.42, 0.60
        )
        keel = step(-level, 0.72, 1.0) * step(t, 0.12, 0.5)
        tip = step(t + 0.05 * grain, 0.84, 1.0)
        worn = np.clip(0.55 * keel * (0.7 + grain) + 0.70 * tip + 0.35 * scratch * step(t, 0.2, 0.6), 0, 1)
        color = mix(color, TONE["horn_worn"], 0.62 * worn)
        color = mix(color, TONE["horn_root"] * 1.25, 0.30 * step(level, 0.5, 1.0) * (1 - step(t, 0.3, 0.8)))
        # Dust on the claws of the foot, most in the lines near the root.
        low = 1 - step(spot.p[:, 2], 14, 75)
        dust = low * np.clip(
            0.18 + 0.5 * (1 - step(t, 0.05, 0.45)) + 0.7 * noise(spot.p, 7, 3, 177) - 0.35 * rings, 0, 1
        )
        color = mix(color, TONE["dust"], 0.50 * dust)
        color = color * (0.60 + 0.40 * step(spot.open, 0.02, 0.5))[:, None] * (1 + 0.10 * (r[:, :1] - 0.5))
        relief = (
            0.040 * rings * (1 - 0.6 * step(t, 0.4, 0.9)) + 0.045 * grain + 0.018 * fine + 0.06 * broad - 0.03 * scratch
        )
        return {"color": np.clip(color, 0.015, 0.9), "relief": relief}


def iris():
    """The colors of the eye for parts.eye_image(): at the pupil, at the rim, and around the iris."""
    return {"inner": TONE["iris"], "outer": TONE["iris_rim"], "white": TONE["lid"] * 0.8}
