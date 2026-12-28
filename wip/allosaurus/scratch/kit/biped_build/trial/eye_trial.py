"""eye_trial.py OUT.png: the eye of the evidence (recommendation.face.eye) with eyes.Eye of the kit, on the rough head.

Prints how much of the ball can be seen, and shows the eye from the side, from the front and from behind.
"""
import sys
from pathlib import Path
import numpy as np

HERE, PICTURE = Path(__file__).parent, str(Path(sys.argv[1]).resolve())
sys.argv = ["form.py", str(HERE / "runs")]
exec(compile((HERE / "form.py").read_text().split("# 2. LEGS AND ARMS")[0], "form.py", "exec"))  # Trunk, neck and head as the field f.
from sculptkit import studio
from sculptkit.eyes import Eye

axes = rotation(pitch=-place["snout_down_deg"])
FRAME = Frame(here - ball @ axes, axes)
C = {"center": [162, 78, 251], "diameter": 55, "axis": [0.12, 0.99, -0.04], "opening": [38, 30], "slant": 0, "lid": 5}
# Three folds above and three below each eye: above or below, distance from the opening, from and to, half width, depth. Each side has its own.
FOLDS = {1: [[1, 4.5, -1.15, 1.05, 2.0, 2.2], [1, 9, -1.1, 0.8, 2.4, 1.5], [1, 14, -0.9, 0.6, 2.6, 1.0], [-1, 5, -1.15, 1.1, 2.0, 2.4], [-1, 10, -1.2, 0.9, 2.4, 1.8], [-1, 15, -0.8, 0.6, 2.8, 1.1]],
         -1: [[1, 4.8, -1.1, 1.1, 2.0, 2.3], [1, 10, -1.0, 0.7, 2.4, 1.4], [1, 14, -0.8, 0.7, 2.6, 0.9], [-1, 4.7, -1.2, 1.05, 2.0, 2.2], [-1, 10, -1.0, 1.0, 2.4, 1.9], [-1, 14, -1.05, 0.5, 2.8, 1.3]]}
eye, h = Eye(C), FRAME.on(f)
eye.lids(h)
for side in (1, -1):
    eye.folds(h, FOLDS[side], np.random.default_rng(21 + side), side)

near = FRAME([C["center"]])[0]
low, high = FRAME((50, 10, 150)), FRAME((280, 190, 350))
box = (np.minimum(low, high), np.maximum(low, high), 4.0)
v, t = mesh.carve(f, [box], lambda p: np.interp(np.linalg.norm(p - near, axis=1), (35, 60, 100), (1.6, 3.0, 6.0)), lambda p: np.full(len(p), 0.05), 0.8)
v2, t2, uv = parts.eyeball(near, eye.radius, FRAME.turn(eye.out), rings=30, around=56)
at = np.arange(-30, 30.1, 0.5)
a, b = np.meshgrid(at, at, indexing="ij")
free = (f(FRAME(eye.place(a, b, 0.3)).reshape(-1, 3)).reshape(a.shape) > 0) & (np.hypot(a, b) < 0.8 * eye.radius + 6)
say(f"{len(t):,} triangles round the eye, the ball shows {np.ptp(a[free]):.0f} x {np.ptp(b[free]):.0f} mm")
to = tuple(near.tolist())
show = {"skin": (v, t, (0.42, 0.36, 0.30)), "eye": (v2, t2, (0.05, 0.035, 0.02))}
studio.clay_page(PICTURE, show, [((760, 620), [(to, 230, 83, 0, 60), (to, 230, 45, 12, 60)]), ((760, 620), [(to, 230, 20, 5, 60), (to, 230, 120, -15, 60)])], samples=16)
