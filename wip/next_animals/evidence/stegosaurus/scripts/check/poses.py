# named poses and limits recomputed: corrected neck-up limits, tail sideways limits after Carpenter 1998; positions and plate gaps (bone, horn)
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check'); sys.argv=[sys.argv[0],'0','fixed']
import contact as K, numpy as np, json
UP=lambda k: 1 if k>=8 else (2 if k>=5 else 4)
DN=lambda k: 7 if k>=8 else 4
def TL(k,wide): return (2.5 if k<=6 else 4 if k<=20 else 5 if k<=35 else 4) if wide else (1.5 if k<=6 else 2 if k<=20 else 4)
I=(np.eye(3),np.zeros(3))
def step(cur,piv,sd,u,fw):
    Rr=K.rot('z',np.radians(sd)*fw)@K.rot('y',-np.radians(u)*fw); Ro,tr=cur; return (Ro@Rr,Ro@(piv-Rr@piv)+tr)
def pose(nside=lambda k:0,nup=lambda k:0,bside=0,tside=lambda k:0,tup=lambda k:0,skull=(0,0),trunk=0):
    T={n:I for n in K.order}; base=I
    if trunk: base=step(I,np.array([0,0,1.48]),0,-trunk,1)      # front-down about the hip joints
    for n in T: T[n]=base
    cur=base; prev='D14'
    for k in range(13,0,-1): n='D%d'%k; cur=step(cur,(K.C[prev]+K.C[n])/2,bside,0,1); T[n]=cur; prev=n
    for k in range(13,0,-1): n='C%d'%k; cur=step(cur,(K.C[prev]+K.C[n])/2,nside(k),nup(k),1); T[n]=cur; prev=n
    T['skull']=step(cur,np.array([2.483,0,1.239]),skull[0],skull[1],1)
    cur=base; prev='CD1'
    for k in range(2,47):
        n='CD%d'%k
        if n not in K.C: break
        cur=step(cur,(K.C[prev]+K.C[n])/2,tside(k),tup(k),-1); T[n]=cur; prev=n
    return T
ap=lambda T,n,p: (T[n][0]@np.array(p)+T[n][1]).round(3).tolist()
SP=K.R['spikes']; print([ (q.get('id',q.get('name')),[k for k in q if isinstance(q[k],list) and len(q[k])==3]) for q in SP][:2])
def places(T):
    o={'beak tip':ap(T,'skull',(2.803,0,1.089)),'left eye':ap(T,'skull',(2.589,.041,1.195)),'right eye':ap(T,'skull',(2.589,-.041,1.195))}
    last=[n for n in K.order if n.startswith('CD')][-1]; o['tail tip']=ap(T,last,(-2.885,0,1.527))
    for q in SP:
        n='CD35' if 'front' in json.dumps(q).lower() and 'pair' in q and q['pair']=='front' or (q.get('name','')+q.get('id','')).upper().find('1')>=0 else 'CD39'
        t=q.get('tip') or q.get('tip_bone'); o['spike '+str(q.get('id') or q.get('name'))]=ap(T,n,t) if t else None
    return o
Q={h:[K.plate(p,h) for p in K.R['plates']] for h in (False,True)}
def gaps(T):
    out={}
    for h in (False,True):
        L=[]
        for a in range(19):
            for b in range(a+1,min(a+4,19)):
                A,B=Q[h][a],Q[h][b]; L.append((float(min(K.gap(A,T[A['v']],B,T[B['v']])[0],K.gap(B,T[B['v']],A,T[A['v']])[0])),'%d-%d'%(a+1,b+1)))
        L.sort(); out['horn' if h else 'bone']=[(q[1],round(q[0])) for q in L[:2]]
    return out
z=lambda k:0
w=lambda k:TL(k,False); W=lambda k:TL(k,True)
P={
 'feeding low (pack)':dict(nup=lambda k:-6 if k>=8 else -3,skull=(0,15),trunk=3),
 'tail raised to strike, new':dict(tside=lambda k:.7*w(k),tup=lambda k:1.5 if k<=14 else .7,nside=lambda k:5,nup=lambda k:.8 if k<=7 else 0,skull=(15,0),trunk=1.5),
 'tail raised to strike, right':dict(tside=lambda k:-.7*w(k),tup=lambda k:1.5 if k<=14 else .7,nside=lambda k:-5,skull=(-15,0),trunk=1.5),
 'head high, new 1/2/3':dict(nup=lambda k:1 if k>=8 else (2 if k>=5 else 3),skull=(0,10)),
 'highest inside the limits 1/2/4 skull 15':dict(nup=UP,skull=(0,15)),
 'looking back':dict(nside=lambda k:6,skull=(15,0)),
 'neck fully down, skull straight':dict(nup=lambda k:-DN(k)),
 'tail left, new limit':dict(tside=w),'tail right, new limit':dict(tside=lambda k:-w(k)),
 'tail up':dict(tup=lambda k:2),'tail down':dict(tup=lambda k:-2),
 'tail up + left (new limit)':dict(tside=w,tup=lambda k:2),'tail up + right (new limit)':dict(tside=lambda k:-w(k),tup=lambda k:2),
 'tail left, old limit':dict(tside=W),
 'tail as in Carpenter 1998 Fig 5B':dict(tside=lambda k:.92 if k<=25 else 3.0)}
res={}
for nm,kw in P.items():
    T=pose(**kw); g=gaps(T); pl=places(T); res[nm]={'places':pl,'gaps_mm':g}; print(nm,'\n   ',pl,'\n   ',g)
json.dump(res,open(K.B+'work_check/poses.json','w'),indent=1)
for lim,nm in ((w,'new'),(W,'old')): print(nm,'sum of the tail',sum(lim(k) for k in range(2,47)))
