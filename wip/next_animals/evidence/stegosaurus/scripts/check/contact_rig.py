# contact of the plates in the SMALL RIG (sum of real joints at one pivot), corrected bases and limits
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check'); sys.argv=[sys.argv[0],'0','fixed']
import contact as K, numpy as np, json
rows=[list(q) for q in K.M['joints_of_a_small_rig']['rows']]
newup={'C4/C5':16,'C6/C7':4,'C8/C9':3,'C9/C10':2,'C11/C12':1.5,'C13/D1':1.5}
for q in rows:
    if q[1] in newup: q[7]=newup[q[1]]
neck=[q for q in rows if q[0]=='neck'][::-1]; back=[q for q in rows if q[0]=='back'][::-1]; tail=[q for q in rows if q[0]=='tail']
def pl(q): return [int(t) for t in q[9].replace('and the skull','').replace('and the shoulders','').replace(',',' ').split() if t.isdigit()]
def step(cur,q,sd,u,fw):
    piv=np.array([q[2],0,q[3]]); Rr=K.rot('z',np.radians(sd)*fw)@K.rot('y',-np.radians(u)*fw); Ro,tr=cur; return (Ro@Rr,Ro@(piv-Rr@piv)+tr)
def pose(side=0,up=0,back_=0,tside=0,tup=0):
    I=(np.eye(3),np.zeros(3)); T={n:I for n in range(1,20)}; cur=I
    for q in back: cur=step(cur,q,q[6]*back_,0,1); [T.__setitem__(n,cur) for n in pl(q)]
    for q in neck: cur=step(cur,q,q[6]*side,(q[7] if up>0 else q[8])*up,1); [T.__setitem__(n,cur) for n in pl(q)]
    cur=I
    for q in tail: cur=step(cur,q,q[6]*tside,q[7]*tup,-1); [T.__setitem__(n,cur) for n in pl(q)]
    return T
P={'standing':{},'neck left':dict(side=1),'neck right':dict(side=-1),'neck up':dict(up=1),'neck down':dict(up=-1),'half up half left':dict(side=.5,up=.5),'half up half right':dict(side=-.5,up=.5),'back+neck left':dict(side=1,back_=1),'back+neck right':dict(side=-1,back_=-1),'tail left':dict(tside=1),'tail right':dict(tside=-1),'tail up':dict(tup=1),'tail half up half left':dict(tside=.5,tup=.5),'tail half up half right':dict(tside=-.5,tup=.5),'tail down left':dict(tside=1,tup=-1)}
Q=[K.plate(p,True) for p in K.R['plates']]; Qb=[K.plate(p,False) for p in K.R['plates']]
for nm,kw in P.items():
    T=pose(**kw); out=[]
    for QQ in (Qb,Q):
        L=[]
        for a in range(19):
            for b in range(a+1,min(a+4,19)):
                g=min(K.gap(QQ[a],T[a+1],QQ[b],T[b+1])[0],K.gap(QQ[b],T[b+1],QQ[a],T[a+1])[0]); L.append((g,a+1,b+1))
        L.sort(); out.append('  '.join('%d-%d %.0f'%(q[1],q[2],q[0]) for q in L[:3]))
    print('%-24s bone %s | horn %s'%(nm,*out))
