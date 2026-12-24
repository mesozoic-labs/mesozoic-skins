"""Watch or film an animal's display model in MuJoCo. Each animal's view.py calls run() with its own defaults.

This needs mujoco and numpy, and imageio and imageio-ffmpeg to save files.
"""

import argparse
import time
from pathlib import Path

import mujoco
import numpy as np


def watch(model, poses, fps, body, distance):
    import mujoco.viewer

    data = mujoco.MjData(model)
    # Keep moving on when the recorded motion starts over: its way and one more step, the mean of its first and last.
    onward = np.zeros(3)
    if len(poses) > 1:
        onward = poses[-1][:3] - poses[0][:3] + (poses[1][:3] - poses[0][:3] + poses[-1][:3] - poses[-2][:3]) / 2
    with mujoco.viewer.launch_passive(model, data, show_left_ui=False, show_right_ui=False) as window:
        window.cam.type, window.cam.trackbodyid = mujoco.mjtCamera.mjCAMERA_TRACKING, model.body(body).id
        window.cam.distance = distance
        start = time.monotonic()
        while window.is_running():
            rounds, frame = divmod(int((time.monotonic() - start) * fps), len(poses))
            data.qpos[:] = poses[frame]
            data.qpos[:3] += rounds * onward
            mujoco.mj_forward(model, data)
            window.sync()
            time.sleep(0.5 / max(fps, 24))


def film(model, poses, fps, path, camera, size):
    import imageio.v2 as imageio

    width, height = size
    data = mujoco.MjData(model)
    options = {"fps": fps, "quality": 8, "macro_block_size": 2} if path.suffix != ".png" else {}
    with mujoco.Renderer(model, height, width) as renderer, imageio.get_writer(path, **options) as writer:
        for pose in poses:
            data.qpos[:] = pose
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=camera)
            writer.append_data(renderer.render())
    print(f"Wrote {path}")


def run(folder, doc, motion="walk.npz", still="standing", body="pelvis", distance=3.0, cameras=("beside", "ahead")):
    """The command line. still names the keyframe to hold, body the one that the window follows from a distance in m."""
    folder = Path(folder)
    parser = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--still", action="store_true", help="Hold one pose instead of moving")
    parser.add_argument("--film", type=Path, help="Save a .mp4, or a .png with --still, instead of opening a window")
    parser.add_argument("--camera", default=cameras[0], choices=cameras)
    parser.add_argument("--size", type=int, nargs=2, default=[1920, 1080], metavar=("WIDTH", "HEIGHT"))
    args = parser.parse_args()
    if args.film and args.still != (args.film.suffix == ".png"):
        parser.error("Use --film with a .mp4 for the motion, or with --still and a .png for a picture")
    if not (folder / "demo_skin").is_dir():
        parser.error("There is no demo_skin folder yet. Export the skin first, as the README describes under Export")
    model = mujoco.MjModel.from_xml_path(str(folder / "adult.xml"))
    if args.still:
        poses, fps = model.key(still).qpos[None], 1.0
    else:
        with np.load(folder / motion) as recorded:
            poses, fps = recorded["qpos"], 1 / float(recorded["times"][1])
    if args.film:
        film(model, poses, fps, args.film, args.camera, args.size)
    else:
        watch(model, poses, fps, body, distance)
