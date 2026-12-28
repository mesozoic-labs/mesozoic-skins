"""Side, top and front pictures of the anatomical Allosaurus at home, without perspective, with a scale and the joints.

    MUJOCO_GL=egl python render_views.py [--xml MODEL.xml] [--prefix model_] [--collision]

One pixel is the same length everywhere in a picture, so distances can be read off the grid (one line per 0.5 m).
Circles are joint centers (the simulated skeleton), squares are the origins of the welded neck and head bodies.
"""

import argparse
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

XML = Path(
    "/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis/anatomical/assets/"
    "allosaurus_fragilis_anatomical.xml"
)
VIEWS = {
    # name: (azimuth, elevation, look-at, height of the picture in m, width/height, horizontal axis, vertical axis)
    "side": (90.0, 0.0, (-0.763, 0.0, 1.40), 3.2, 2.45, (0, 1), (2, 1)),
    "top": (90.0, -90.0, (-0.763, 0.0, 1.40), 1.6, 4.9, (0, 1), (1, 1)),
    "front": (180.0, 0.0, (0.0, 0.0, 1.40), 3.2, 0.62, (1, 1), (2, 1)),
}
JOINTS = ["hip_pitch", "knee", "ankle", "mtp"]


def render(m, d, view, px, collision, skin=True):
    az, el, look, height, ratio, _, _ = VIEWS[view]
    w = int(px * ratio) // 2 * 2
    m.vis.global_.orthographic = 1
    m.vis.global_.fovy = height
    m.vis.global_.offwidth, m.vis.global_.offheight = max(w, 640), max(px, 480)
    r = mujoco.Renderer(m, px, w)
    cam = mujoco.MjvCamera()
    cam.azimuth, cam.elevation, cam.distance = az, el, 12.0
    cam.lookat[:] = look
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = [1, 1, 1, 0, 0, 0]
    if collision:
        opt.geomgroup[3] = 1
        opt.flags[mujoco.mjtVisFlag.mjVIS_TRANSPARENT] = 1
    opt.sitegroup[:] = 0
    opt.flags[mujoco.mjtVisFlag.mjVIS_SKIN] = int(skin)
    r.update_scene(d, camera=cam, scene_option=opt)
    img = r.render().copy()
    r.close()
    return Image.fromarray(img)


def overlay(img, m, d, view):
    az, el, look, height, ratio, (h, hs), (v, vs) = VIEWS[view]
    s = 2
    img = img.resize((img.width * s, img.height * s), Image.LANCZOS)
    W, H = img.size
    k = H / height
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11 * s) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf").exists() else ImageFont.load_default(11 * s)
    dr = ImageDraw.Draw(img, "RGBA")

    def to(p):
        return W / 2 + hs * (p[h] - look[h]) * k, H / 2 - vs * (p[v] - look[v]) * k

    lo, hi = look[h] - W / 2 / k, look[h] + W / 2 / k
    for x in np.arange(np.ceil(lo * 2) / 2, hi, 0.5):
        q = [0, 0, 0]
        q[h], q[v] = x, look[v]
        u = to(q)[0]
        dr.line((u, 0, u, H), fill=(255, 255, 255, 110 if x % 1 else 190), width=s)
        dr.text((u + 3 * s, H - 15 * s), f"{x:.1f}", fill=(20, 20, 20, 255), font=font)
    lo, hi = look[v] - H / 2 / k, look[v] + H / 2 / k
    for z in np.arange(np.ceil(lo * 2) / 2, hi, 0.5):
        q = [0, 0, 0]
        q[h], q[v] = look[h], z
        u = to(q)[1]
        dr.line((0, u, W, u), fill=(255, 255, 255, 110 if z % 1 else 190), width=s)
        dr.text((3 * s, u - 14 * s), f"{z:.1f}", fill=(20, 20, 20, 255), font=font)
    for side, color in (("l", (220, 30, 30, 255)), ("r", (30, 60, 220, 255))):
        if view == "side" and side == "r":
            continue
        p = [to(d.xanchor[m.joint(f"{side}_{j}").id]) for j in JOINTS] + [to(d.site(f"{side}_toe_d3").xpos)]
        dr.line(sum(([a, b] for a, b in p), []), fill=color, width=2 * s)
        for a, b in p[:4]:
            dr.ellipse((a - 4 * s, b - 4 * s, a + 4 * s, b + 4 * s), outline=color, fill=(255, 255, 255, 255), width=2 * s)
    for n in ("tail_base_yaw", "tail_distal_yaw"):
        a, b = to(d.xanchor[m.joint(n).id])
        dr.ellipse((a - 4 * s, b - 4 * s, a + 4 * s, b + 4 * s), outline=(240, 140, 0, 255), fill=(255, 255, 255, 255), width=2 * s)
    for n in ("neck", "head"):
        a, b = to(d.body(n).xpos)
        dr.rectangle((a - 4 * s, b - 4 * s, a + 4 * s, b + 4 * s), outline=(0, 130, 60, 255), fill=(255, 255, 255, 255), width=2 * s)
    a, b = to(d.subtree_com[m.body("pelvis").id])
    dr.line((a - 7 * s, b, a + 7 * s, b), fill=(0, 0, 0, 255), width=2 * s)
    dr.line((a, b - 7 * s, a, b + 7 * s), fill=(0, 0, 0, 255), width=2 * s)
    return img.resize((W // s, H // s), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml", type=Path, default=XML)
    ap.add_argument("--prefix", default="model_")
    ap.add_argument("--pixels", type=int, default=720)
    args = ap.parse_args()
    here = Path(__file__).resolve().parent
    m = mujoco.MjModel.from_xml_path(str(args.xml))
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, m.key("home").id)
    mujoco.mj_forward(m, d)
    for view in VIEWS:
        px = args.pixels if view != "top" else args.pixels // 2
        plain = render(m, d, view, px, False)
        plain.save(here / f"{args.prefix}{view}.png")
        overlay(plain, m, d, view).save(here / f"{args.prefix}{view}_joints.png")
        overlay(render(m, d, view, px, True), m, d, view).save(here / f"{args.prefix}{view}_contact_shapes.png")
        print(view, plain.size)


if __name__ == "__main__":
    main()
