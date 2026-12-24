"""Plate contact again, but starting from the STANDING pose of the posed skeleton (its own up/down curve), not from a straight column (own code).
Per pair only the joints between the two carrying vertebrae matter. Angles = extra bend per joint, added to the standing curve."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from mv_contact_b import *
import json,math
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/'
c=json.load(open(B+'posed_spine.json'))['centre']; N=['C1','C2']+['CV%d'%i for i in range(3,14)]+['D%d'%i for i in range(1,15)]+['S1','S2','S3','S4']+['CD%d'%i for i in range(1,47)]
P=[c[n] for n in N]; d=[math.degrees(math.atan2(P[max(0,i-1)][2]-P[min(len(N)-1,i+1)][2],P[max(0,i-1)][0]-P[min(len(N)-1,i+1)][0])) for i in range(len(N))]
sl=dict(zip(N,d))
def key(v): return {'Atlas':'C1','Axis':'C2'}.get(v, v.replace('Cd','CD') if v.startswith('Cd') else ('CV'+v[1:] if v[0]=='C' else v))
stand=np.zeros(len(VN))
for i,v in enumerate(VN):
    if i==0: continue
    a,b=key(VN[i-1]),key(v)
    stand[i]=sl[a]-sl[b]
for v in('D12','D13','D14','Cd1','Cd2'): stand[VN.index(v)]=0.      # centres of the sacral region are not one smooth line: treat as straight
stand=np.convolve(np.pad(stand,1,mode='edge'),[.25,.5,.25],'valid')
def pose2(up,side):
    n=len(JS); T=[]; cur=np.eye(4)
    for i in range(n):
        a,b=np.radians(up[i]),np.radians(side[i])
        Rs=np.eye(4); cc,ss=np.cos(b),np.sin(b); Rs[:3,:3]=[[cc,-ss,0],[ss,cc,0],[0,0,1]]
        Ru=np.eye(4); cc,ss=np.cos(a),np.sin(a); Ru[:3,:3]=[[cc,0,-ss],[0,1,0],[ss,0,cc]]
        A1=np.eye(4); A1[0,3]=JS[i]; A2=np.eye(4); A2[0,3]=-JS[i]
        cur=cur@(A1@Rs@Ru@A2); T.append(cur.copy())
    return T
free=np.array([0. if v in('Atlas','D14','Cd1') else 1. for v in VN])
def dist(seats,a,b,up,side):
    T=pose2(stand+up*free,side*free); return mind(place(a,T,seats[a])[0],place(b,T,seats[b])[0])
def limit(seats,a,b,gap,kind,sign,top):
    f=lambda th: dist(seats,a,b,sign*th,0) if kind=='up' else dist(seats,a,b,0,sign*th)
    d0=f(0.)
    if d0<gap: return d0,0.
    lo=0.
    for th in np.arange(1.,top+.01,1.):
        if f(th)<gap:
            hi=th
            for _ in range(3):
                md=(lo+hi)/2
                if f(md)<gap: hi=md
                else: lo=md
            return d0,round(hi,2)
        lo=th
    return d0,None
if __name__=='__main__':
    print('standing bend per joint used:',{v:round(float(s_),1) for v,s_ in zip(VN,stand)})
    mount={n:PLt[n][0] for n in PLt}; out={}
    which=sys.argv[1]
    seats=dict(mount=mount,inplace=inplace)[which]
    for a,b in [(i,i+1) for i in range(1,19)]+[(i,i+2) for i in range(1,18)]:
        row={}
        for gap in(.005,.02):
            r={}
            for nm,kind,sg,top in(('left','side',1,10),('right','side',-1,10),('up','up',1,8)):
                d0,l=limit(seats,a,b,gap,kind,sg,top); r[nm]=l
            row[str(int(gap*1000))]=r
        row['rest_mm']=round(1000*d0,1); out['%d-%d'%(a,b)]=row; print(a,b,row,flush=True)
    json.dump(dict(stand=dict(zip(VN,[round(float(x),2) for x in stand])),pairs=out),open(M.OUT+'contact_standing_%s.json'%which,'w'),indent=0)
