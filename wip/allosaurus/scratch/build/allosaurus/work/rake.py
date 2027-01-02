"""python rake.py MESH.npz OUT.png [height direction] ...: the whole animal from 8 m with a light that rakes along the flank."""
import sys
from quick import *
import clay
from sculptkit import studio
from PIL import Image
made = {n: (*m, clay.COLORS["hide"] if n == "hide" else clay.COLORS[n]) for n, m in clay.load(sys.argv[1]).items()}
lights = [tuple(map(float, a.split(","))) for a in sys.argv[3:]] or [(38, 8)]
pics = []
for i, (height, way) in enumerate(lights):
    light = tuple(studio.toward(height, way).to_track_quat("Z", "Y").to_euler())
    one = f"{sys.argv[2]}.{i}.png"
    studio.clay(one, made, [((-1030, 0, 1130), 8000 if len(lights) == 1 else 8000, 90, 3, 33.5)], (1800, 660), 12, 1, (light, 3.4))
    pics.append([Image.open(one).convert("RGB")])
studio.page(pics).save(sys.argv[2])
for i in range(len(lights)): Path(f"{sys.argv[2]}.{i}.png").unlink()
say("raked")
