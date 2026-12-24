import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np, itertools
from gait import *
print('hind: S D hip ahead -> nan, knee min max, thigh min max')
for S,D,hip,ah in itertools.product((1.10,1.20,1.30),(.72,.75),(1.40,1.42,1.435),(.36,.40,.44)):
    p=dict(P,S=S,Dh=D,hip=hip,ahead_h=ah); c=check(p,60)['LH']
    if c[0]==0 and c[2]<=173: print(S,D,hip,ah,[round(float(x),1) for x in c])
print('fore')
for S,D,sh,ah in itertools.product((1.10,1.20,1.30),(.70,.73,.76),(.76,.78,.80,.82),(.32,.36,.40)):
    p=dict(P,S=S,Df=D,sh=sh,ahead_f=ah); c=check(p,60)['LF']
    if c[0]==0 and c[2]<=168: print(S,D,sh,ah,[round(float(x),1) for x in c])
