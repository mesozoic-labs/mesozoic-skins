"""Moves the posed skeleton of the bone researcher (read only) with my recommended joint angles and draws it: a check by eye (own code)."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg','/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts']
import numpy as np, json
from splat import zbuf,fill,shade
from PIL import Image,ImageDraw,ImageFont
from axial import S,J,SP,Ry,Rz,NK
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/'; W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/'; FG='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/figures/'
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
z=np.load(B+'posed.npz'); V,F,part,fr=z['V'],z['F'],z['part'],z['fr']
ARM=json.load(open(B+'armour.json'))
rng=np.random.default_rng(1)
def sample(n=700000):
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; k=rng.choice(len(F),n,p=ar/ar.sum()); r=np.sort(rng.random((n,2)),axis=1)
    q=a[k]*r[:,:1]+b[k]*(r[:,1:]-r[:,:1])+c[k]*(1-r[:,1:]); return q,part[k],fr[k]
Q,PT,RK=sample()
HP=np.array([0,0,1.48])
NN=['D3','D2','D1']+['CV%d'%i for i in range(13,2,-1)]+['C2','C1']; TN=['S4']+['CD%d'%i for i in range(1,47)]
plate={v['rank']:int(k) for k,v in ARM.items() if 'rank' in v}; spk={v['rank']:v['over'] for v in SP.values()}
cx=lambda n:S[n][0]
def seat_neck(x):                 # index in NN of the vertebra that carries a point at x
    e=np.array([(cx(NN[i])+cx(NN[i+1]))/2 for i in range(len(NN)-1)]); return np.searchsorted(e,x)
def seat_tail(x):
    e=np.array([-(cx(TN[i])+cx(TN[i+1]))/2 for i in range(len(TN)-1)]); return np.searchsorted(e,-x)
def chain(names,up,left,back):
    P=np.array([S[n] for n in names]); T=[(np.eye(3),np.zeros(3))]; R=np.eye(3); cur=P[0].copy()
    for i in range(1,len(names)):
        mid=(P[i-1]+P[i])/2; cur=cur+R@(mid-P[i-1]); u=np.radians(up.get(names[i],0)); l=np.radians(left.get(names[i],0))
        R=R@(Rz(-l)@Ry(u) if back else Rz(l)@Ry(-u)); cur=cur+R@(P[i]-mid); T.append((R.copy(),cur-R@P[i]))
    return T
def pose(nup={},nleft={},skull_up=0,skull_left=0,jaw=0,tup={},tleft={},pitch=0,rise=0,yaw=0,roll=0,limb=None,trunk_up={}):
    """tables: neck joints named by the vertebra in front of the joint (D1 ... C1), tail joints by the vertebra behind it (CD2 ...); pitch = trunk front end down"""
    X=Q.copy(); up=np.zeros(len(X),bool)
    ax=PT=='axial'; x=Q[:,0]; isn=ax&(x>1.36)&((np.abs(Q[:,1])<.13)|(x>1.62))&(Q[:,2]>.86); ist=ax&(x<-.30)
    ribs=isn&(Q[:,2]<1.0)&(x<1.55); isn&=~ribs
    ksn=seat_neck(x); kst=seat_tail(x)
    for r,n in plate.items():
        m=RK==r; b=ARM[str(n)]['base_centre'][0]
        if b>1.36: isn|=m; ksn[m]=seat_neck(np.array([b]))[0]
        elif b<-.25: ist|=m; kst[m]=seat_tail(np.array([b]))[0]; isn&=~m
        else: isn&=~m; ist&=~m
    for r,o in spk.items(): m=RK==r; ist|=m; kst[m]=TN.index(o)
    Tn=chain(NN,nup,nleft,False); Tt=chain(TN,tup,tleft,True)
    for k in np.unique(ksn[isn]): m=isn&(ksn==k); R,t=Tn[k]; X[m]=Q[m]@R.T+t
    for k in np.unique(kst[ist]): m=ist&(kst==k); R,t=Tt[k]; X[m]=Q[m]@R.T+t
    R,t=Tn[-1]; h=np.array(J['head_joint']); jj=np.array(J['jaw_joint']); Rs=R@Rz(np.radians(skull_left))@Ry(-np.radians(skull_up)); hj=R@h+t
    m=PT=='skull'; X[m]=(Q[m]-h)@Rs.T+hj
    m=PT=='jaw'; q=(Q[m]-jj)@Ry(np.radians(jaw)).T+jj; X[m]=(q-h)@Rs.T+hj
    pts=dict(beak=(np.array(J['beak_tip'])-h)@Rs.T+hj,head=hj,eye=(np.array([2.598,0,1.193])-h)@Rs.T+hj,eyeL=(np.array([2.598,.062,1.193])-h)@Rs.T+hj,eyeR=(np.array([2.598,-.062,1.193])-h)@Rs.T+hj)
    pts['tail_tip']=Tt[-1][0]@np.array(S['CD46'])+Tt[-1][1]
    for k,q in SP.items(): i=TN.index(q['over']); pts['spike_'+k]=Tt[i][0]@np.array(q['tip'])+Tt[i][1]
    body=Rz(np.radians(-yaw))@Rx(np.radians(roll))@Ry(np.radians(pitch)); tr=lambda q:(q-HP)@body.T+HP+[0,0,rise]
    legs=np.isin(PT,['femur_L','femur_R','shin_L','shin_R','foot_L','foot_R','humerus_L','humerus_R','forearm_L','forearm_R','hand_L','hand_R'])
    X[~legs]=tr(X[~legs]); pts={k:tr(v) for k,v in pts.items()}
    # legs: angles from straight down, forward +, in the vertical plane; out = degrees the whole limb leans outward
    st=dict(H=(3.8,-10.6),F=(-35.7,8.6))
    for s,sg in(('L',1),('R',-1)):
        for hind,(a,b,c),(ja,jb,jc) in((True,('femur','shin','foot'),('hip','knee','ankle')),(False,('humerus','forearm','hand'),('shoulder','elbow','wrist'))):
            g=(limb or {}).get(s+('H' if hind else 'F'),{}); f=lambda n:np.array(J[n])*[1,-sg,1]       # J is given for the right side (y negative)
            A0,B0,C0=f(ja),f(jb),f(jc); th=g.get('upper',st['H' if hind else 'F'][0])-st['H' if hind else 'F'][0]; sh=g.get('lower',st['H' if hind else 'F'][1])-st['H' if hind else 'F'][1]; e=g.get('end',0.)
            O=Rx(np.radians(sg*g.get('out',0.))); r1=O@Ry(-np.radians(th)); r2=O@Ry(-np.radians(sh)); r3=Ry(np.radians(e))        # end: sole pitch, heel up +
            A=tr(A0)+np.array([g.get('dx',0.),0,0]); BB=A+r1@(B0-A0); C=BB+r2@(C0-B0)
            for nm,o,n,rr in((a,A0,A,r1),(b,B0,BB,r2),(c,C0,C,r3)): m=PT==nm+'_'+s; X[m]=(Q[m]-o)@rr.T+n
            pts[ja+s],pts[jb+s],pts[jc+s]=A,BB,C
    return X,pts
def draw(X,view,box,res,out,grid=.5,marks=None,text=''):
    E=np.eye(3); u,v,d=dict(left=(-E[0],E[2],E[1]),right=(E[0],E[2],-E[1]),top=(E[0],E[1],E[2]),front=(E[1],E[2],E[0]))[view]
    zz,ii=zbuf(X,u,v,d,*box,res); zz,ii=fill(zz,ii,1); I=Image.fromarray(shade(zz,res)); dr=ImageDraw.Draw(I); f=ImageFont.load_default(size=13)
    for g in np.arange(np.ceil(box[0]/grid)*grid,box[1],grid): x=(g-box[0])*res; dr.line([(x,0),(x,I.size[1])],fill=(165,200,235)); dr.text((x+2,2),'%.1f'%(-g if view=='left' else g),fill=(0,0,160),font=f)
    for g in np.arange(np.ceil(box[2]/grid)*grid,box[3],grid): y=(box[3]-g)*res; dr.line([(0,y),(I.size[0],y)],fill=(165,200,235)); dr.text((2,y+2),'%.1f'%g,fill=(0,0,160),font=f)
    for k,q in (marks or {}).items(): x,y=(q@u-box[0])*res,(box[3]-q@v)*res; dr.ellipse([x-4,y-4,x+4,y+4],outline=(220,0,0),width=2)
    if text: dr.text((60,I.size[1]-20),text,fill=(0,0,0),font=f)
    I.save(out); return I
if __name__=='__main__':
    X,p=pose(); draw(X,'right',(-3.,3.,-.05,2.65),230,W+'rig_stand.png',marks=p); print({k:np.round(v,2).tolist() for k,v in p.items()}); print('lowest point',X[:,2].min())
