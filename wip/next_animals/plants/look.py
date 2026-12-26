import sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/tmp/claude-0/s/175075497205/scratchpad/next/plants"]
import bpy, numpy as np
from sculptkit import studio, plants
import jurassic
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.threads_mode = "FIXED"; bpy.context.scene.render.threads = 2
rng = np.random.default_rng(3)
C = lambda n, d, l, s=0.35, r=0.5, b=0.0: studio.noisy_material(n, d, l, s, r, b)
green = [C("g0", (0.030, 0.058, 0.018), (0.095, 0.150, 0.045)), C("g1", (0.040, 0.062, 0.020), (0.140, 0.170, 0.055))]
cyc = [C("c0", (0.022, 0.044, 0.018), (0.070, 0.112, 0.040), 0.3, 0.38), C("c1", (0.030, 0.052, 0.018), (0.095, 0.130, 0.045), 0.3, 0.38)]
dark = [C("dark", (0.030, 0.022, 0.014), (0.085, 0.060, 0.036), 0.05, 0.8)]
wood = [C("wood", (0.060, 0.042, 0.028), (0.230, 0.165, 0.105), 0.06, 0.9)]
h = plants.several(rng, "horsetail", jurassic.horsetails, 3, (green, True), (dark, True))
c = plants.several(rng, "cycad", jurassic.cycad, 3, (wood, False), (cyc, False))
print([[len(m.vertices) for m in k] for k in h], [[len(m.vertices) for m in k] for k in c])
flat = lambda x, y: 0 * x
plants.strew(rng, flat, -1, h, np.array([(0.0, 1.1), (0.55, 1.6), (-0.4, 1.8), (0.9, 0.9), (0.2, 2.3), (-0.9, 1.2)]), (0.85, 1.1))
plants.strew(rng, flat, -1, c, np.array([(0.2, -1.0), (-1.7, -2.4), (1.4, -2.6)]), (0.9, 1.1))
soil = C("soil", (0.10, 0.075, 0.05), (0.22, 0.17, 0.11), 0.5, 0.95, 0.004)
studio.put(studio.shape("soil", 60 * np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]), [(0, 1, 2, 3)], soil), (0, 0, 0))
studio.daylight(47, 60, power=5.0, sky=0.09)
studio.cycles((880, 500), 10); bpy.context.scene.cycles.use_denoising = True
studio.camera("a", (0.0, 0.0, 0.5), 6.2, 12, 9, 50)
studio.shoot(sys.argv[1] + "_both.png")
studio.camera("b", (0.2, -1.0, 0.45), 3.0, 20, 14, 50); studio.shoot(sys.argv[1] + "_cycad.png")
studio.camera("c", (0.3, 1.4, 0.45), 2.8, 5, 8, 50); studio.shoot(sys.argv[1] + "_horsetails.png")
print(round(time.time() - t0), "s")
