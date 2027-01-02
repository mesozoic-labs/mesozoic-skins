"""profile.py VIEW: what takes the time of the full picture. Small pictures whose ground is as fine as in the full one."""
import sys, time, resource, bpy
from sculptkit import studio
import stage, animal_in
view = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
animal_in.clay()
W, H = 384, 216
s = studio.cycles((W, H), 128)
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view])
relief = bed.modifiers["relief"]; relief.adaptive_pixel_size *= W / 1920
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
def shot(name, n=128):
    s.cycles.samples = n; a, t = cpu(), time.time(); studio.shoot(f"pics/profile_{name}.png".replace(" ", "_")); d = cpu() - a
    print(f"{name:22s} {d:6.1f} s of a core, {time.time() - t:5.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB", flush=True); return d
base = shot("one sample", 1)
def full(name):
    d = shot(name); print("   full picture", round((base + (1920 / W) ** 2 * (d - base)) / 120, 1), "minutes on two threads", flush=True)
c = s.cycles
c.adaptive_threshold = 0.02; full("noise 0.02")
c.adaptive_threshold = 0.03; full("noise 0.03")
c.adaptive_threshold = 0.02
keep = c.max_bounces, c.diffuse_bounces
c.max_bounces, c.diffuse_bounces = 4, 1; full("one diffuse bounce"); c.max_bounces, c.diffuse_bounces = keep
trees = [o for o in s.collection.all_objects if o.type == "EMPTY" and o.instance_type == "COLLECTION"]
print(len(trees), "trees")
for o in trees: o.hide_render = True
full("no trees")
for o in trees: o.hide_render = False
relief.show_render = False; full("no relief")
