"""Mirror plane of the hip block (rank 0) by mirrored ICP."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from scipy.spatial import cKDTree; from scipy.optimize import least_squares; import json
S=load(True); P=S['C'][S['cr']==0]; rng=np.random.default_rng(0); Q=P[rng.choice(len(P),6000,replace=False)]; k=cKDTree(P)
o=P.mean(0)
def refl(p,Q):
    yaw,roll,d=p; n=np.array([np.sin(yaw)*np.cos(roll),np.cos(yaw)*np.cos(roll),np.sin(roll)]); return Q-2*((Q-o)@n-d)[:,None]*n,n
def cost(p): return k.query(refl(p,Q)[0])[0]*1e4
best=None
for y0 in np.radians([-10,-5,0,5,10]):
    for d0 in (-0.002,0,0.002):
        R=least_squares(cost,[y0,0,d0],loss='soft_l1',f_scale=15,x_scale=[.05,.05,.001],max_nfev=30)
        if best is None or R.cost<best.cost: best=R
p=best.x; n=refl(p,Q)[1]; d=cost(p)
print('yaw %.2f roll %.2f deg offset %.5f'%(np.degrees(p[0]),np.degrees(p[1]),p[2]),'normal',n,'point',o+n*p[2],'median mismatch mm',np.median(d),'p90',np.percentile(d,90))
json.dump(dict(n=n.tolist(),p0=(o+n*p[2]).tolist(),median_mm=float(np.median(d))),open(OUT+'symplane.json','w'))
