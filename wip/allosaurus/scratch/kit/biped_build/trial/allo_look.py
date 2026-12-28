"""Pictures of the walk with the skeleton of the evidence. allo_look.py NAME (Python with matplotlib)"""
import os
os.environ.setdefault("MUJOCO_GL", "egl")
import sys
import json
import look
import mujoco, numpy as np
from PIL import Image, ImageDraw

def solid(folder):
    spec = mujoco.MjSpec.from_file(str(folder / "stick.xml"))
    model = mujoco.MjModel.from_xml_path(str(folder / "stick.xml")); d = mujoco.MjData(model); mujoco.mj_kinematics(model, d)
    at = {model.body(i).name: d.xpos[i].copy() for i in range(1, model.nbody)}
    kinds = mujoco.mjtGeom
    shape = json.loads((folder / "geometry.json").read_text())
    def rod(name, a, b, radius, color):
        spec.body(name).add_geom(type=kinds.mjGEOM_CAPSULE, fromto=[*(a - at[name]), *(b - at[name])], size=[radius, 0, 0], rgba=color, contype=0, conaffinity=0)
    def egg(name, center, size, color, quat=(1, 0, 0, 0)):
        spec.body(name).add_geom(type=kinds.mjGEOM_ELLIPSOID, pos=center - at[name], size=size, rgba=color, quat=quat, contype=0, conaffinity=0)
    flesh, blue, orange = (0.62, 0.60, 0.52, 1), (0.145, 0.49, 0.88, 1), (0.957, 0.447, 0.188, 1)
    # The trunk and the tail from the sections of the evidence.
    rows, tails = shape["stations"], shape["tail"]
    for (x, top, bottom, w), q in zip(rows, rows[1:]):
        z, h = (top + bottom) / 2, (top - bottom) / 2
        owner = "trunk"
        for n in tails:
            if x < at[n][0]: owner = n
        egg(owner, np.array((x, 0, z)), (max(0.09, 0.8 * (x - q[0])), w, h), flesh)
    names = [*shape["neck"], "skull"]
    for i, (a, b) in enumerate(zip(names, names[1:])):
        rod(a, at[a] - (0, 0, 0.04), at[b] - (0, 0, 0.04), 0.15 - 0.012 * i, flesh)
    tip = np.array(shape["snout"])
    egg("skull", at["skull"] + (0.18, 0, -0.03), (0.24, 0.11, 0.15), flesh); rod("skull", at["skull"] + (0.25, 0, -0.05), tip - (0.08, 0, 0.06), 0.075, flesh)
    leg, ends = ({k: np.array(v) for k, v in shape[part].items()} for part in ("leg", "ends"))
    for side, way, color in (("left", 1, blue), ("right", -1, orange)):
        flip = np.array((1, way, 1))
        for a, b, r in (("thigh", "shin", 0.12), ("shin", "foot", 0.075), ("foot", "toe_3", 0.055)):
            rod(f"{side}_{a}", at[f"{side}_{a}"], at[f"{side}_{b}"], r, color)
        egg(f"{side}_foot", np.array((0.012, 0.20, 0.03)) * flip, (0.068, 0.062, 0.03), color)  # The pad of the heel.
        for toe in "324":
            a, b, c = (leg[f"toe_{toe}"] * flip, leg[f"tip_{toe}"] * flip, ends[toe] * flip)
            rod(f"{side}_toe_{toe}", a, b, 0.030, color)
            claw = b + 0.62 * (c - b)
            rod(f"{side}_tip_{toe}", b, claw + (0, 0, 0.006), 0.026, color); rod(f"{side}_tip_{toe}", claw, c + (0, 0, 0.004), 0.009, (0.1, 0.09, 0.08, 1))
    return spec.compile()

look.solid = solid
if __name__ == "__main__":
    folder = look.HERE / sys.argv[1]
    model, z = solid(folder), np.load(folder / "walk.npz")
    q = z["qpos"]
    frames = [int(x) for x in np.linspace(0, 48, 8, endpoint=False)]
    look.pictures(folder, model, q, frames, "eight.png")
    # The left foot over the end of one step and the swing, from its outer side.
    height, width = 300, 400
    model.vis.global_.offwidth, model.vis.global_.offheight = width, height
    data, renderer = mujoco.MjData(model), mujoco.Renderer(model, height, width)
    for g in range(model.ngeom):
        if model.body(model.geom_bodyid[g]).name.startswith("right"): model.geom_rgba[g, 3] = 0.12
    sheet = Image.new("RGB", (6 * width, 4 * height))
    for k, i in enumerate(range(48, 96, 2)):
        data.qpos[:] = q[i]; mujoco.mj_forward(model, data)
        cam = mujoco.MjvCamera(); root = data.xpos[model.body("left_toe_3").id]
        cam.lookat[:] = root[0] + 0.08, root[1], 0.20
        cam.distance, cam.azimuth, cam.elevation = 1.25, -70, -6
        renderer.update_scene(data, cam)
        image = Image.fromarray(renderer.render()); ImageDraw.Draw(image).text((8, 8), f"frame {i}", fill=(20, 20, 20))
        sheet.paste(image, ((k % 6) * width, (k // 6) * height))
    sheet.save(folder / "foot.png")
    try:
        look.plots(folder, z, None)
    except Exception as e:
        print("plots:", repr(e))
    print("written")
