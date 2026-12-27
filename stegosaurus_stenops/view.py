"""Watch or film the adult Stegosaurus in MuJoCo.

    python view.py                                  # walk in a window
    python view.py --still                          # stand
    python view.py --still striking                 # another pose at rest: feeding, watching, striking or looking_back
    python view.py --film walk.mp4                  # save one loop of the walk as a video, seen from its left
    python view.py --film walk.mp4 --camera ahead   # the same from ahead, or from behind
    python view.py --film pose.png --still          # save a picture

This needs mujoco and numpy, and imageio and imageio-ffmpeg to save files. On macOS, open the window with mjpython.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))

from sculptkit import viewer  # noqa: E402

if __name__ == "__main__":
    # The window looks at the hips, which are near the middle of the animal.
    viewer.run(
        HERE,
        __doc__,
        stills=("standing", "feeding", "watching", "striking", "looking_back"),
        body="trunk",
        distance=7.0,
        cameras=("beside", "ahead", "behind"),
        repeats=True,
    )
