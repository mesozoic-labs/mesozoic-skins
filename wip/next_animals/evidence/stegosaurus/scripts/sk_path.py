"""Horizontal path of the backbone through the scan and the straightening transform (rigid move of each piece)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; import json
from scipy.interpolate import UnivariateSpline, PchipInterpolator
from sk_spine import SEQ
S=load(True); C,cr=S['C'],S['cr']
sp=json.load(open(OUT+'symplane.json')); n=np.array(sp['n']); p0=np.array(sp['p0'])
f=np.array([n[1],-n[0],0]); f/=np.linalg.norm(f)     # forward direction of the hip block, horizontal
pts=[]
for r,nm in SEQ:
    if r==0: continue
    P=C[cr==r]
    # split merged pieces along the local direction by k-means-like equal quantiles of the lower part
    z=P[:,2]; Q=P[z<np.quantile(z,0.45)]
    k=len(nm)
    if k==1: pts.append((Q.mean(0),r,nm[0]))
    else:
        d=np.linalg.svd((Q-Q.mean(0))[:,:2],full_matrices=False)[2][0]; d=d if d[0]>0 else -d
        s=(Q-Q.mean(0))[:,:2]@d; lo,hi=np.quantile(s,[.01,.99]); e=np.linspace(hi,lo,k+1)
        for j in range(k):
            m=(s<=e[j])&(s>=e[j+1]); pts.append((Q[m].mean(0),r,nm[j]))
hip=[(p0+f*d*1e-4,0,'HIP%+d'%d) for d in (350,150,-50,-200)]
X=[p for p in pts if p[0][0]>0.0 ]+hip+[p for p in pts if p[0][0]<=0.0]
if __name__=='__main__':
    for p,r,nm in X: print('%-9s rank %3d  x %.4f y %.4f z %.4f'%(nm,r,*p))
