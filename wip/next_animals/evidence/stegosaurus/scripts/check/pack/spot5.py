# spot check: hip height in the raw scan of the mount (1 unit = 10 m), spikes, skull length, plate 13
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, squareform
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(B+'papers/maidment2015/u3d/mesh_welded.npz'); V=z['v'].astype(float)*10000; F=z['f']; L=z['lab']; rows=np.load(B+'papers/maidment2015/u3d/comp_rows.npy',allow_pickle=True)
V=np.c_[-V[:,1],V[:,0],V[:,2]]
print('whole mount, z from %.0f to %.0f mm'%(V[:,2].min(),V[:,2].max()))
def pts(r): l=int(rows[r][1]); return V[L==l] if len(L)==len(V) else V[np.unique(F[L==l])]
def ball(P,c0,r0): return least_squares(lambda q: np.linalg.norm(P-q[:3],axis=1)-q[3],np.r_[c0,r0],loss='soft_l1',f_scale=3).x
for n,r in(('right thigh',5),('left thigh',27)):
    P=pts(r); mid=np.median(V[:,1]); t=P[P[:,2]>P[:,2].max()-130]; s=np.sign(P[:,1].mean()-mid); inner=t[np.argsort(s*t[:,1])[:int(len(t)*.45)]]; q=ball(inner,inner.mean(0),55); print(n,len(P),'top z %.0f, lowest z %.0f'%(P[:,2].max(),P[:,2].min()),'ball centre',q[:3].round(0),'radius %.0f'%q[3],'above the lowest bone of the mount %.0f'%(q[2]-V[:,2].min()))
# lowest bones: pieces that reach near the ground
low=sorted(((V[L==l][:,2].min(),l,(L==l).sum(),V[L==l].mean(0).round(0)) for l in np.unique(L) if (L==l).sum()>200 and V[L==l][:,2].min()<V[:,2].min()+60)) if len(L)==len(V) else []
for q in low[:12]: print(q)
