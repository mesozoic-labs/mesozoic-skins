"""Standing pose of the scanned skeleton of NHMUK PV R36730. Output metres: x forward from the hip joints, y left, z up from the ground."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; import json
from scipy.interpolate import UnivariateSpline,PchipInterpolator
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'].copy(),z['F'],z['vr'],z['fr']
CC=json.load(open(OUT+'centres.json'))['C']; J=json.load(open(OUT+'mount_joints.json')); J={k:np.array(v) for k,v in J.items()}
H0=np.array([15.,0.,85.]); HZ=1480.; TH=5.5; HS=1.043; HY=259.       # hip centre in the raw frame, hip height, trunk turn (nose up), hip block enlargement
rot=lambda a:np.array([[np.cos(np.radians(a)),0,-np.sin(np.radians(a))],[0,1,0],[np.sin(np.radians(a)),0,np.cos(np.radians(a))]])   # nose-up for +a: x' = x c - z s ; z' = x s + z c
R0=rot(TH); names=[c[0] for c in CC]; ctr={c[0]:np.array([c[2],0,c[3]]) for c in CC}; rk={c[0]:c[1] for c in CC}
offF=(ctr['D14']*1.-H0)*(HS-1)*np.array([1,0,1]); offB=(ctr['CD1']-H0)*(HS-1)
tr=lambda P,off=0:(P-H0+off)@R0.T                                     # rigid trunk, hip centred (mm)
# ---- target direction (degrees, forward up +) along neck and tail
order=[]; 
for n in names:
    if not order or order[-1][0]!=rk[n]: order.append((rk[n],[n]))
    else: order[-1][1].append(n)
rng=[r for r,_ in order]; pc={r:np.mean([ctr[n] for n in ns],0) for r,ns in order}; first={r:ns[0] for r,ns in order}; last={r:ns[-1] for r,ns in order}
mid=lambda a,b:(ctr[a]+ctr[b])/2
NECK=[44,57,67,68,82,35,83,85,92,40]; TAIL=rng[rng.index(0)+1:]
T={}    # rank -> (R, raw pivot, new pivot)
def chain(ranks,piv_raw,piv_new,goal,sign):
    a=piv_raw; A=piv_new; out=[]
    for i,r in enumerate(ranks):
        if sign>0: b=mid(first[r],last[ranks[i+1]]) if i+1<len(ranks) else ctr[first[r]]+(ctr[first[r]]-ctr[last[r]])*.2+np.array([12,0,0])
        else:      b=mid(last[r],first[ranks[i+1]]) if i+1<len(ranks) else ctr[last[r]]-np.array([12,0,0])
        v=(b-a)*sign; s0=np.degrees(np.arctan2(v[2],v[0])); out.append((r,a,b,s0,np.hypot(v[0],v[2]))); a=b
    s0=np.array([o[3] for o in out]); L=np.array([o[4] for o in out]); u=(np.cumsum(L)-L/2)/L.sum()
    sm=UnivariateSpline(u,s0,w=np.sqrt(L),k=3,s=9*L.sum())(u) if len(u)>5 else s0
    phi=goal(u)-sm
    for (r,a,b,_,_),f in zip(out,phi):
        R=rot(f); T[r]=(R,a,A.copy()); A=A+(b-a)@R.T
    return A,L.sum(),list(zip([o[0] for o in out],np.round(sm,1),np.round(phi,1)))
neck_goal=PchipInterpolator([0,.10,.25,.45,.7,1],[-29,-22,-8,8,17,18]); tail_goal=PchipInterpolator([0,.12,.35,.65,1],[-7,-5,0,3,5])  # forward up +: a tail that rises to the rear is negative
pn=mid('CV13','D1'); headA,Ln,ln=chain(NECK,pn,tr(pn,offF),neck_goal,+1)
pt=mid('CD1','CD2'); tipA,Lt,lt=chain(TAIL,pt,tr(pt,offB),tail_goal,-1)
D1=['D%d'%i for i in range(1,14)]; TR=set(rk[n] for n in D1)
Vn=np.full_like(V,np.nan); done=set()
plates=set(PL.values()); spikes=set(SP.values())
def near(P,pool):
    x=P[:,0].mean(); return min(pool,key=lambda r:abs(pc[r][0]-x))
limbR=dict(fem=[5],shin=[6],foot=[101,113,131,150,164,202,218,221],hum=[19],fore=[43,59],hand=[161,163,165,166,168,172,174,178,188,207,213,222,224])
limbL=[27,20,118,137,143,173,192,196,200,208,209,21,66,80,91,99,100,102,108,109,110,114,115,122,124,162,186]
skip=set(sum(limbR.values(),[]))|set(limbL)|{14,49,23}
SKULL=(11,28); headp=None
for r in np.unique(vr):
    r=int(r); m=vr==r; P=V[m]
    if r in skip or r in SKULL: continue
    if r==0: Vn[m]=((P-H0)*HS)@R0.T; continue
    if r in (37,34,51,55): Vn[m]=tr(P); continue
    if r in T: R,a,A=T[r]; Vn[m]=(P-a)@R.T+A; continue
    if r in TR: Vn[m]=tr(P,offF); continue
    if r in plates or r in spikes:
        lo=P[P[:,2]<np.quantile(P[:,2],.12)]; x=lo[:,0].mean()
    else: x=P[P[:,2]>np.quantile(P[:,2],.93),0].mean() if np.ptp(P[:,2])>380 else P[:,0].mean()
    pool=min(T,key=lambda q:abs(pc[q][0]-x)); 
    if x<ctr['CV13'][0]+45 and x>ctr['CD2'][0]+30: Vn[m]=tr(P,offF if x>300 else 0)
    else: R,a,A=T[pool]; Vn[m]=(P-a)@R.T+A
# ---- skull: joint at the front end of the atlas; pitch chosen
sk=np.isin(vr,SKULL); cj=headA; 
SKP=dict(raw=None)
np.savez(OUT+'pose_tmp.npz',Vn=Vn,headA=headA)
if __name__=='__main__':
    f=lambda p:np.round((p+[0,0,HZ])/1000,3)
    print('neck base',f(tr(pn,offF)),'head joint',f(headA),'neck length %.0f'%Ln); print('tail base',f(tr(pt,offB)),'tail tip',f(tipA),'tail length %.0f'%Lt)
    print('neck turns',ln); print('tail turns',lt[::4])
    print('shoulder',f(tr(J['shoulder_R'][None],0)[0]),'raw skull box',V[vr==11].min(0).round(),V[vr==11].max(0).round(),'jaw',V[vr==28].min(0).round(),V[vr==28].max(0).round())
JN={}
for r,(R,a,A) in T.items(): JN[r]=A        # posed joint at the near end of every neck and tail piece (hip centred, mm)
