"""crown.py VIEW X0,X1,Y0,Y1 SAMPLES: what a ray through the crowns costs, at the full size of the picture."""
import sys, time, resource, bpy, numpy as np
from sculptkit import studio
import stage
view, box, n = sys.argv[1], [float(k) for k in sys.argv[2].split(",")], int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
s = studio.cycles((1920, 1080), n); c = s.cycles
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view])
bed.modifiers["relief"].show_render = False
bed.hide_render = True
s.render.use_persistent_data = True
s.render.use_border = s.render.use_crop_to_border = True
s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = box
c.use_denoising = False; c.use_adaptive_sampling = False
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
def shot(n):
    c.samples = n; a = cpu(); studio.shoot("pics/crown.png"); return cpu() - a
shot(1); pixels = (box[1] - box[0]) * 1920 * (box[3] - box[2]) * 1080
def test(name):
    shot(1); sync = min(shot(1) for _ in range(2)); d = min(shot(n) for _ in range(3)) - sync
    print(f"{name:34s} {d / pixels / (n - 1) * 1e6:5.1f} microseconds of a core per sample, {d:5.1f} s, sync {sync:.1f}, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB", flush=True)
green = [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.split(".")[0] in ("cords", "fans")]
wood = [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.split(".")[0] in ("wood",)]
trees = [o for o in s.collection.all_objects if o.type == "EMPTY" and o.instance_type == "COLLECTION"]
def still(on):  # Leaves that only shine a little where light from them falls on others.
    for name in ("scale leaves", "yellow leaves"):
        m = bpy.data.materials[name]; look = stage.Look(m); out = look.out.inputs["Surface"]
        if on:
            was = out.links[0].from_socket; keep[name] = was
            glow = look.node("Emission", {"Color": (0.05, 0.06, 0.03, 1), "Strength": 1.0})[0]
            look.link(look.node("MixShader", {0: look.node("LightPath")["Is Diffuse Ray"], 1: was, 2: glow})[0], out)
        else: look.link(keep[name], out)
keep = {}
m = bpy.data.materials[0]; print([k for k in dir(m.cycles) if "sampling" in k], m.cycles.emission_sampling if hasattr(m.cycles, "emission_sampling") else getattr(m, "emission_sampling", "?"))
print("compact", c.debug_use_compact_bvh, "spatial", c.debug_use_spatial_splits, "light tree", c.use_light_tree)
test("base")
for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"
test("haze is no lamp")
c.debug_use_compact_bvh = False; test("and BVH not compact")
c.debug_use_spatial_splits = True; test("and spatial splits")
c.debug_use_compact_bvh = True; c.debug_use_spatial_splits = False
still(True); test("haze no lamp, leaves shine")
