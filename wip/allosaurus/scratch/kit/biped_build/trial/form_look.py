import sys
import numpy as np
from sculptkit import studio
FOLDER = sys.argv[1] if len(sys.argv) > 1 else "whole"
d = np.load(FOLDER + "/form.npz")
SKIN, HORN = (0.42, 0.36, 0.30), (0.10, 0.085, 0.07)
show = {"skin": (d["hide_v"], d["hide_f"], SKIN), "claws": (d["claws_v"], d["claws_f"], HORN)}
studio.clay_page(FOLDER + "/form.png", show, [((1900, 720), [((-1000, 0, 1150), 13500, -90, 3, 50)]),
    ((940, 760), [((600, 0, 1200), 6500, 0, 4, 50), ((700, 0, 1300), 6800, -50, 12, 50)]),
    ((625, 520), [((160, 190, 60), 1500, -60, 22, 60), ((160, 190, 120), 1500, 90, 6, 60), ((160, 190, 20), 1500, 60, -35, 60)]),
    ((625, 520), [((1400, 215, 960), 1300, 90, 4, 60), ((1400, 215, 960), 1300, -30, 10, 60), ((1420, 180, 900), 900, -100, 5, 60)])], samples=16)
