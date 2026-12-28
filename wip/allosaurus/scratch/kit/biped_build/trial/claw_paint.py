"""The thumb claw and a toe claw, painted by fibers.Horn through Claw.cone(), and the skin beside them."""
import os, sys, time
import bpy
import numpy as np
from sculptkit import atlas, fibers, studio, surface
from sculptkit.claws import Claw
from sculptkit.pattern import mix
from sculptkit.surface import step

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
ROOT, MIDDLE, END = (np.array(c) for c in ((0.35, 0.29, 0.24), (0.17, 0.145, 0.125), (0.40, 0.35, 0.29)))
def horn(t):
    return mix(mix(ROOT, MIDDLE, step(t, 0.05, 0.4)), END, step(t, 0.72, 1.0))
CLAWS = {
    "thumb": (Claw((0, 0, 0), (86, 0, -70), (0, 0, 1), 231, 150, 50, 26, 0.03), 26, 0.26),
    "toe": (Claw((0, 0, 0), (60, 0, -22), (0, 0, 1), 98, 62, 38, 42, 0.10, keel=0.12), 18, 0.16),
}
bpy.ops.wm.read_factory_settings(use_empty=True)
studio.cycles((900, 640), 32)
studio.daylight(height=40, direction=60)
for i, (name, (claw, edge, size)) in enumerate(CLAWS.items()):
    v, f, _ = claw.mesh(48, 36)
    cone = claw.cone()
    at, ahead, up, wide = cone.find(v)
    carry = {"piece": 0 * at, "side": 0 * at + 1, "along": at - edge, "left": cone.at[-1] - at, "wide": wide}
    long = np.maximum(np.hypot(ahead, up), 1e-6)
    carry |= {"ahead": ahead / long, "up": up / long}
    label = ((v[f].mean(1) - claw.middle(np.clip(at[f].mean(1) / cone.at[-1], 0, 1))) @ claw.side > 0).astype(int)
    start = time.time()
    uv = atlas.unwrap(v / 1000, f, atlas.straighten(f, label, len(v), rounds=6), density=None, margin=0.006, least=0.3)
    painter = fibers.Horn((fibers.Piece(horn, size=size),), lambda p: p, polish=MIDDLE * 0.9, shade=np.array((0.2, 0.16, 0.13)), dust=np.array((0.55, 0.45, 0.36)))
    images = atlas.bake(v, f, uv, 1024, painter, surface.normals(v, f), carry=carry, depth=0.5)
    print(name, {k: (x.shape, round(float(x.min()), 3), round(float(x.max()), 3)) for k, x in images.items()}, f"{time.time() - start:.1f} s", flush=True)

    from PIL import Image
    Image.fromarray((255 * np.clip(images["color"], 0, 1)).astype(np.uint8)).save(f"{OUT}/{name}_color.png")
    r = images["relief"]; low, high = r.min(), r.max()
    Image.fromarray((255 * (r - low) / (high - low)).astype(np.uint8)).save(f"{OUT}/{name}_relief.png")
    material = studio.skin_material(name, bpy.data.images.load(f"{OUT}/{name}_color.png"), bpy.data.images.load(f"{OUT}/{name}_relief.png"), (high - low) / 1000, rough=(0.55, 0.35), flesh=0.0)
    obj = atlas.make_mesh(name, (v + (0, 0, -140 * i)) / 1000, f, uv=uv)
    obj.data.materials.append(material)
studio.camera("look", (0.075, 0, -0.085), 1.05, -65, 14, 70)
studio.shoot(f"{OUT}/painted.png")
