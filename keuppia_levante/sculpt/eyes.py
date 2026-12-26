"""The two eyeballs. The lids of the skin leave their front free."""

import numpy as np

import adult
import body
import skeleton
from sculptkit.parts import eyeball, joined

#: Rings from the front of the eye to its back, and vertices round it.
RINGS, AROUND = 24, 48


def both():
    """Vertices, triangles and places in the image of the eye. The lens and the pupil lie deep in the ball, so its front
    is nearly round."""
    look, out = body.sight()[2], []
    for side in (1, -1):
        mirror = np.array([1, side, 1])
        ball = eyeball(
            skeleton.EYE * mirror, adult.value("eye", "ball") / 2, look * mirror, bulge=0.02, rings=RINGS, around=AROUND
        )
        out.append(ball)
    return *joined(*(ball[:2] for ball in out)), np.vstack([ball[2] for ball in out])
