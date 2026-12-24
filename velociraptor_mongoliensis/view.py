"""Watch or film the adult Velociraptor in MuJoCo.

    python view.py                                  # walk in a window
    python view.py --still                          # stand
    python view.py --still wings_open               # spread the wings
    python view.py --film walk.mp4                  # save the walk as a video, seen from its left
    python view.py --film walk.mp4 --camera ahead   # the same from ahead
    python view.py --film pose.png --still          # save a picture

This needs mujoco and numpy, and imageio and imageio-ffmpeg to save files. On macOS, open the window with mjpython.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))

from sculptkit import viewer  # noqa: E402

if __name__ == "__main__":
    viewer.run(HERE, __doc__, stills=("standing", "wings_open"), distance=2.2)
