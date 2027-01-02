"""Watch or film the adult Allosaurus in MuJoCo.

    python view.py                                  # walk in a window
    python view.py --still                          # stand
    python view.py --still threat                   # another pose at rest: feeding, looking_back, striking or resting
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
    # The window looks at the hips. The tail behind them is a little longer than the rest ahead of them.
    viewer.run(
        HERE,
        __doc__,
        stills=("standing", "threat", "feeding", "looking_back", "striking", "resting"),
        body="trunk",
        distance=10.0,
        cameras=("beside", "ahead", "behind"),
        repeats=True,
    )
