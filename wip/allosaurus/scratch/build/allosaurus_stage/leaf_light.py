"""strips.py VIEW NOISE,NOISE... [NAME=VALUE ...]: time of the full picture from two upright strips of it, a sixth of it all."""
import sys, time, resource, struct, bpy, numpy as np
from PIL import Image
from sculptkit import studio
import stage, animal_in
view = sys.argv[1]
from exr import read as exr
for a in sys.argv[3:]:
    k, v = a.split("=", 1); setattr(stage, k, eval(v))
bpy.ops.wm.read_factory_settings(use_empty=True)
LIGHT = True
W, H = 1920, 1080
s = studio.cycles((W, H), 128); c = s.cycles; c.use_adaptive_sampling = True
bed = stage.ground(); stage.light(); bed.modifiers["relief"].show_render = False; studio.camera("c", *stage.CAMERAS[view])
bpy.context.view_layer.cycles.pass_debug_sample_count = True
f = s.render.image_settings; f.media_type = "MULTI_LAYER_IMAGE"; f.file_format, f.exr_codec, f.color_depth = "OPEN_EXR_MULTILAYER", "NONE", "32"
s.render.use_file_extension = False; s.render.use_border = s.render.use_crop_to_border = True
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
STRIPS = {"left": (0.20, 0.26), "right": (0.60, 0.66)}
def shot(name, strip, n=128):
    s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = *STRIPS[strip], 0, 1
    path = f"pics/s_{name}_{strip}.exr".replace(" ", "_"); s.render.filepath = path
    c.samples = n; a, t = cpu(), time.time(); bpy.ops.render.render(write_still=True); d = cpu() - a
    m = exr(path); k = next(v for key, v in m.items() if "Sample Count" in key); k = k * n if k.max() <= 1 else k
    bands = [int(b.mean().round()) for b in np.array_split(k, 12)]
    print(f"{name:16s} {strip:6s} {d:6.1f} s of a core, {time.time() - t:5.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB, samples {k.mean():.0f}, from top to bottom {bands}", flush=True)
    return d
c.adaptive_threshold = float(sys.argv[2])
shot("warm", "right", 1)
for turn in range(2):
    shot("leaves shine", "right")
    cut = []
    for m in bpy.data.materials:
        tree = m.node_tree
        for l in list(tree.links) if tree else ():
            if l.from_node.type == "LIGHT_PATH" and l.from_socket.name == "Is Diffuse Ray": cut.append((tree, l.from_socket, l.to_socket)); l.to_socket.default_value = 0.0; tree.links.remove(l)
    shot("full light", "right")
    for tree, a, b in cut: tree.links.new(a, b)
