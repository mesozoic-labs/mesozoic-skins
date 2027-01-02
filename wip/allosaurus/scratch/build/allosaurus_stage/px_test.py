"""px_test.py OUT PX VIEW [BOX]: how fine the relief is, and what it takes, at the full size."""
import sys, time, resource, bpy
from sculptkit import studio
import stage, animal_in
out, px, view = sys.argv[1], float(sys.argv[2]), sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
animal_in.clay()
s = studio.cycles((1920, 1080), 32); s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, 0.03
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view]); bed.modifiers["relief"].adaptive_pixel_size = px
if len(sys.argv) > 4:
    box = [float(k) for k in sys.argv[4].split(",")]
    s.render.use_border = s.render.use_crop_to_border = True
    s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = box
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
a, t = cpu(), time.time(); studio.shoot(out); print(view, px, "px", round(cpu() - a), "s of a core", round(time.time() - t), "s, peak", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2), "GB", flush=True)
