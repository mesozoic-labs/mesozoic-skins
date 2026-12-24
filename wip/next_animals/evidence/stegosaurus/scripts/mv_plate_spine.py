"""Which neural spine tip is nearest to the middle of each plate's base in the scan's mount (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_unroll import *
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']; t,u,l=frame(s,p)
v=json.load(open(M.OUT+'vertebrae.json'))
# neural spine tip of every vertebra: highest point (v) of its component within its own s range +- 8 cm toward the rear
tips=[]
for a in v:
    q=A[R==a['rank']]; S,W,V=project(q,s,p,t,u,l); m=(S>a['s0']-0.03)&(S<a['s1']+(0.14 if a['name'].startswith('Cd') else 0.05))
    if a['rank'] in (40,35,3,8,17,33,54,25,74,129,204): m=(S>a['s0']+0.3*(a['s1']-a['s0']))&(S<a['s1']+0.35*(a['s1']-a['s0'])+(0.05 if a['name'] in('Cd2','Cd3','Cd4','Cd8','Cd9','Cd12','Cd13') else 0))
    k=np.argsort(V[m])[-15:]; tips.append((a['name'],q[m][k].mean(0)))
T=np.array([x[1] for x in tips]); N=[x[0] for x in tips]
for n,r in PL.items():
    q=A[R==r]; S,W,V=project(q,s,p,t,u,l); h=np.ptp(V); low=V<V.min()+0.12*h
    # base = lowest strip of the plate in its own long direction
    b=np.median(q[low],axis=0); d=np.linalg.norm(T-b,axis=1); k=np.argsort(d)[:3]
    # vertical neighbour: spine tip nearest in horizontal distance
    dh=np.linalg.norm(T[:,:2]-b[:2],axis=1); kh=np.argmin(dh)
    print(f'plate {n:2d} base middle {b.round(3)} nearest spine tips:',', '.join(f'{N[i]} {1000*d[i]:.0f} mm' for i in k),f'| straight below: {N[kh]}')
