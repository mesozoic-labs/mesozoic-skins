"""Render fixed views of an Allosaurus model file into one sheet per set."""
import argparse, sys
import numpy as np
import mujoco
from PIL import Image, ImageDraw

# name: (lookat, distance, azimuth, elevation)   azimuth 90 = seen from the right side (camera at -y), 270/-90 = from the left (+y)
VIEWS = {
    "body": [
        ("left side", (-1.0, 0, 1.15), 7.6, -90, -2),
        ("three quarter front", (-.35, 0, 1.2), 6.6, -140, -9),
        ("top", (-1.0, 0, 1.2), 7.6, -90, -89.9),
        ("three quarter rear", (-.8, 0, 1.2), 6.6, -40, -10),
    ],
    "front": [
        ("front", (1.0, 0, 1.25), 4.6, 180, -2),
        ("rear", (-1.0, 0, 1.2), 5.2, 0, -4),
        ("below front", (.6, 0, 1.2), 3.6, -150, 18),
        ("high quarter", (.4, 0, 1.4), 5.0, -145, -32),
    ],
    "head": [
        ("head left", (2.50, 0, 2.10), 1.05, -90, 0),
        ("head front", (2.52, 0, 2.10), 1.05, 180, 0),
        ("head three quarter", (2.50, 0, 2.10), 1.05, -145, -8),
        ("head top", (2.50, 0, 2.10), 1.05, -90, -89.9),
    ],
    "face": [
        ("eye and crest", (2.42, .09, 2.17), .42, -100, 2),
        ("snout", (2.78, .03, 2.03), .42, -130, 4),
        ("head low quarter", (2.50, 0, 2.08), .95, -135, 22),
        ("head rear quarter", (2.42, 0, 2.12), 1.0, -50, -18),
    ],
    "arm": [
        ("arm outside", (1.20, .2, 1.18), 1.15, -90, 0),
        ("arm front", (1.20, .12, 1.10), 1.15, 180, 0),
        ("arm three quarter", (1.20, .2, 1.12), 1.15, -140, -5),
        ("hands from below", (1.24, .05, .90), .75, -150, 25),
    ],
    "hand": [
        ("left hand outside", (1.25, .17, .92), .55, -90, 0),
        ("left hand front", (1.25, .17, .92), .55, 180, 0),
        ("left hand inside", (1.25, .17, .92), .55, 90, 0),
        ("shoulder", (1.20, .2, 1.42), .85, -110, -5),
    ],
    "leg": [
        ("thigh and hip", (.05, .2, 1.45), 1.9, -90, 0),
        ("leg three quarter", (.05, .2, .95), 2.4, -140, -4),
        ("leg rear", (0, .1, .95), 2.4, 0, -2),
        ("hip from above", (0, .15, 1.6), 2.2, -100, -38),
    ],
    "foot": [
        ("foot outside", (.08, .2, .13), .95, -90, -6),
        ("foot front", (.08, .2, .13), .95, 180, -10),
        ("foot three quarter", (.08, .2, .12), .95, -140, -22),
        ("foot inside", (.08, .2, .13), .95, 60, -8),
    ],
}


def render(renderer, model, data, cam_spec, floor=True):
    name, look, dist, az, el = cam_spec
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = look
    cam.distance, cam.azimuth, cam.elevation = dist, az, el
    opt = mujoco.MjvOption()
    opt.geomgroup[0] = 1 if floor else 0
    renderer.update_scene(data, cam, opt)
    return renderer.render()


def sheet(images, names, cols=2):
    h, w = images[0].shape[:2]
    rows = (len(images) + cols - 1) // cols
    out = Image.new("RGB", (cols * w, rows * h), "white")
    draw = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(zip(images, names)):
        x, y = (i % cols) * w, (i // cols) * h
        out.paste(Image.fromarray(im), (x, y))
        draw.text((x + 8, y + 6), n, fill=(0, 0, 0))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--xml", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sets", nargs="*", default=list(VIEWS))
    p.add_argument("--size", nargs=2, type=int, default=(960, 720))
    p.add_argument("--znear", type=float, default=.002)
    a = p.parse_args()
    model = mujoco.MjModel.from_xml_path(a.xml)
    w, h = a.size
    model.vis.global_.offwidth, model.vis.global_.offheight = w, h
    model.vis.map.znear = a.znear
    model.vis.quality.offsamples = 8
    model.vis.quality.shadowsize = 8192
    model.vis.map.shadowclip = .6
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, 0)
    mujoco.mj_forward(model, data)
    with mujoco.Renderer(model, h, w) as r:
        for s in a.sets:
            ims = [render(r, model, data, v) for v in VIEWS[s]]
            sheet(ims, [v[0] for v in VIEWS[s]]).save(f"{a.out}_{s}.png")
            print(f"{a.out}_{s}.png")


if __name__ == "__main__":
    main()
