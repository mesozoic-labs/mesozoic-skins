"""budget.py OUT.png VIEW [PARTS]: how long the picture of 1920x1080 with 128 samples takes, from one of 640x360 whose ground is as fine."""
import sys, time, resource, bpy
from sculptkit import studio
import stage, animal_in
out, view = sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
animal_in.clay()
s = studio.cycles((640, 360), 128)
print("adaptive", s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold, flush=True)
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view])
bed.modifiers["relief"].adaptive_pixel_size *= 640 / 1920
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
def shot(n, path):
    s.cycles.samples = n; a, t = cpu(), time.time(); studio.shoot(path); print(n, "samples", round(cpu() - a), "s of a core", round(time.time() - t), "s, peak", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2), "GB", flush=True); return cpu() - a
a = shot(1, out + ".one.png"); b = shot(128, out)
print(view, "full picture:", round((a + 9 * (b - a)) / 2 / 60, 1), "minutes on two threads")
