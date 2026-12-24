# head of Sophie from the scan of the mounted skeleton (Maidment et al. 2015, S1 3D PDF, decoded by the bone researcher): put it into its own axes, draw it, measure openings
import sys, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from sk_common import load
from sk_render import render, grid
from PIL import Image
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/'
z=np.load('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/straight0.npz'); V,F,vr,fr=z['V'].astype(float),z['F'],z['vr'],z['fr']
S=load(True); C=S['C']; cr=S['cr']; P=C[cr==11]*1e4
print('mesh faces skull',(fr==11).sum(),'cloud points skull',len(P),'jaw',(cr==28).sum(), 'cloud box',P.min(0).round(),P.max(0).round(),'mesh box',V[vr==11].min(0).round(),V[vr==11].max(0).round())
Q=P[np.random.default_rng(1).choice(len(P),min(len(P),4000),False)]; o=Q.mean(0)
def nrm(a): t,p=a[:2]; return np.array([np.cos(p)*np.cos(t),np.cos(p)*np.sin(t),np.sin(p)])
T=cKDTree(P)
def cost(a):
    n=nrm(a); d=a[2]; M=Q-2*(((Q-o)@n)-d)[:,None]*n; r=T.query(M)[0]; return np.minimum(r,12).mean()
best=None
for t0 in np.radians([60,75,90,105,120]):
    r=minimize(cost,[t0,0,0],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-3,maxiter=160,initial_simplex=[[t0,0,0],[t0+.15,0,0],[t0,.15,0],[t0,0,8]]))
    if best is None or r.fun<best.fun: best=r
print('symmetry plane',np.degrees(best.x[:2]).round(1),best.x[2].round(1),'mean mirror gap %.2f mm'%best.fun)
n=nrm(best.x); n=n if n[1]>0 else -n; o2=o+n*best.x[2]
up=np.array([0,0,1.]); up-=n*(up@n); up/=np.linalg.norm(up); f=np.cross(n,up); f=f if f[0]>0 else -f
np.savez(W+'skull_frame.npz',o=o2,f=f,n=n,up=up)
R=np.stack([f,n,up]); PP=(P-o2)@R.T
print('head box in own axes (forward, left, up): min',PP.min(0).round(1),'max',PP.max(0).round(1),'size',np.ptp(PP,0).round(1))
np.save(W+'skull_cloud.npy',PP)
