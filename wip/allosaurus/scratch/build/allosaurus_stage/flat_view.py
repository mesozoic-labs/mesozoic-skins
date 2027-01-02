"""flat_view.py OUT VIEW SIZE SAMPLES: a view without animal and relief, below 1.5 GB."""
import sys, time, resource, bpy
from sculptkit import studio
import stage
out, view, size, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
s = studio.cycles(tuple(int(k) for k in size.split("x")), n)
s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, 0.03
bed = stage.ground(); stage.light(); bed.modifiers["relief"].show_render = False
if view in stage.CAMERAS: studio.camera("c", *stage.CAMERAS[view])
else:
    at, rest = view.split(":"); studio.camera("c", tuple(float(k) for k in at.split(",")), *[float(k) for k in rest.split(",")])
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
a, t = cpu(), time.time(); studio.shoot(out); print(view, round(cpu() - a), "s of a core", round(time.time() - t), "s, peak", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2), "GB")
