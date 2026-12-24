# final small rig: sums of the corrected limits per pivot, plate gaps and end points; writes work_check/rig.json
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check'); sys.argv=[sys.argv[0],'0','fixed']
import contact as K, numpy as np, json, re
rows=[list(q) for q in K.M['joints_of_a_small_rig']['rows']]
UP=lambda k: 1 if k>=8 else (2 if k>=5 else 4)
DN=lambda k: 7 if k>=8 else 4
TS=lambda k: 1.5 if k<=6 else 2 if k<=20 else 4
# which real joints each rig pivot sums (neck joint k = Ck/Ck+1, C13/D1 = 13; shared joint 12 is split in halves)
NK={'C4/C5':[1,2,3,4],'C6/C7':[5,6],'C8/C9':[7,8],'C9/C10':[9,10],'C11/C12':[11,12.5],'C13/D1':[12.5,13]}
def sumn(L,f): return sum((.5 if q==12.5 else 1)*f(int(q)) for q in L)
TJ={}  # tail pivot -> list of k (joint Cd(k-1)/Cd(k))
def rng(t):
    a,b=t.split(' to '); lo=int(re.findall(r'Cd(\d+)',a)[1]); hi=int(re.findall(r'Cd(\d+)',b)[1]); return list(range(lo,hi+1))
out=[]; 
for q in rows:
    q=list(q)
    if q[0]=='neck': L=NK[q[1]]; q[6]=sumn(L,lambda k:6); q[7]=sumn(L,UP); q[8]=sumn(L,DN); 
    if q[0]=='tail': L=rng(q[4]); q[5]=len(L); q[6]=sum(TS(k) for k in L); q[7]=2*len(L); q[8]=round(1.8*len(L),1)
    out.append(q)
tot={p:{'sideways':sum(q[6] for q in out if q[0]==p),'up':sum(q[7] for q in out if q[0]==p),'down':round(sum(q[8] for q in out if q[0]==p),1)} for p in('neck','back','tail')}
print(tot); 
for q in out: print(q[:9])
def pl(q): return [int(t) for t in q[9].replace('and the skull','').replace('and the shoulders','').replace(',',' ').split() if t.isdigit()]
def step(cur,q,sd,u,fw):
    piv=np.array([q[2],0,q[3]]); Rr=K.rot('z',np.radians(sd)*fw)@K.rot('y',-np.radians(u)*fw); Ro,tr=cur; return (Ro@Rr,Ro@(piv-Rr@piv)+tr)
neck=[q for q in out if q[0]=='neck'][::-1]; back=[q for q in out if q[0]=='back'][::-1]; tail=[q for q in out if q[0]=='tail']
def pose(side=0,up=0,back_=0,tside=0,tup=0):
    I=(np.eye(3),np.zeros(3)); T={n:I for n in range(1,20)}; cur=I
    for q in back: cur=step(cur,q,q[6]*back_,0,1); [T.__setitem__(n,cur) for n in pl(q)]
    for q in neck: cur=step(cur,q,q[6]*side,(q[7] if up>0 else q[8])*up,1); [T.__setitem__(n,cur) for n in pl(q)]
    T['head']=cur; cur=I
    for q in tail: 
        cur=step(cur,q,q[6]*tside,(q[7] if tup>0 else q[8])*tup,-1); [T.__setitem__(n,cur) for n in pl(q)]
        if q[9]=='front spikes': T['s1']=cur
        if q[9]=='rear spikes': T['s2']=cur
    T['tip']=cur; return T
P={'standing':{},'neck left':dict(side=1),'neck right':dict(side=-1),'neck up':dict(up=1),'neck down':dict(up=-1),'neck half up, half left':dict(side=.5,up=.5),'neck half up, half right':dict(side=-.5,up=.5),'back and neck left':dict(side=1,back_=1),'back and neck right':dict(side=-1,back_=-1),'tail left':dict(tside=1),'tail right':dict(tside=-1),'tail up':dict(tup=1),'tail down':dict(tup=-1),'tail up and left':dict(tside=1,tup=1),'tail up and right':dict(tside=-1,tup=1),'tail down and left':dict(tside=1,tup=-1)}
Q=[K.plate(p,True) for p in K.R['plates']]; Qb=[K.plate(p,False) for p in K.R['plates']]; G={}
ap=lambda A,p: (A[0]@np.array(p)+A[1]).round(2).tolist()
for nm,kw in P.items():
    T=pose(**kw); o={}
    for h,QQ in (('bone',Qb),('horn',Q)):
        L=[]
        for a in range(19):
            for b in range(a+1,min(a+4,19)): L.append((float(min(K.gap(QQ[a],T[a+1],QQ[b],T[b+1])[0],K.gap(QQ[b],T[b+1],QQ[a],T[a+1])[0])),'%d-%d'%(a+1,b+1)))
        L.sort(); o[h]=[[q[1],round(q[0])] for q in L[:2]]
    o['tail tip']=ap(T['tip'],(-2.885,0,1.527)); o['beak tip']=ap(T['head'],(2.803,0,1.089)); G[nm]=o; print(nm,o)
json.dump(dict(rows=out,totals=tot,gaps=G),open(K.B+'work_check/rig.json','w'),indent=1)
