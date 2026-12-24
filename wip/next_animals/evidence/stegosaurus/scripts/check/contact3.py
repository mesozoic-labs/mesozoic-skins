# final contact table: corrected bases, corrected neck limits, linear rule side/limit + up/limit <= 1
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check'); sys.argv=[sys.argv[0],'0','fixed']
import contact as K, numpy as np, json
UP=lambda k: 1 if k>=8 else (2 if k>=5 else 4)   # joint k = vertebra k with k+1
DN=lambda k: 7 if k>=8 else 4
def pose(side=0,up=0,back=0,tside=0,tup=0):
    I=(np.eye(3),np.zeros(3)); T={n:I for n in K.order}; cur=I; prev='D14'
    def step(cur,prev,n,sd,u,fw):
        piv=(K.C[prev]+K.C[n])/2; Rr=K.rot('z',np.radians(sd)*fw)@K.rot('y',-np.radians(u)*fw); Ro,tr=cur; return (Ro@Rr,Ro@(piv-Rr@piv)+tr)
    for k in range(13,0,-1): n='D%d'%k; cur=step(cur,prev,n,2*back,0,1); T[n]=cur; prev=n
    for k in range(13,0,-1): n='C%d'%k; cur=step(cur,prev,n,6*side,(UP(k) if up>0 else DN(k))*up,1); T[n]=cur; prev=n
    cur=I; prev='CD1'
    for k in range(2,47):
        n='CD%d'%k
        if n not in K.C: break
        l=2.5 if k<=6 else 4 if k<=20 else 5 if k<=35 else 4; cur=step(cur,prev,n,l*tside,2*tup,-1); T[n]=cur; prev=n
    return T
P={'standing':{},'neck 6 left':dict(side=1),'neck 6 right':dict(side=-1),'neck fully up':dict(up=1),'neck fully down':dict(up=-1),'half up + half left':dict(side=.5,up=.5),'half up + half right':dict(side=-.5,up=.5),'fully down + left':dict(side=1,up=-1),'fully down + right':dict(side=-1,up=-1),'back + neck left':dict(side=1,back=1),'back + neck right':dict(side=-1,back=-1),'tail left':dict(tside=1),'tail right':dict(tside=-1),'tail up':dict(tup=1),'tail down':dict(tup=-1),'tail half up + half left':dict(tside=.5,tup=.5),'tail half up + half right':dict(tside=-.5,tup=.5),'tail down + left':dict(tside=1,tup=-1),'NOT ALLOWED neck fully up + left':dict(side=1,up=1),'NOT ALLOWED tail fully up + left':dict(tside=1,tup=1),'tail fully up + right':dict(tside=-1,tup=1)}
res={}
for horn in (False,True):
    Q=[K.plate(p,horn) for p in K.R['plates']]
    for nm,kw in P.items():
        T=pose(**kw); L=[]
        for a in range(19):
            for b in range(a+1,min(a+4,19)):
                g=min(K.gap(Q[a],T[Q[a]['v']],Q[b],T[Q[b]['v']])[0],K.gap(Q[b],T[Q[b]['v']],Q[a],T[Q[a]['v']])[0]); L.append((float(g),a+1,b+1))
        L.sort(); res.setdefault(nm,{})['horn' if horn else 'bone']=[('%d-%d'%(q[1],q[2]),round(q[0])) for q in L[:3]]
for nm,q in res.items(): print('%-34s bone %s | horn %s'%(nm,'  '.join('%s %d'%t for t in q['bone']),'  '.join('%s %d'%t for t in q['horn'])))
json.dump(res,open(K.B+'work_check/contact_final.json','w'))
