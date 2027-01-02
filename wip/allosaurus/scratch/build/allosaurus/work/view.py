"""python view.py FORM.npz OUT.png x y z distance WxH columns az,el[,height,direction] ...: views of a finished mesh from anywhere; the light stands at a height and a direction if given."""
import sys
from quick import *
import clay
from sculptkit import studio
from PIL import Image
made = {n: (*m, clay.COLORS[n]) for n, m in clay.load(sys.argv[1]).items()}
x, y, z, far = map(float, sys.argv[3:7]); size = tuple(map(int, sys.argv[7].split("x"))); col = int(sys.argv[8]); pics = []
for i, one in enumerate(sys.argv[9:]):
    a = list(map(float, one.split(","))); az, el = a[:2]
    height, way = a[2:4] if len(a) > 2 else (max(46 + 2 * min(el, 0), -50), az - 50)
    file = f"{sys.argv[2]}.{i}.png"
    studio.clay(file, made, [((x, y, z), far, az, el, 92)], size, 8, 1, ((0, np.deg2rad(90 - height), np.deg2rad(way)), 2.7))
    pics.append(Image.open(file).convert("RGB")); Path(file).unlink()
studio.page([pics[i:i + col] for i in range(0, len(pics), col)]).save(sys.argv[2])
