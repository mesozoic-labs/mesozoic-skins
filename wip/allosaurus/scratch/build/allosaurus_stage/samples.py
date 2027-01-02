"""samples.py OUT.png VIEW NOISE [NAME=VALUE ...]: where the samples of a picture go."""
import sys, time, resource, struct, bpy, numpy as np
from PIL import Image
from sculptkit import studio
import stage, animal_in
out, view, noise = sys.argv[1], sys.argv[2], float(sys.argv[3])
from exr import read as exr
bpy.ops.wm.read_factory_settings(use_empty=True)
animal_in.clay()
W, H = 384, 216
s = studio.cycles((W, H), 128)
s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, noise
for a in sys.argv[4:]:
    k, v = a.split("=", 1); setattr(stage, k, eval(v))
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view])
bed.modifiers["relief"].adaptive_pixel_size *= W / 1920
bpy.context.view_layer.cycles.pass_debug_sample_count = True
f = s.render.image_settings
if hasattr(f, "media_type"): f.media_type = "MULTI_LAYER_IMAGE"
f.file_format, f.exr_codec, f.color_depth = "OPEN_EXR_MULTILAYER", "NONE", "32"
s.render.filepath = out.replace(".png", ".exr"); s.render.use_file_extension = False
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
a = cpu(); bpy.ops.render.render(write_still=True); print(round(cpu() - a), "s of a core", flush=True)
m = exr(s.render.filepath); print(list(m))
n = next(v for k, v in m.items() if "Sample Count" in k); n = n / n.max() * 128 if n.max() <= 1 else n
print("mean", n.mean().round(1), "max", n.max(), "min", n.min())
for name, x0, x1, y0, y1 in (("sky", .3, .9, 0, .05), ("trees", .55, .85, .05, .3), ("bank", .02, .2, .4, .5), ("sand far", .55, .95, .53, .6), ("sand near", .05, .35, .65, .72), ("crust", .02, .15, .75, .85), ("mud", .2, .3, .86, .9), ("pool", .6, .95, .82, .98), ("flank", .4, .5, .35, .45)):
    print(f"{name:10s}", n[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].mean().round(1))
Image.fromarray((n / n.max() * 255).astype(np.uint8)).resize((W * 3, H * 3), Image.NEAREST).save(out)
