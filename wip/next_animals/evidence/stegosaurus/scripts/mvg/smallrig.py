"""Does the small rig (10 tail joints, 4 neck joints placed between the plates) put plates, spikes and tip where the full chain of vertebrae puts them? (own code)"""
import json,math
import numpy as np
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
c={k:np.array(v,float) for k,v in json.load(open(R+'work/spine_final.json'))['centre'].items()}
rows=json.load(open(R+'movement.json'))['recommendation']['joints_of_a_small_rig']['rows']
def Ry(a): s,k=math.sin(a),math.cos(a); return np.array([[k,0,s],[0,1,0],[-s,0,k]])
def Rz(a): s,k=math.sin(a),math.cos(a); return np.array([[k,-s,0],[s,k,0],[0,0,1]])
def chain(pivots):            # pivots: list of (point, side deg, up deg) from the root outward; tail: side + = tip to the left, up + = tip up
    T=[]; A=np.eye(3); b=np.zeros(3)
    for p,s,u in pivots:
        p=np.array(p); r=A@(Rz(-math.radians(s))@Ry(math.radians(u))); w=A@p+b; b=w-r@p; A=r; T.append((A.copy(),b.copy()))
    return T
side=lambda n:2.5 if n<=6 else 4 if n<=20 else 5 if n<=35 else 4
def full(f,up): return [((c['CD%d'%(n-1)]+c['CD%d'%n])/2,f*side(n),up) for n in range(2,47)]
def small(f,up): return [((r[3],0,r[4]),f*r[5],up*r[2]) for r in rows if r[0].startswith('tail')]
for f,up in((1,0),(.7,1),(0,2),(1,2)):
    F=chain(full(f,up)); S=chain(small(f,up)); worst=[]
    for name,cd,bone in(('plate 13',4,0),('plate 14',9,1),('plate 15',13,2),('plate 16',19,3),('plate 17',24,4),('plate 18',30,5),('plate 19',34,6),('front spikes',36,7),('rear spikes',39,8),('tip',46,9)):
        p=c['CD%d'%cd]; a=F[cd-2]; b=S[bone]; d=np.linalg.norm(a[0]@p+a[1]-b[0]@p-b[1]); ang=math.degrees(math.acos(max(-1,min(1,(np.trace(a[0].T@b[0])-1)/2)))); worst.append((name,round(1000*d),round(ang,1)))
    print('sideways x%.1f, up %.0f per joint:'%(f,up),worst)
