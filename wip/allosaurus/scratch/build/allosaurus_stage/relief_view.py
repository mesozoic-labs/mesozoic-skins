"""relief_view.py OUT SIZE SAMPLES VIEW...: views without the animal, relief as in the full picture."""
import sys, time, resource, bpy
from sculptkit import studio
import stage
out, size, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
W, H = (int(k) for k in size.split("x"))
s = studio.cycles((W, H), n)
s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, 0.03
bed = stage.ground(); stage.light(); bed.modifiers["relief"].adaptive_pixel_size *= W / 1920
print(len(bed.data.polygons), "faces near", len(bpy.data.objects["land"].data.polygons), "far", flush=True)
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
for k, view in enumerate(sys.argv[4:]):
    if view in stage.CAMERAS: studio.camera("c", *stage.CAMERAS[view])
    else:
        at, rest = view.split(":"); studio.camera("c", tuple(float(k) for k in at.split(",")), *[float(k) for k in rest.split(",")])
    a, t = cpu(), time.time(); studio.shoot(f"{out}.{k}.png"); print(view, round(cpu() - a), "s of a core", round(time.time() - t), "s, peak", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2), "GB", flush=True)
