import json,numpy as np
from scipy.spatial import cKDTree
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
A=json.load(open(D+'work_skel/armour.json')); T=json.load(open(D+'work_skel/plate_true.json')); print(list(T)[:3], {k:(len(v) if hasattr(v,'__len__') else v) for k,v in T[list(T)[0]].items()})
def rs(P,n=240):
    Q=np.vstack([P,P[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; t=np.arange(n)*s[-1]/n; return np.c_[np.interp(t,s,Q[:,0]),np.interp(t,s,Q[:,1])]
for n in range(1,20):
    if str(n) not in T: print(n,'no photo'); continue
    b=rs(np.array(A[str(n)]['outline'])*1000.); p=np.array(T[str(n)]['P']); p=p*(1000. if np.ptp(p)<5 else 1.); p=rs(p); b=b-b.mean(0); p=p-p.mean(0); k=cKDTree(b); r=[]
    for mir in (1,-1):
        for an in range(-180,180,4):
            c,s=np.cos(np.radians(an)),np.sin(np.radians(an)); q=np.c_[p[:,0]*mir,p[:,1]]@np.array([[c,s],[-s,c]]); r.append((np.sqrt(np.mean(k.query(q)[0]**2)),mir,an))
    r.sort(); a1=[x for x in r if x[1]==1][0]; a2=[x for x in r if x[1]==-1][0]
    print('%2d same side round: rms %.1f mm turned %+d | mirrored: rms %.1f mm turned %+d  -> %s'%(n,a1[0],a1[2],a2[0],a2[2],'mirrored' if a2[0]<a1[0] else 'same'))
