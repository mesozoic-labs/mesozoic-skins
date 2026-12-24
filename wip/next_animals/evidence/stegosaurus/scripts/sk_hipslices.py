"""Upper face of the hip blade, right side (real bone) and left (replica): |y| against the highest and lowest z in slices of x."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np
from sk_lib import E
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'],z['f'],z['bone'],[str(q) for q in z['names']]
T=v[f[b==n.index('hip_block')]].astype(float); g=np.random.default_rng(0); a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); k=g.choice(len(T),400000,p=a/a.sum()); u=g.random((400000,2)); s=np.sqrt(u[:,:1]); Q=(1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
for side,nm in ((-1,'RIGHT (real)'),(1,'LEFT (replica)')):
    print(nm)
    for x in (-.28,-.2,-.1,0,.1,.2,.3,.35,.4,.45,.5,.52):
        m=(np.abs(Q[:,0]-x)<.012)&(np.sign(Q[:,1])==side); R=Q[m]; o=[]
        for y in np.arange(.05,.70,.05):
            q=R[np.abs(np.abs(R[:,1])-y)<.012]
            o.append('%.2f:%.3f/%.3f'%(y,q[:,2].max(),q[:,2].min()) if len(q) else '%.2f:  -  '%y)
        e=R[np.abs(R[:,1]).argmax()] if len(R) else [0,0,0]; print('x %.2f edge y %.3f z %.3f | '%(x,abs(e[1]),e[2])+' '.join(o))
