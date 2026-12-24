"""Second, smoother centre line: one centre per vertebral body (middle of its left/right and top/bottom extents), then a smoothing spline (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_unroll import *
from scipy.interpolate import UnivariateSpline
z=np.load(M.OUT+'column_curve.npz'); s,p=z['s'],z['p']
v=json.load(open(M.OUT+'vertebrae.json'))
def extents(q): return np.percentile(q,2,axis=0),np.percentile(q,98,axis=0)
C=np.array([(np.array(a['front'])+np.array(a['rear']))/2 for a in v]); nm=[a['name'] for a in v]
drop={'D6','D5','D7'}            # ribs fused in the scan disturb these three
for it in range(5):
    keep=np.array([n not in drop for n in nm]); K=C[keep]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]
    sm=(0.006**2)*len(d)
    f=[UnivariateSpline(d,K[:,k],k=3,s=sm) for k in range(3)]
    x=np.arange(0,d[-1],0.005); q=np.stack([g(x) for g in f],1)
    a0=q[0]-q[6]; a0/=np.linalg.norm(a0); a1=q[-1]-q[-7]; a1/=np.linalg.norm(a1); n=60
    q=np.r_[q[0]+a0*0.005*np.arange(n,0,-1)[:,None],q,q[-1]+a1*0.005*np.arange(1,n+1)[:,None]]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; p=q; t,u,l=frame(s,p)
    # new centres measured in the straightened frame
    new=[]
    for a,c in zip(v,C):
        r=a['rank']; P=A[R==r]; S,W,V=project(P,s,p,t,u,l); sc=project(c[None],s,p,t,u,l)[0][0]; L=max(a['length'],0.02)
        if r==15: L=0.10
        m=(np.abs(S-sc)<0.5*L)&(np.abs(W)<0.06)&(V<0.045)&(V>-0.075)
        if m.sum()<30: new.append(c); continue
        lo,hi=extents(np.stack([W[m],V[m]],1)); w0=(lo[0]+hi[0])/2
        # body bottom + half body height (table 1: ~0.095 trunk, 0.045 neck front)
        hh=np.interp(sc,[0.5,1.2,1.6,2.9,3.6,4.8,5.6,6.0],[0.0225,0.024,0.040,0.048,0.045,0.036,0.022,0.010]); v0=np.percentile(V[m],2)+hh
        P0=np.array([np.interp(sc,s,p[:,i]) for i in range(3)]); k=np.clip(np.searchsorted(s,sc),0,len(s)-1); new.append(P0+l[k]*w0+u[k]*v0)
    C=np.array(new)
np.savez(M.OUT+'column_curve2.npz',s=s,p=p)
dev=np.linalg.norm(np.stack(project(C,s,p,t,u,l)[1:],1),axis=1)
print('largest distance of a body centre from the line (mm):',[(n,round(1000*x)) for n,x in zip(nm,dev) if x>0.012])
kap=np.linalg.norm(np.gradient(t,s,axis=0),axis=1); print('bend deg per 0.1 m along s:',[(round(s[i],1),round(np.degrees(kap[i])*0.1,1)) for i in range(40,len(s),20)])
