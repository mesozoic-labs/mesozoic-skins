import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r0,o=load(); K=Skin(r0,o,'outline')
for nm in ('standing_bones_sophie.npz','standing_bones_checked.npz'):
    z=np.load(B+nm); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]; P=v[np.unique(f[b==names.index('scapula_L')])]
    for x in (1.2,1.25,1.3,1.35,1.4,1.45,1.5,1.55): 
        q=P[(abs(P[:,0]-x)<.025)&(P[:,2]<1.0)]; 
        if len(q): d,t,bb,w=K.body_out(q); print(nm[15:22],x,'y %.3f..%.3f z %.3f..%.3f'%(q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()),'worst outside %.0f'%(1000*d.max()),'body bottom %.3f'%bb[0])
