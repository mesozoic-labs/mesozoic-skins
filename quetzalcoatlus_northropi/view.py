"""Watch the flight model made by sculpt/make.py. An optional first argument gives the build directory.

    python quetzalcoatlus_northropi/view.py
    python quetzalcoatlus_northropi/view.py build/my-copy --still --camera portrait --film head.png
    python quetzalcoatlus_northropi/view.py --camera wings --film wings.mp4

With a flight trace the viewer plays a recorded glide and resets. Otherwise it shows the shoulder sweep.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))

from sculptkit import viewer  # noqa: E402

if __name__ == "__main__":
    folder = (
        Path(sys.argv.pop(1))
        if len(sys.argv) > 1 and not sys.argv[1].startswith("-")
        else HERE.parent / "build" / HERE.name
    )
    viewer.run(
        folder,
        __doc__,
        motion="motion.npz",
        body="torso",
        distance=12,
        repeats=True,
        cameras=("glide", "wings", "portrait"),
        stills=("spread", "raised", "lowered"),
    )
