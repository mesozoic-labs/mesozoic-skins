"""Watch or film the adult Triceratops in MuJoCo.

    python view.py                                  # walk in a window
    python view.py --still                          # stand
    python view.py --still grazing                  # graze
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
    # The window looks at the root of the neck, which is near the middle of the animal.
    viewer.run(
        HERE,
        __doc__,
        stills=("standing", "grazing"),
        body="cervicals",
        distance=7.5,
        cameras=("beside", "ahead", "behind"),
        repeats=True,
    )
