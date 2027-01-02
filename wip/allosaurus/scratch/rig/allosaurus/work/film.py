"""film.py NAME OUT.mp4|OUT.png [--camera beside|ahead|behind|foot|feet] [--frames A B] [--sheet COLUMNS COUNT] : films build/NAME, or puts moments on a sheet."""
import argparse, sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
import imageio.v2 as imageio
from PIL import Image, ImageDraw
a = argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("out"); a.add_argument("--camera", default="beside"); a.add_argument("--frames", type=int, nargs=2); a.add_argument("--sheet", type=int, nargs=2)
a.add_argument("--size", type=int, nargs=2, default=[960, 540]); a.add_argument("--slow", type=int, default=1); a.add_argument("--fps", type=int, default=24); a = a.parse_args()
folder = R / "build" / a.name; model = rig.load(folder / "adult.xml"); data = mujoco.MjData(model); q = np.load(folder / "walk.npz")["qpos"]; n = len(q) - 1
speed = (q[-1, 0] - q[0, 0]) / n; model.vis.global_.offwidth, model.vis.global_.offheight = 1920, 1080
# target against the evenly moving body, distance, azimuth (90 = from its left), elevation, angle of view; foot: the camera stands still beside the left foot
VIEWS = {"beside": ((-1.05, 0, 1.13), 15.5, 90, 2, 19.5), "ahead": ((.9, 0, 1.15), 11.2, 14, 3, 17), "behind": ((-.8, 0, 1.2), 11.5, 165, 7, 19), "feet": ((0, 0, .55), 6.0, 90, 2, 20), "front": ((.5, 0, 1.0), 12, 0, 2, 13)}
lands = None
if a.camera in ("foot", "foot_behind"):
    at = []
    for k in range(n): data.qpos[:] = q[k]; mujoco.mj_kinematics(model, data); at.append(data.body("left_toe_3").xpos.copy())
    at = np.array(at)
count = a.sheet[1] if a.sheet else n; first, last = a.frames or (0, n); picks = np.round(np.linspace(first, last, count, endpoint=False)).astype(int) if a.sheet else np.arange(first, last)
pictures = []
with mujoco.Renderer(model, a.size[1], a.size[0], max_geom=2000) as renderer:
    for k in picks:
        k_ = k % n; data.qpos[:] = q[k_]; data.qpos[0] += (k // n) * (q[-1, 0] - q[0, 0]); mujoco.mj_forward(model, data); body = q[0, 0] + speed * k
        camera = mujoco.MjvCamera()
        if a.camera in ("foot", "foot_behind"):
            # beside the print in which the left foot stands or will stand next, moving over softly: the ankle and shank fill the picture
            camera.lookat[:] = (at[k_, 0] + (k // n) * (q[-1, 0] - q[0, 0]) + .02, .15, .36); camera.distance, camera.azimuth, camera.elevation, fovy = 3.2, (90 if a.camera == "foot" else 150) + 180, -3, 20
        else:
            target, camera.distance, azimuth, elevation, fovy = VIEWS[a.camera]; camera.lookat[:] = np.array(target) + (body, 0, 0); camera.azimuth, camera.elevation = azimuth + 180, -elevation
        model.vis.global_.fovy = fovy; renderer.update_scene(data, camera=camera); pictures.append(renderer.render().copy())
if a.sheet:
    w, h = a.size; sheet = Image.new("RGB", (a.sheet[0] * w, -(-count // a.sheet[0]) * h)); d = ImageDraw.Draw(sheet)
    for i, im in enumerate(pictures): x, y = i % a.sheet[0] * w, i // a.sheet[0] * h; sheet.paste(Image.fromarray(im), (x, y)); d.text((x + 8, y + 6), f"frame {picks[i]}", fill=(0, 0, 0), font_size=18)
    sheet.save(a.out)
else:
    with imageio.get_writer(a.out, fps=a.fps // a.slow, codec="libx264", quality=7, macro_block_size=4) as film:
        for im in pictures: film.append_data(im)
print(a.out, len(pictures), "pictures")
