"""Watch or film Keuppia in MuJoCo.

    python view.py                                  # swim in a window
    python view.py --still                          # glide
    python view.py --still resting                  # sit on the ground. The others are crawling, umbrella and defending
    python view.py --without-fins                   # nobody knows whether it had fins, so they can be left out
    python view.py --film swim.mp4                  # save one loop of swimming as a video, seen from its left
    python view.py --film swim.mp4 --camera arms    # the same from behind, into the bundle of arms
    python view.py --film swim.mp4 --camera fan     # and from above and behind, as the arms open and close

Two cameras are made for pictures of the poses, and --film takes them by itself. One looks down at the ground, because
the usual one stays in open water far above and shows neither resting nor crawling. One stands so far away that the
spread arms of umbrella and defending fit into its picture:

    python view.py --film resting.png --still resting
    python view.py --film umbrella.png --still umbrella

This needs mujoco and numpy, and imageio and imageio-ffmpeg to save files. On macOS, open the window with mjpython.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))

from sculptkit import viewer  # noqa: E402

if __name__ == "__main__":
    # The window looks at the mouth, which lies near the middle between the tip of the mantle and those of the arms.
    viewer.run(
        HERE,
        __doc__,
        motion="swim.npz",
        stills=("gliding", "resting", "crawling", "umbrella", "defending"),
        body="head_front",
        distance=0.45,
        cameras=("beside", "arms", "fan", "ahead", "far", "ground"),
        repeats=True,
        optional=("fins",),
        seen_by={"resting": "ground", "crawling": "ground", "umbrella": "far", "defending": "far"},
    )
