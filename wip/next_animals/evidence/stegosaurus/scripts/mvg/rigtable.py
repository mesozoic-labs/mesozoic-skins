"""Joints of a small rig: the spine joints of skeleton.json (bone researcher), in the neck moved so that every large plate has a bone of its own.
Each rig joint takes the sum of the limits of its real joints. Then the small rig is tested against the full chain of vertebrae (own code)."""
import json,math,sys
import numpy as np
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
c={k:np.array(v,float) for k,v in json.load(open(R+'work/spine_final.json'))['centre'].items()}
N=['C1','C2']+['CV%d'%i for i in range(3,14)]+['D%d'%i for i in range(1,15)]+['S1','S2','S3','S4']+['CD%d'%i for i in range(1,47)]
vn=lambda s:{'C1':'atlas','C2':'axis'}.get(s,s.replace('CV','C').replace('CD','Cd'))
JN=['%s/%s'%(vn(a),vn(b)) for a,b in zip(N[:-1],N[1:])]; J={j:(c[a]+c[b])/2 for j,a,b in zip(JN,N[:-1],N[1:])}
def lim(j):                                   # sideways, up, down per real joint
    b=j.split('/')[1]; a=j.split('/')[0]
    if b.startswith('Cd'): k=int(b[2:]); return (2.5 if k<=6 else 4 if k<=20 else 5 if k<=35 else 4),2,2
    if a.startswith('D'): return 2,2,3
    rear=j in('C13/D1','C12/C13','C11/C12','C10/C11','C9/C10','C8/C9'); return (6,2,7) if rear else (6,4,4)
cd=lambda a,b:{'Cd%d/Cd%d'%(k-1,k):1 for k in range(a,b+1)}; dd=lambda a,b:{'D%d/D%d'%(k,k+1):1 for k in range(a,b+1)}
G=[('neck','C4/C5',{'atlas/axis':1,'axis/C3':1,'C3/C4':1,'C4/C5':1},'1, 2, 3 and the skull','neck 1 of skeleton.json (C3/C4), one joint farther back'),
   ('neck','C6/C7',{'C5/C6':1,'C6/C7':1},'4, 5','neck 2 (C5/C6), one joint farther back'),
   ('neck','C8/C9',{'C7/C8':1,'C8/C9':1},'6','neck 3'),
   ('neck','C9/C10',{'C9/C10':1,'C10/C11':1},'7','not there: added, so that plates 7 and 8 can turn against each other'),
   ('neck','C11/C12',{'C11/C12':1,'C12/C13':.5},'8','neck 4'),
   ('neck','C13/D1',{'C12/C13':.5,'C13/D1':1},'none','neck base'),
   ('back','D3/D4',dd(1,4),'9 and the shoulders','back 1'),('back','D5/D6',dd(5,6),'10','back 2'),('back','D7/D8',dd(7,8),'none','back 3'),('back','D9/D10',dd(9,10),'11','back 4'),('back','D12/D13',dd(11,13),'none','back 5'),
   ('tail','Cd1/Cd2',cd(2,3),'13','tail root'),('tail','Cd3/Cd4',cd(4,5),'none','tail 1'),('tail','Cd5/Cd6',cd(6,7),'none','tail 2'),('tail','Cd8/Cd9',cd(8,10),'14','tail 3'),('tail','Cd11/Cd12',cd(11,13),'none','tail 4'),
   ('tail','Cd14/Cd15',cd(14,16),'15','tail 5'),('tail','Cd17/Cd18',cd(17,19),'none','tail 6'),('tail','Cd20/Cd21',cd(20,22),'16','tail 7'),('tail','Cd24/Cd25',cd(23,27),'17','tail 8'),('tail','Cd28/Cd29',cd(28,31),'18','tail 9'),
   ('tail','Cd32/Cd33',cd(32,33),'19','tail 10'),('tail','Cd35/Cd36',cd(34,36),'front spikes','tail 11'),('tail','Cd37/Cd38',cd(37,39),'rear spikes','tail 12'),('tail','Cd41/Cd42',cd(40,46),'none','tail 13')]
SEAT={1:'C2',2:'CV3',3:'CV4',4:'CV5',5:'CV5',6:'CV7',7:'CV9',8:'CV11',9:'D1',10:'D5',11:'D9',12:'D13',13:'CD3',14:'CD10',15:'CD16',16:'CD22',17:'CD27',18:'CD31',19:'CD33','front spikes':'CD36','rear spikes':'CD39','tail tip':'CD46','head':'C1'}
rec={p['number']:p for p in json.load(open(R+'skeleton.json'))['recommendation']['plates']}
assert all(rec[k]['over_vertebra']==v for k,v in SEAT.items() if isinstance(k,int)),'plate places in skeleton.json have changed again'
used={}
for g in G:
    for j,w in g[2].items(): used[j]=used.get(j,0)+w
