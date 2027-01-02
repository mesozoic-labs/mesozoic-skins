"""trees_cost.py VIEW: what the trees cost: only the upper half of the picture, without relief and animal, so that it stays below 1.5 GB."""
import sys, time, resource, bpy, numpy as np
from sculptkit import studio
import stage
view = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
W, H = 384, 216
s = studio.cycles((W, H), 128)
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view])
bed.modifiers["relief"].show_render = False
s.render.use_border = s.render.use_crop_to_border = True
s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0, 1, 0.55, 1
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
c = s.cycles; c.use_adaptive_sampling, c.adaptive_threshold = True, 0.03
def shot(name, n=128):
    c.samples = n; a, t = cpu(), time.time(); studio.shoot(f"pics/t_{name}.png".replace(" ", "_")); d = cpu() - a
    print(f"{name:30s} {d:6.1f} s of a core, {time.time() - t:5.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB", flush=True); return d
green = [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.split(".")[0] in ("cords", "fans")]
wood = [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.split(".")[0] in ("wood", "sprigs")]
trees = [o for o in s.collection.all_objects if o.type == "EMPTY" and o.instance_type == "COLLECTION"]
far = [o for o in trees if np.hypot(*o.location[:2]) > 250]
print(len(green), "sprays", len(wood), "wood", len(trees), "trees", len(far), "far", [len(o.data.polygons) for o in green[:6]], [len(o.data.polygons) for o in wood[:8]], flush=True)
shot("one sample", 1); shot("base")
for o in green: o.visible_diffuse = False
shot("sprays not for diffuse")
for o in wood: o.visible_diffuse = False
shot("no tree for diffuse")
for o in far: o.hide_render = True
shot("and none far away")
for o in trees: o.hide_render = True
shot("none at all")
