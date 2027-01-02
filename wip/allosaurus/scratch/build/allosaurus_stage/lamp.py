"""Is the haze sampled as a lamp? The same picture with and without must be equal if not."""
import bpy, numpy as np, time
from PIL import Image
from sculptkit import studio
import stage
bpy.ops.wm.read_factory_settings(use_empty=True)
s = studio.cycles((480, 270), 8); s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False
bed = stage.ground(); stage.light(); studio.camera("c", *stage.CAMERAS["camera_whole"]); bed.modifiers["relief"].show_render = False
ims = []
for how in ("AUTO", "NONE"):
    for m in bpy.data.materials: m.cycles.emission_sampling = how
    t = time.time(); studio.shoot(f"pics/lamp_{how}.png"); ims.append(np.asarray(Image.open(f"pics/lamp_{how}.png").convert("RGB")).astype(int)); print(how, round(time.time() - t, 1))
print("largest difference", np.abs(ims[0] - ims[1]).max(), "share of pixels that differ", (np.abs(ims[0] - ims[1]).max(2) > 0).mean())
a = ims[0][150:170]; b = ims[1][150:170]; print("noise", np.abs(np.diff(a, axis=1)).mean(), np.abs(np.diff(b, axis=1)).mean())
