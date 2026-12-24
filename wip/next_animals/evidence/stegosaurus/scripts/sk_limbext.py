"""Extent of the limb bones in level slices (left side, posed), against the limb slices of the flesh."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np
from sk_lib import E
from sk_flesh import HIND,FORE
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'].astype(float),z['f'],z['bone'],[str(q) for q in z['names']]
def pts(names):
    T=v[f[np.isin(b,[n.index(q) for q in names])]]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(0); k=g.choice(len(T),250000,p=a/a.sum()); u=g.random((250000,2)); s=np.sqrt(u[:,:1]); return (1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
for nm,names,LL,zs in (('HIND',['femur_L','shin_L','foot_L'],HIND,(1.5,1.45,1.38,1.3,1.2,1.1,1.02,.94,.86,.79,.72,.66,.6,.53,.46,.4,.33,.27,.22,.17,.12,.07,.03)),('FORE',['humerus_L','forearm_L','hand_L','scapula_L'],FORE,(1.1,1.0,.9,.84,.77,.72,.66,.6,.555,.5,.44,.38,.31,.25,.19,.15,.1,.05,.03))):
    Q=pts([q for q in names if not q.startswith('scap')]); A=np.array(LL)[::-1]
    print(nm); 
    for h in zs:
        q=Q[np.abs(Q[:,2]-h)<.008]
        if not len(q): continue
        c=[np.interp(h,A[:,2],A[:,j]) for j in (0,1,3,4)]
        print('z %.3f bone x %.3f..%.3f  |y| %.3f..%.3f  | flesh x %.3f..%.3f |y| %.3f..%.3f | cover rear %.0f front %.0f inner %.0f outer %.0f mm'%(h,q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),c[0]-c[2],c[0]+c[2],c[1]-c[3],c[1]+c[3],1000*(q[:,0].min()-c[0]+c[2]),1000*(c[0]+c[2]-q[:,0].max()),1000*(q[:,1].min()-c[1]+c[3]),1000*(c[1]+c[3]-q[:,1].max())))
