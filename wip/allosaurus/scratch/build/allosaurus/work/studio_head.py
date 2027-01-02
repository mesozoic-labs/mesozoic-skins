"""studio_head.py SKIN_FOLDER OUT.png VIEW... [--size 1400x950] [--samples 48] [--open DEGREES]: photographs of the painted part in plain studio light."""
import argparse, os, sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
from pathlib import Path
import bpy
import numpy as np
from PIL import Image
import figure
from sculptkit import studio
W = Path(__file__).parent
#: target (m), distance, azimuth, elevation, lens, direction and height of the sun against the camera
VIEWS = {
    "face": ((2.47, 0, 2.085), 2.35, 60, 6, 85, 30, 40), "side": ((2.43, 0, 2.07), 2.5, 86, 3, 85, -34, 42), "eye": ((2.41, 0.09, 2.15), 0.70, 70, 5, 85, 26, 42),
    "neck": ((2.12, 0, 1.98), 3.9, 74, 5, 85, -34, 38), "front": ((2.55, 0, 2.06), 2.3, 22, 3, 85, 38, 38), "right": ((2.47, 0, 2.085), 2.35, -60, 6, 85, -30, 40),
    "snout": ((2.74, 0.05, 2.02), 0.95, 58, 3, 85, 28, 40), "crest": ((2.42, 0.06, 2.20), 0.85, 66, 14, 85, -40, 36), "above": ((2.42, 0, 2.15), 2.3, 48, 42, 85, -50, 40),
    "low": ((2.45, 0, 2.02), 2.4, 60, -14, 85, 30, 40), "bite": ((2.55, 0, 2.00), 1.9, 52, -2, 85, 26, 38)}


def backdrop(gray):
    """The camera sees an even gray, while the animal is lit by the sky."""
    world = bpy.context.scene.world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    sky = nodes["Background"]
    plain, path, both = nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeLightPath"), nodes.new("ShaderNodeMixShader")
    plain.inputs[0].default_value = (*gray, 1)
    links.new(path.outputs["Is Camera Ray"], both.inputs[0])
    links.new(sky.outputs[0], both.inputs[1]); links.new(plain.outputs[0], both.inputs[2])
    links.new(both.outputs[0], nodes["World Output"].inputs[0])


a = argparse.ArgumentParser(); a.add_argument("folder", type=Path); a.add_argument("out"); a.add_argument("views", nargs="+"); a.add_argument("--size", default="1400x950")
a.add_argument("--samples", type=int, default=48); a.add_argument("--columns", type=int, default=2); a.add_argument("--open", type=float, default=0); a.add_argument("--sky", type=float, default=0.16); a.add_argument("--power", type=float, default=4.0)
a = a.parse_args()
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
form, painted = dict(np.load(os.environ.get("FORM", W.parent / "form/form.npz"))), dict(np.load(a.folder / "skin.npz"))
made = figure.objects(form, painted, a.folder / "textures")
if a.open:  # The jaw turns about its joint, without the skinning that the finished figure gets.
    from adult import head_frame, joint
    import mouth
    from sculptkit.field import rotation
    turned = mouth.opened_places if hasattr(mouth, "opened_places") else None
    pivot, rows = joint("jaw"), head_frame().rows
    for name, (thing, used) in made.items():
        jaw = painted["head_jaw"][np.unique(painted["head_f"])] if name == "head" else form.get(f"{name}_jaw")
        if jaw is None: continue
        share = jaw[:, None]
        v = np.empty(len(thing.data.vertices) * 3, np.float32); thing.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) * 1000.0
        angle = np.deg2rad(a.open) * share[:, 0]
        x, z = v[:, 0] - pivot[0], v[:, 2] - pivot[2]
        v[:, 0], v[:, 2] = pivot[0] + np.cos(angle) * x + np.sin(angle) * z, pivot[2] - np.sin(angle) * x + np.cos(angle) * z
        thing.data.vertices.foreach_set("co", (v / 1000).astype(np.float32).ravel()); thing.data.update()
print(f"{time.time() - t0:.0f} s figure", flush=True)
size, shots = tuple(int(k) for k in a.size.split("x")), []
studio.cycles(size, a.samples)
for k, name in enumerate(a.views):
    if name in VIEWS:
        target, far, azimuth, rise, lens, beside, high = VIEWS[name]
    else:  # x,y,z,distance,azimuth,elevation,lens,beside,high in meters and degrees
        n = [float(k) for k in name.split(",")]
        target, (far, azimuth, rise, lens, beside, high) = tuple(n[:3]), n[3:]
    for old in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(old)
    studio.daylight(high, azimuth + beside, a.power, a.sky, pale=0.35, width=6.0)
    backdrop((0.36, 0.37, 0.38))
    studio.camera(name, target, far, azimuth, rise, lens)
    path = Path(a.out).with_name(f"_{Path(a.out).stem}_{k}.png")
    studio.shoot(path, size, a.samples)
    shots.append(Image.open(path).convert("RGB")); path.unlink()
    print(f"{time.time() - t0:.0f} s {name}", flush=True)
rows = [shots[i:i + a.columns] for i in range(0, len(shots), a.columns)]
page = Image.new("RGB", (size[0] * max(len(r) for r in rows), size[1] * len(rows)))
for j, r in enumerate(rows):
    for i, s in enumerate(r): page.paste(s, (i * size[0], j * size[1]))
page.save(a.out)
