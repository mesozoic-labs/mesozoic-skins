"""Watch or film the giant finned octopus in MuJoCo.

    python view.py                                  # swim in a window
    python view.py --still                          # glide
    python view.py --still umbrella                 # hold the web wide open. half_open is halfway there
    python view.py --film swim.mp4                  # save one loop of swimming as a video, seen from its left
    python view.py --film swim.mp4 --camera crown   # the same from behind, into the open end of the web
    python view.py --film pose.png --still          # save a picture

With its web wide open the animal is too large for most cameras. This one stands far enough away:

    python view.py --film pose.png --still umbrella --camera far

This needs mujoco and numpy, and imageio and imageio-ffmpeg to save files. On macOS, open the window with mjpython.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))

from sculptkit import viewer  # noqa: E402

if __name__ == "__main__":
    # The window looks at the middle of the animal, which lies between the arms.
    viewer.run(
        HERE,
        __doc__,
        motion="swim.npz",
        stills=("gliding", "half_open", "umbrella"),
        body="left_arm_1_section_2",
        distance=9.5,
        cameras=("beside", "crown", "ahead", "far"),
        repeats=True,
    )
