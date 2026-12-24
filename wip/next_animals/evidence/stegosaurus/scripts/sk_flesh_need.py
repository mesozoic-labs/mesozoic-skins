import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np
from sk_lib import E
from sk_body import ST
A=np.array(ST); z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'],z['f'],z['bone'],[str(q) for q in z['names']]
keep=[i for i,q in enumerate(n) if not q.startswith(('plate','spike','femur','shin','foot','humerus','forearm','hand','scapula','skull','jaw'))]
P=v[np.unique(f[np.isin(b,keep)])].astype(float); nmv=np.empty(len(v),int); nmv[f.ravel()]=np.repeat(b,3); lab=nmv[np.unique(f[np.isin(b,keep)])]
def need(q,r):
    # smallest exponent n with (1-q^n)^(1/n)>=r
    if r>=1: return 99.
    lo,hi=.6,40.
    if (1-q**hi)**(1/hi)<r: return 99.
    for _ in range(40):
        m=(lo+hi)/2
        if (1-q**m)**(1/m)>=r: hi=m
        else: lo=m
    return hi
m=.012
print('   x    top  bottom  hw   z0   a now  a need (bone, |y|, z)            c now  c need (bone,|y|,z)')
for i,s in enumerate(ST):
    x=s[0]; l=(x-ST[i-1][0])/2 if i else .02; r=(ST[i+1][0]-x)/2 if i<len(ST)-1 else .05
    k=(P[:,0]>x-l)&(P[:,0]<x+r); Q=P[k]; L=lab[k]
    if not len(Q): continue
    t,bo,w,z0,a,c=[np.interp(Q[:,0],A[:,0],A[:,j]) for j in range(1,7)]
    best=[(0,'',0,0),(0,'',0,0)]
    for side in (0,1):
        up=Q[:,2]>=z0
        sel=np.where(up if side==0 else ~up)[0]
        qq=np.where(up,(Q[:,2]-z0)/np.maximum(t-z0-m,1e-3),(z0-Q[:,2])/np.maximum(z0-bo-m,1e-3)); rr=(np.abs(Q[:,1])+m)/w
        # only the extreme ones
        for j in sel:
            if n[L[j]].startswith(('rib_','D6')) and side==1: continue
            if rr[j]<.12 and qq[j]<.9: continue
            if qq[j]>=1: e=99.
            else:
                cur=(1-qq[j]**(a[j] if side==0 else c[j]))**(1/(a[j] if side==0 else c[j])); 
                if cur>rr[j]*1.35: continue
                e=need(qq[j],rr[j])
            if e>best[side][0]: best[side]=(e,n[L[j]],abs(Q[j,1]),Q[j,2],Q[j,0],np.sign(Q[j,1]))
    print('%6.2f %.3f %.3f %.3f %.3f  %.2f  %s     %.2f  %s'%(x,s[1],s[2],s[3],s[4],s[5],'%.2f %s y%.3f z%.3f x%.2f %s'%(best[0][0],best[0][1],best[0][2],best[0][3],best[0][4],best[0][5]) if best[0][0] else '-',s[6],'%.2f %s y%.3f z%.3f'%best[1][:4] if best[1][0] else '-'))
