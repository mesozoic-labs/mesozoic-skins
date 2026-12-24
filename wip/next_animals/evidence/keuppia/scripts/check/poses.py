"""Test the named poses and the loop lines of movement.json: piece lengths, bends, overlap, ground, symmetry."""
import json, numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/check')
from recon import M,aw,ah
J=np.array([0,20.6,40.2,58.8,76.5,93.0,108.5,122.9,136.2,148.3,159.1,168.6,176.8,183.3,188.0]); SP=np.diff(J)
LIM=np.array([35,45,50,55,60,60,65,65,70,75,80,85,90,90],float)
R=M['recommendation']; PO=R['poses']
def segdist(p1,p2,q1,q2):
    # smallest distance of two pieces, sampled finely
    t=np.linspace(0,1,9); a=p1+(p2-p1)*t[:,None]; b=q1+(q2-q1)*t[:,None]
    D=np.linalg.norm(a[:,None]-b[None],axis=2); i=np.unravel_index(D.argmin(),D.shape); return D[i],t[i[0]],t[i[1]]
def clearance(A):
    worst=(99,None)
    n=list(A)
    for i in range(8):
        for j in range(i+1,8):
            P,Q=A[n[i]],A[n[j]]
            for a in range(14):
                for b in range(14):
                    if a<2 and b<2: continue
                    d,ta,tb=segdist(P[a],P[a+1],Q[b],Q[b+1])
                    r=(float(aw(min(188,J[a]+ta*SP[a])))+float(aw(min(188,J[b]+tb*SP[b]))))/2
                    if d-r<worst[0]: worst=(d-r,(n[i],a+1,n[j],b+1))
    return worst
if __name__=='__main__':
    for k,v in PO.items():
        if not isinstance(v,dict): continue
        A={n:np.array(a['points'],float) for n,a in v['arms'].items()}
        L=[]; B=[]; over=[]
        for n,p in A.items():
            seg=np.linalg.norm(np.diff(p,axis=0),axis=1); L.append(seg/SP-1)
            u=np.diff(p,axis=0)/seg[:,None]; ang=np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1)))
            bd=np.array(v['arms'][n]['bend_deg'],float); B.append(bd)
            for q in np.flatnonzero(bd>LIM+0.5): over.append((n,q+1,bd[q],LIM[q]))
            if np.abs(ang-bd[1:]).max()>3: over.append((n,'bend list differs from points by',round(float(np.abs(ang-bd[1:]).max()),1)))
        L=np.array(L); B=np.array(B)
        z=min(float((p[:,2]-np.array([float(ah(min(s,188))) for s in J])/2).min()) for p in A.values())
        c=clearance(A)
        print(f"{k:17s} piece length error max {100*np.abs(L).max():.1f} % (arm {100*np.abs(np.array([l@SP/188 for l in L])).max():.1f} %) at piece {np.unravel_index(np.abs(L).argmax(),L.shape)}; largest bend {B.max():.0f}; over limits {over[:6]}; smallest gap between arms {c[0]:.1f} at {c[1]}; lowest underside z {z:.1f}; frame {v['frame'][:14]}")
        if k in ('umbrella_open','umbrella_closing','escape_jet','rest_asleep'):
            e=0
            for n in ('I','II','III','IV'):
                a=A[n+'_left'].copy(); a[:,1]*=-1; e=max(e,np.abs(a-A[n+'_right']).max())
            print('      left against right mirrored, largest difference',round(float(e),1),'mm')
    C=R['arms_in_the_loop']['centre_lines_mean_jet']['lines']
    E=[]
    for n,ph in C.items():
        for p in ph:
            p=np.array(p); E.append(np.linalg.norm(np.diff(p,axis=0),axis=1)/SP-1)
    E=np.array(E); print('loop lines: piece length error max',round(100*np.abs(E).max(),2),'% at piece',np.unravel_index(np.abs(E).argmax(),E.shape))
    w=(9,None)
    for f in range(20):
        c=clearance({n:np.array(C[n][f]) for n in C}); 
        if c[0]<w[0]: w=(c[0],f,c[1])
    print('loop: smallest gap',w)
