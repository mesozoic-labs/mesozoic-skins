"""Speed of the spike tips and room to the sides in a swing of the tail, recommended skeleton (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec, numpy as np
from axial import tail
L={**{i:2.5 for i in range(2,7)},**{i:4 for i in range(7,21)},**{i:5 for i in range(21,36)},**{i:4 for i in range(36,47)}}; U={**{i:1.5 for i in range(2,15)},**{i:.7 for i in range(15,47)}}
for f in(.7,1.):
    for Ts in(.6,1.,1.5):
        tt=np.linspace(0,Ts,121); P={k:np.array([tail(U,{i:f*v*np.cos(np.pi*q/Ts) for i,v in L.items()})[1][k] for q in tt]) for k in('L1','L2','R2')}
        print('share of the limit',f,'time',Ts,'s:',{k:'%.1f m/s, path %.1f m'%(np.linalg.norm(np.diff(p,axis=0),axis=1).max()/(tt[1]-tt[0]),np.linalg.norm(np.diff(p,axis=0),axis=1).sum()) for k,p in P.items()})
for f in(.35,.5,.7,1.):
    o,sp=tail(U,{i:f*v for i,v in L.items()}); q=np.array([o[i] for i in range(1,47)]); print(f,'x of the hindmost point %.2f'%q[:,0].min(),'widest y %.2f'%q[:,1].max(),'spike tips y',{k:round(float(v[1]),2) for k,v in sp.items()})
