import sys
from quick import *
from sculptkit import surface, studio
from sculptkit.field import Field
f = Field(1.0); body.add(f); say("core")
v, t2 = surface.carve(f, (-5000, -480, 900), (2920, 480, 2400), 16.0); say(len(t2))
h, ht = surface.carve(f, (1900, -200, 1700), (2920, 200, 2350), 5.0); say(len(ht))
C = (0.42, 0.36, 0.30)
studio.clay_page(sys.argv[1], {"hide": (v, t2, C)}, [((1400, 420), [((-1000, 0, 1650), 14000, 90, 2, 85)]), ((700, 520), [((900, 0, 1650), 8000, 40, 8, 80), ((0, 0, 1650), 9000, 0, 2, 200)])], samples=8)
studio.clay_page(sys.argv[2], {"hide": (h, ht, C)}, [((900, 620), [((2480, 0, 2020), 2300, 90, 2, 90), ((2480, 0, 2020), 2300, 40, 8, 90)]), ((900, 620), [((2480, 0, 2020), 2300, 5, 2, 90), ((2480, 0, 2020), 2300, 90, 80, 90)])], samples=8)
say("done")
