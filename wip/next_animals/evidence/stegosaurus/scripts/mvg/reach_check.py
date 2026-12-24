"""Numbers of p8 again with the refined vertebra centres (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec, numpy as np
from axial import tail
from poses import *
r=lambda v:[round(float(a),2) for a in v]
def T(t): return {int(k[2:]):v for k,v in tab(t).items()}
for nm,L in(('187',[(2,6,2.5),(7,20,4),(21,35,5),(36,46,4)]),('219',[(2,6,3),(7,20,5),(21,35,6),(36,46,4)]),('6 each',[(2,46,6)]),('5 each',[(2,46,5)]),('4 each',[(2,46,4)])):
    o,sp=tail({},T(L)); q=np.array([o[i] for i in range(1,47)]); print('side',nm,'sum',sum(T(L).values()),'tip',r(q[-1]),'hindmost x %.2f widest y %.2f'%(q[:,0].min(),q[:,1].max()))
for nm,U in(('0',[(2,46,0)]),('1',[(2,46,1)]),('2',[(2,46,2)]),('1.5 Cd2-19',[(2,19,1.5)]),('-2',[(2,46,-2)]),('-1.9',[(2,46,-1.9)])):
    o,sp=tail(T(U),{}); print('up',nm,'tip',r(o[46]),'spike z',sorted({round(float(v[2]),2) for v in sp.values()}))
for w,sk in((4,0),(6,15),(6,0),(7,0),(8.5,0)):
    X,p=pose(nleft={k:w for k in ALL},skull_left=sk); print('neck left',w,'skull',sk,'beak',r(p['beak']),'eye',r(p['eye']))
