"""Watch or film an animal's display model in MuJoCo. Each animal's view.py calls run() with its own defaults.

This needs mujoco and numpy, and imageio and imageio-ffmpeg to save files.
"""

import argparse
import time
from pathlib import Path

import mujoco
import numpy as np


def _beside(model):
    """A function that moves the cameras that stand in the world by a way. So they travel evenly beside the animal, and
    one sees it sway."""
    free, at = model.cam_bodyid == 0, model.cam_pos.copy()

    def move(way):
        model.cam_pos[free] = at[free] + way

    return move


def watch(model, poses, way, fps, body, distance, repeats):
    import mujoco.viewer

    data, move, before = mujoco.MjData(model), _beside(model), 0

    def traveled(count):
        """How far the cameras have come after so many pictures."""
        return way * (count % len(poses) if repeats else count) / len(poses)

    data.qpos[:] = poses[0]
    mujoco.mj_kinematics(model, data)
    with mujoco.viewer.launch_passive(model, data, show_left_ui=False, show_right_ui=False) as window:
        window.cam.lookat[:], window.cam.distance = data.body(body).xpos, distance
        window.cam.azimuth, window.cam.elevation = model.vis.global_.azimuth, model.vis.global_.elevation
        start = time.monotonic()
        while window.is_running():
            now = int((time.monotonic() - start) * fps)
            rounds, frame = divmod(now, len(poses))
            data.qpos[:] = poses[frame]
            # Keep moving on when the recorded motion starts over.
            data.qpos[:3] += 0 if repeats else rounds * way
            move(traveled(now))
            mujoco.mj_forward(model, data)
            with window.lock():
                window.cam.lookat[:] += traveled(now) - traveled(before)
            before = now
            window.sync()
            time.sleep(0.5 / max(fps, 24))


def film(model, poses, way, fps, path, camera, size):
    import imageio.v2 as imageio

    # MuJoCo refuses pictures that are larger than the model allows, which is 1920 x 1080.
    width, height = model.vis.global_.offwidth, model.vis.global_.offheight = size
    data, move = mujoco.MjData(model), _beside(model)
    options = {"fps": fps, "quality": 8, "macro_block_size": 2} if path.suffix != ".png" else {}
    with mujoco.Renderer(model, height, width) as renderer, imageio.get_writer(path, **options) as writer:
        for i, pose in enumerate(poses):
            data.qpos[:] = pose
            move(way * i / len(poses))
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=camera)
            writer.append_data(renderer.render())
    print(f"Wrote {path}")


def run(
    folder,
    doc,
    motion="walk.npz",
    stills=("standing",),
    body="pelvis",
    distance=3.0,
    cameras=("beside", "ahead"),
    repeats=False,
    optional=(),
    seen_by=None,
):
    """The command line. stills are the keyframes that --still can hold, the first one unless another is named. The window
    looks at the body from a distance in m. optional are the names of skins that nobody knows for sure that the animal
    had: --without-NAME leaves each of them out. seen_by names the camera for those stills that the first one does not
    show: {still: camera}.

    repeats says that the surroundings look the same again after the way of one loop, so that it can start over unseen.
    Otherwise the animal moves on and on.
    """
    folder = Path(folder)
    parser = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--still",
        nargs="?",
        const=stills[0],
        choices=stills,
        metavar="POSE",
        help=f"Hold one pose instead of moving: {' or '.join(stills)}",
    )
    parser.add_argument("--film", type=Path, help="Save a .mp4, or a .png with --still, instead of opening a window")
    parser.add_argument("--camera", choices=cameras, help="The camera for --film")
    parser.add_argument(
        "--size", type=int, nargs=2, default=[1920, 1080], metavar=("WIDTH", "HEIGHT"), help="Pixels of the film"
    )
    for name in optional:
        parser.add_argument(f"--without-{name}", action="store_true", help=f"Leave out the {name}")
    args = parser.parse_args()
    if args.film and bool(args.still) != (args.film.suffix == ".png"):
        parser.error("Use --film with a .mp4 for the motion, or with --still and a .png for a picture")
    if not (folder / "demo_skin").is_dir():
        parser.error("There is no demo_skin folder yet. Export the skin first, as the README describes under Export")
    model = mujoco.MjModel.from_xml_path(str(folder / "adult.xml"))
    for name in optional:
        if getattr(args, f"without_{name}"):
            # MuJoCo draws nothing that is wholly transparent, and no shadow of it.
            model.skin(name).rgba[3] = 0
    if args.still:
        poses, way, fps = model.key(args.still).qpos[None], np.zeros(3), 1.0
    else:
        with np.load(folder / motion) as recorded:
            (*poses, last), fps = recorded["qpos"], 1 / float(recorded["times"][1])
        way = last[:3] - poses[0][:3]  # The last pose is the first one again, where the next loop begins.
    if args.film:
        film(model, poses, way, fps, args.film, args.camera or (seen_by or {}).get(args.still, cameras[0]), args.size)
    else:
        watch(model, poses, way, fps, body, distance, repeats)
