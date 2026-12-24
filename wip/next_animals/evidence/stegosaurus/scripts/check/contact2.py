# search for neck and tail limits at which the horn of no two plates touches, also in combination
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
sys.argv=[sys.argv[0],'1']
import contact as K, numpy as np
Q=[K.plate(p,True) for p in K.R['plates']]
def neck(ups,side):
    T={}; I=(np.eye(3),np.zeros(3)); 
    for n in K.order: T[n]=I
    cur=I; prev='D1'
    for k in range(13,0,-1):
        n='C%d'%k; piv=(K.C[prev]+K.C[n])/2; up=ups(k); Rr=K.rot('z',np.radians(side))@K.rot('y',-np.radians(up)); Ro,tr=cur; cur=(Ro@Rr,Ro@(piv-Rr@piv)+tr); T[n]=cur; prev=n
    return T
def g(T,a,b):
    a-=1;b-=1; return min(K.gap(Q[a],T[Q[a]['v']],Q[b],T[Q[b]['v']])[0],K.gap(Q[b],T[Q[b]['v']],Q[a],T[Q[a]['v']])[0])
# joint k = between vertebra k and k+1 (k=13: C13/D1)
opts={'pack: rear 2, front 4':lambda k:2 if k>=8 else 4,'rear 1, front 4 (C7/C8 2)':lambda k:1 if k>=8 else (2 if k==7 else 4),'rear 1, C5-C8 2, front 5':lambda k:1 if k>=8 else (2 if k>=5 else 5),'rear .5, C5-C8 1, front 5':lambda k:.5 if k>=8 else (1 if k>=5 else 5),'none':lambda k:0}
for nm,f in opts.items():
    tot=sum(f(k) for k in range(1,14))
    for side in (0,6,-6,3,-3):
        T=neck(f,side); print('%-28s total up %4.0f side %+d :'%(nm,tot,side),'  '.join('%d-%d %.0f'%(a,b,g(T,a,b)) for a,b in ((1,2),(2,3),(3,4),(4,5),(5,6),(5,7),(6,7),(6,8),(7,8),(7,9),(8,9))))
