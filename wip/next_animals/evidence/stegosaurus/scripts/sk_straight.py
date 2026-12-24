"""Straighten neck and tail sideways: every piece is moved rigidly (turned about the vertical by the local heading of the backbone path). Output: vertices in mm, animal axes, x=0 at the hip joints (set later), y=0 midline."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; import json
from scipy.interpolate import splprep,splev,UnivariateSpline
from sk_path import X as PATHPTS, n as NSYM, p0 as P0, f as FH, S, C, cr
V,F,vr,frk=S['V'],S['F'],S['vr'],S['fr']
q=[(p[:2]*1e4,nm) for p,r,nm in PATHPTS if r not in(8,17,0,15)]
q+= [ (C[cr==8].mean(0)[:2]*1e4,'CD3'),(C[cr==17].mean(0)[:2]*1e4,'CD8.5')]
hp=[((P0+FH*d*1e-4)[:2]*1e4,'HIP') for d in range(-250,151,50)]
allp=q+hp; A=np.array([a for a,_ in allp]); o=np.argsort(-A[:,0]); A=A[o]
# skull end: extend with skull axis: atlas/axis piece and skull centroid
sk=C[cr==11]*1e4; ax=C[cr==40]*1e4
A=np.vstack([sk[:,:2].mean(0),ax[:,:2].mean(0),A])
# order along the path: at the tail x is no longer monotonic enough, use nearest-neighbour ordering
def order(A):
    idx=[0]; left=set(range(1,len(A)))
    while left:
        a=A[idx[-1]]; j=min(left,key=lambda k:np.hypot(*(A[k]-a))); idx.append(j); left.remove(j)
    return A[idx]
A=order(A); d=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]
w=np.ones(len(A)); 
sx=UnivariateSpline(d,A[:,0],w=w,k=3,s=len(A)*4.0**2); sy=UnivariateSpline(d,A[:,1],w=w,k=3,s=len(A)*4.0**2)
t=np.linspace(-450,d[-1]+80,6000)
def ext(sp,t):
    lo,hi=0,d[-1]; y=sp(np.clip(t,lo,hi)); y=np.where(t<lo,sp(lo)+sp.derivative()(lo)*(t-lo),y); return np.where(t>hi,sp(hi)+sp.derivative()(hi)*(t-hi),y)
PX,PY=ext(sx,t),ext(sy,t); s=np.r_[0,np.cumsum(np.hypot(np.diff(PX),np.diff(PY)))]
hd=np.degrees(np.arctan2(-np.gradient(PY),-np.gradient(PX)))   # heading of 'forward' (toward the head)
from scipy.spatial import cKDTree
KT=cKDTree(np.c_[PX,PY])
def locate(xy): 
    k=KT.query(xy)[1]; return k
if __name__=='__main__':
    hipk=locate((P0[:2]*1e4)); print('path length',s[-1],'heading at the hips',hd[hipk],'from symmetry plane',np.degrees(np.arctan2(FH[1],FH[0])))
    for k in range(0,6000,400): print('s %.0f x %.0f y %.0f heading %.1f'%(s[hipk]-s[k],PX[k],PY[k],hd[k]))
    r=np.hypot(A[:,0]-PX[locate(A)],A[:,1]-PY[locate(A)]); print('max distance of vertebra points from the path %.1f mm, mean %.1f'%(r.max(),r.mean()))
