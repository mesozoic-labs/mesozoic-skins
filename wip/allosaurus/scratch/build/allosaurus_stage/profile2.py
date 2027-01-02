"""profile2.py VIEW: what the trees cost, and how to make them cheaper."""
import sys, time, resource, bpy, numpy as np
from PIL import Image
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
c = s.cycles; c.use_adaptive_sampling, c.adaptive_threshold = True, 0.03
def shot(name, n=128):
    c.samples = n; a, t = cpu(), time.time(); studio.shoot(f"pics/p2_{name}.png".replace(" ", "_")); d = cpu() - a
    print(f"{name:26s} {d:6.1f} s of a core, {time.time() - t:5.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB", flush=True); return d
base = shot("one sample", 1)
def full(name):
    d = shot(name); print("   full picture", round((base + (1920 / W) ** 2 * (d - base)) / 120, 1), "minutes on two threads", flush=True)
full("base")
green = [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.split(".")[0] in ("cords", "fans")]
wood = [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.split(".")[0] in ("wood", "sprigs")]
trees = [o for o in s.collection.all_objects if o.type == "EMPTY" and o.instance_type == "COLLECTION"]
print(len(green), "sprays", len(wood), "wood", len(trees), "trees", flush=True)
for o in green: o.visible_diffuse = False
full("sprays not for diffuse")
for o in wood: o.visible_diffuse = False
full("no tree for diffuse")
far = [o for o in trees if np.hypot(*o.location[:2]) > 250]
for o in far: o.hide_render = True
print(len(far), "far")
full("and none far away")
