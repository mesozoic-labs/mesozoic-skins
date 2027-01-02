"""Paint the inside of the mouth: pale wet skin, rosy gums, a flat tongue and a dark throat. All of it is chosen."""

import numpy as np
from scipy.spatial import cKDTree

import mouth
from adult import SPEC, head_frame
from colors import TONE
from sculptkit.pattern import mix, noise
from sculptkit.surface import step


def places(v, f, jaw):
    """What the painter has to know at each vertex. jaw tells how much each goes with the lower jaw."""
    local = head_frame().back(v)
    flat = np.column_stack([local[:, 0], np.abs(local[:, 1])])
    sides, count = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0, return_counts=True)
    rim = np.unique(sides[count == 1])
    lips = v[rim[local[rim, 0] > SPEC["mouth"]["line"][-1][0] - 4]]
    # Behind the last teeth and in the stretching skin of the cheek the gums and the tongue run out softly.
    of_the_jaw = step(jaw, 0.25, 0.75)
    teeth = (
        mouth.beside_the_teeth("upper", flat) * (1 - of_the_jaw) + mouth.beside_the_teeth("lower", flat) * of_the_jaw
    )
    return {
        "below": (jaw > 0.5) * 1.0,
        "ahead": local[:, 0],
        "inside": cKDTree(lips).query(v)[0],
        "teeth": teeth + 40 * step(-flat[:, 0], -290, -245),
        "tongue": mouth.tongue_reaches(flat[:, 0]) - flat[:, 1] - 40 * (1 - step(jaw, 0.55, 0.95)),
    }


def charts(f, where):
    """Palate and floor lie flat, each as one piece."""
    return (where["below"][f].mean(1) > 0.5).astype(int), None


class Lining:
    """The painter of the lining."""

    def __call__(self, spot):
        p = np.asarray(spot.p, np.float32)
        fine, coarse, broad = noise(p, 1.4, 2, 91), noise(p, 5, 2, 92), noise(p, 20, 3, 93)
        color = np.tile(TONE["mouth_lining"], (len(p), 1))
        gum = 1 - step(spot.teeth + 2.5 * coarse, 5, 14)
        color = mix(color, TONE["gum"], gum)
        # At the teeth the gums are darker, and fine vessels run through all of it.
        color *= (1 - 0.18 * (1 - step(spot.teeth, 0.5, 4)))[:, None]
        vessels = np.clip(1 - 5 * np.abs(noise(p, 11, 3, 94)), 0, 1) ** 2
        color = mix(color, color * (0.93, 0.74, 0.72), 0.45 * vessels * (1 - gum))
        tongue = step(spot.tongue, -1.5, 2.5)
        color = mix(color, TONE["tongue"] * (1 + 0.05 * fine)[:, None], tongue)
        color = color * (1 + 0.05 * fine + 0.08 * coarse + 0.10 * broad)[:, None]
        # The inner face of the lips goes over from the dark line between them to the gums.
        lip = 1 - step(spot.inside + 2 * coarse, 3, 13)
        color = mix(color, TONE["lip_inner"] * (1 + 0.08 * coarse)[:, None], 0.9 * lip)
        depth = step(20 * broad - spot.ahead, -250, -90)
        color = mix(color, TONE["gullet"] * (1 + 0.2 * broad)[:, None], 0.92 * depth)
        pimples = np.clip(noise(p, 1.1, 1, 95), 0, 1) * tongue
        rough = 0.22 - 0.04 * gum + 0.10 * tongue + 0.06 * lip + 0.05 * coarse
        return {
            "color": np.clip(color, 0.01, 0.9),
            "relief": 0.10 * fine + 0.18 * coarse + 0.35 * pimples - 0.10 * vessels,
            "rough": np.clip(rough, 0.1, 0.9),
            "hollow": 1 - 0.55 * depth,  # MuJoCo does not know how little light reaches the throat.
        }
