"""trees2.py VIEW VARIANT OUT: one picture of the upper half with other materials on the trees."""
import sys, time, resource, bpy, numpy as np
from sculptkit import studio
import stage
view, variant, out = sys.argv[1:4]
AIR = stage.AIR
def cheap(name, dark, light, size=0.3, rough=0.8, bump=0.0, stretch=(1, 1, 1), specular=0.25):
    material = bpy.data.materials.new(name); look = stage.Look(material); shader = look.tree.nodes["Principled BSDF"]
    place = look.vector("MULTIPLY", look.node("TexCoord")["Object"], stretch)
    color = look.mix(dark, light, look.smooth(look.noise(place, size, 3.0), 0.34, 0.66))
    if variant == "cheap":
        look.link(color, shader.inputs["Base Color"]); shader.inputs["Roughness"].default_value = rough; shader.inputs["Specular IOR Level"].default_value = specular
    else:
        look.tree.nodes.remove(shader)
        look.link(look.node("BsdfDiffuse", {"Color": color})[0], look.out.inputs["Surface"])
    return studio.hazy(material, *AIR)
if variant != "base": stage._color = cheap
bpy.ops.wm.read_factory_settings(use_empty=True)
W, H = 384, 216
s = studio.cycles((W, H), 128)
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS[view])
bed.modifiers["relief"].show_render = False
s.render.use_border = s.render.use_crop_to_border = True
s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0, 1, 0.55, 1
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
c = s.cycles; c.use_adaptive_sampling, c.adaptive_threshold = True, 0.03
a, t = cpu(), time.time(); studio.shoot(out); d = cpu() - a
print(f"{variant:10s} {d:6.1f} s of a core, {time.time() - t:5.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB", flush=True)