free=[j for j in JN if not any(j.endswith(x) for x in('/S1','/S2','/S3','/S4','S4/Cd1'))]; assert used=={j:1 for j in free},set(free)^set(used)
sj={s['between'].replace('CV','C').replace('CD','Cd'):s['position'] for s in json.load(open(R+'skeleton.json'))['recommendation']['spine_joints']}
rows=[]
for part,pv,w,carry,old in G:
    s=[sum(lim(j)[i]*k for j,k in w.items()) for i in range(3)]; js=list(w); n=sum(w.values()); p=J[pv]
    if pv in sj: assert abs(p[0]-sj[pv][0])<.006 and abs(p[2]-sj[pv][2])<.006,(pv,p,sj[pv])
    rows.append([part,pv,round(float(p[0]),3),round(float(p[2]),3),'%s to %s'%(js[0],js[-1]) if len(js)>1 else js[0],n]+s+[carry,old])
tot={t:[sum(r[i] for r in rows if r[0]==t) for i in(5,6,7,8)] for t in('neck','back','tail')}
def Ry(a): s,k=math.sin(a),math.cos(a); return np.array([[k,0,s],[0,1,0],[-s,0,k]])
def Rz(a): s,k=math.sin(a),math.cos(a); return np.array([[k,-s,0],[s,k,0],[0,0,1]])
def chain(items,tail):                        # (point, side, up) from the hips outward; + = free end to the left / up
    A=np.eye(3); b=np.zeros(3); T=[]
    for p,s,u in items:
        r=A@(Rz(math.radians(-s if tail else s))@Ry(math.radians(u if tail else -u))); w_=A@p+b; b=w_-r@p; A=r; T.append((A.copy(),b.copy()))
    return T
def test(fs,fu,fwd):
    """fs, fu = share of the sideways / up (or, if negative, down) limit; fwd = neck and back, else tail"""
    jl=[j for j in JN if j in used and (j.split('/')[1].startswith('Cd'))!=fwd]; jl=jl[::-1] if fwd else jl
    val=lambda j:(fs*lim(j)[0],fu*lim(j)[1] if fu>=0 else fu*lim(j)[2])
    F=dict(zip(jl,chain([(J[j],)+val(j) for j in jl],not fwd)))
    gl=[g for g in G if (g[0]=='tail')!=fwd]; gl=gl[::-1] if fwd else gl
    S=chain([(J[g[1]],sum(val(j)[0]*w for j,w in g[2].items()),sum(val(j)[1]*w for j,w in g[2].items())) for g in gl],not fwd); out={}
    for k,v in SEAT.items():
        i=N.index(v); istail=i>N.index('CD1')
        if istail==fwd or v=='D13': continue
        j=('%s/%s'%(vn(N[i]),vn(N[i+1])) if fwd else '%s/%s'%(vn(N[i-1]),vn(N[i]))); a=F[j]
        gi=max(n for n,g in enumerate(gl) if (N.index(v)<=[N.index(x) for x in N if vn(x)==g[1].split('/')[0]][0] if fwd else N.index(v)>=[N.index(x) for x in N if vn(x)==g[1].split('/')[1]][0])); b=S[gi]
        p=c[v]; d=np.linalg.norm(a[0]@p+a[1]-b[0]@p-b[1]); an=math.degrees(math.acos(max(-1,min(1,(np.trace(a[0].T@b[0])-1)/2)))); out[k]=(round(1000*float(d)),round(an,1))
    return out
if __name__=='__main__':
    for r in rows: print(r)
    print(tot); res={}
    for nm,a in {'neck and back fully left':(1,0,True),'neck and back fully up':(0,1,True),'neck and back fully down':(0,-1,True),'neck and back half left and half down':(.5,-.5,True),'tail fully left':(1,0,False),'tail fully up':(0,1,False),'tail 0.7 left and 0.6 up (strike)':(.7,.6,False),'tail fully left and fully up':(1,1,False)}.items():
        res[nm]=test(*a); print(nm,res[nm])
    json.dump(dict(rows=rows,totals=tot,test={k:{str(a):b for a,b in v.items()} for k,v in res.items()}),open(R+'work/rig_table.json','w'))
