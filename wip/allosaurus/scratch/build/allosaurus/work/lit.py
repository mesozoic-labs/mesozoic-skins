"""python lit.py MESH.npz OUT.png VIEW WIDTHxHEIGHT height,direction ...: one view under several lights (direction 0 = from the head, 90 = from the left, 180 = from the tail)."""
import sys
from quick import *
import clay
from sculptkit import studio
from PIL import Image
made = {n: (*m, clay.COLORS[n]) for n, m in clay.load(sys.argv[1]).items()}
size = tuple(map(int, sys.argv[4].split("x"))); pics = []
for i, one in enumerate(sys.argv[5:]):
    height, way = map(float, one.split(","))
    light = tuple(studio.toward(height, way).to_track_quat("Z", "Y").to_euler())
    file = f"{sys.argv[2]}.{i}.png"
    studio.clay(file, made, [clay.VIEWS[sys.argv[3]]], size, 6, 1, (light, 3.2))
    pics.append(Image.open(file).convert("RGB")); Path(file).unlink()
rows = [pics[i:i + 2] for i in range(0, len(pics), 2)]
studio.page(rows).save(sys.argv[2])
