# own check of the joint centres: head of the thigh bone (ball), lower rollers, from the scan (1 unit = 10 m)
import numpy as np
from scipy.optimize import least_squares
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(B+'papers/maidment2015/u3d/mesh_welded.npz'); V=z['v'].astype(float)*10000; F=z['f']; L=z['lab'] if 'lab' in z else None
rows=np.load(B+'papers/maidment2015/u3d/comp_rows.npy',allow_pickle=True)
print(V.shape,F.shape,None if L is None else L.shape, rows[:3])
V=np.c_[-V[:,1],V[:,0],V[:,2]]
def pts(rank):
    lab=int(rows[rank][1]) if rows.ndim==2 else rows[rank][1]
    if len(L)==len(V): return V[L==lab]
    f=F[L==lab]; return V[np.unique(f)]
def axis(P):
    c=P.mean(0); u,s,vt=np.linalg.svd(P-c,full_matrices=False); a=vt[0]; a=a*np.sign(a[2]); return c,a,vt
def sphere(P):
    c0=P.mean(0); r0=60
    f=lambda q: np.linalg.norm(P-q[:3],axis=1)-q[3]
    r=least_squares(f,np.r_[c0,r0],loss='soft_l1',f_scale=3); return r.x[:3],r.x[3],np.sqrt(np.mean(f(r.x)**2))
for name,rank in (('thigh R',5),('thigh L',27)):
    P=pts(rank); c,a,vt=axis(P); t=(P-c)@a; print(name,len(P),'length along axis',np.ptp(t).round(1),'axis',a.round(3))
    top=P[t>t.max()-130]
    # inner side = towards the midline of the hip: use direction to the other thigh later; here take the part farthest along second axis
    b=vt[1]; w=(top-c)@b
    for sgn in (1,-1):
        H=top[(sgn*w)>np.quantile(sgn*w,.55)]
        C,r,e=sphere(H); print('  side',sgn,'n',len(H),'ball centre below the top',(t.max()-(C-c)@a).round(1),'radius',round(r,1),'rms',round(e,1),'offset across',((C-c)@b).round(1),'width',np.ptp(w).round(1))
