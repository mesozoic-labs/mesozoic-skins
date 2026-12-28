"""Light stick body of Allosaurus (USNM 4734 size) for the named poses: joint chain, places, centre of mass, picture.
x forward, y left, z up, metres, degrees. Lengths: printed centrum lengths of USNM 4734 (Gilmore 1920 p. 43) with the joints made from them; masses: shares below."""
import numpy as np, json, sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from PIL import Image, ImageDraw
W0='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_move/'
R=np.pi/180
def rx(a): a*=R; return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def ry(a): a*=R; return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
def rz(a): a*=R; return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
BACK=['B14','B13','B12','B11','B10','B9','B8','B7','B6','B5','B4','B3','B2','B1']
BL=np.array([111,104,98,99,90,88,86,86,79,77,79,80,83,95])/1000   # joint distances of the skeleton researcher's draft (sk_recon.py, 01:41 UTC)
NECK=['C9','C8','C7','C6','C5','C4','C3','C2','C1']
NL=np.array([.115,.107,.107,.103,.101,.094,.097,.079,.033])
BS=np.array([0,-1,-3,-5,-5,-5,-4,-4,-3,-2,0,4,9,15.])          # slope of each back vertebra, standing
NN=np.array([19.7,8.5,16.2,18.6,8.8,6.9,-1.9,0.0])        # published neutral slopes
NR=np.array([0,12,26.5,38.5,25.5,16,5.5,-5,-5.]); NU=np.array([0,5,12.5,18,23.5,32,35.5,40.5,43.5]); ND=-np.array([0,4.5,12,17.5,23.5,31.5,36.5,39,45.])
STAND=np.append(np.array([20,17,35,46,30,24,10,7.]),-2.5)  # C9..C2, gum line
TL=(np.r_[[115,117,119,114,112,114,114],np.linspace(112,100,13).round(0),np.linspace(99,91,10).round(0),np.linspace(90,83,10).round(0),[81,75,68.5,58,59.5,53,45,38]]+3)/1000  # 48 tail joints, 4.62 m (sk_recon.py, 01:52 UTC)
TS=-np.array([3 if i<=2 else 5 if i<=8 else 4 if i<=14 else 2.5 if i<=20 else 1 if i<=26 else -.5 if i<=34 else -1.5 for i in range(1,49)],float)  # standing slope, going back, up +
L1,L2,L3,ZB=.670,.738,.365,.075; HY=.12
M=dict(head=41.6,neck=82.7,trunk=598.2,tail=387.4,arm=7.8,thigh=57.3,shank=27.1,meta=7.4,toes=5.5)   # skeleton.json of 02:20 UTC (volumes x densities); thigh = the part outside the trunk
TW=None
import sk_recon as SK
_a=[]
for _i in range(1,49):
    _s=SK.station(float(SK.CV['Ca%d'%_i][3][0])); _a.append((_s['top']-_s['bottom'])*_s['half_width']*TL[_i-1])
TAILW=np.array(_a)/sum(_a)
TAILDZ=float(np.sum(TAILW*np.array([(lambda q:(q['top']+q['bottom'])/2-q['line_z'])(SK.station(float(SK.CV['Ca%d'%_i][3][0]))) for _i in range(1,49)])))
def leg(hip,toe,meta,plane=8.):
    """thigh, shank in the plane through hip and toe base turned outward by plane degrees; meta = lean of the metatarsus in that plane"""
    s=np.sign(hip[1]) or 1; e=np.array([np.cos(plane*R),s*np.sin(plane*R),0]); d=toe-hip; n=np.cross(d,e); n/=np.linalg.norm(n)
    if n[1]<0: n=-n
    f=np.cross(n,[0,0,1.]); f/=np.linalg.norm(f); f=f if f[0]>0 else -f; dn=np.cross(f,n); dn=dn if dn[2]<0 else -dn
    A=toe-L3*(np.sin(meta*R)*f+np.cos(meta*R)*dn); q=A-hip; a,b=q@f,q@dn; D=np.hypot(a,b); ok=D<=L1+L2; D=min(D,(L1+L2)*.9999)
    up=np.arccos((L1*L1+D*D-L2*L2)/(2*L1*D)); k=np.arccos((L1*L1+L2*L2-D*D)/(2*L1*L2)); T=np.arctan2(a,b)+up; S=T-(np.pi-k)
    K=hip+L1*(np.sin(T)*f+np.cos(T)*dn); return dict(thigh=T/R,shank=S/R,meta=meta,knee_inside=k/R,ankle_inside=180-(meta-S/R),K=K,A=A,ok=bool(ok))
def body(p):
    """p: hip height, shift (x,y), pitch (front up +), yaw, roll of the pelvis; back_yaw, back_up sums; neck slopes C9..C2 + gum line; neck_yaw per joint (9); tail up/yaw; feet [(x,y,out)]*2; meta [2]; jaw"""
    Hc=np.array([p.get('x',0.),p.get('y',0.),p['hip']]); P=rz(p.get('yaw',0))@ry(-p.get('pitch',0))@rx(p.get('roll',0)); o={}
    o['hipL']=Hc+P@np.array([0,HY,0]); o['hipR']=Hc+P@np.array([0,-HY,0])
    pts=[Hc+P@np.array([.246,0,.095])]; yaw=p.get('yaw',0); up=p.get('back_up',0)
    n=len(BL)
    slopes=BS+p.get('pitch',0)+up*(np.arange(1,n+1)/n); yaws=yaw+p.get('back_yaw',0)*(np.arange(1,n+1)/n)
    for l,s,y in zip(BL,slopes,yaws): pts.append(pts[-1]+l*(rz(y)@np.array([np.cos(s*R),0,np.sin(s*R)])))
    o['back']=np.array(pts); ns=np.array(p.get('neck',STAND),float); y=yaws[-1]; q=[pts[-1]]; ny=np.zeros(9)+p.get('neck_yaw',0.)*np.array([12.5,12.5,12.5,15.6,15.6,15.6,15.6,15.6,18.8])/134.2
    for l,s,dy in zip(NL,np.r_[ns[:8],ns[7]-5],np.r_[ny[:8],0]):
        y+=dy; q.append(q[-1]+l*(rz(y)@np.array([np.cos(s*R),0,np.sin(s*R)])))
    o['neck']=np.array(q); y+=ny[8]; o['head_yaw']=y; g=ns[8]; H=rz(y)@ry(-g)
    c=np.array([.015,0,.196]); f=lambda v:o['neck'][-1]+H@(np.array(v)-c)   # head frame of head.json: 0 = jaw joint, x along the tooth row
    o['snout']=f([.652,0,.09]); o['jawjoint']=f([0,0,0]); o['eye']=f([.162,.078,.251]); o['eyeR']=f([.162,-.078,.251]); o['top']=f([.196,0,.341]); o['nose']=f([.585,0,.235]); o['headcm']=f([.205,0,.108]); j=p.get('jaw',0)
    J=H@ry(j); o['chin']=o['jawjoint']+J@np.array([.645,0,.05]); o['jawlow']=o['jawjoint']+J@np.array([.585,0,-.01]); o['gum']=np.array([f([.262,0,.064]),f([.64,0,.068])])
    t=[Hc+P@np.array([-.290,0,.095])]; ts=p.get('tail_slope',TS); s0=-p.get('pitch',0)*p.get('tail_follow',1.) # slope of tail going back, up +
    ty=yaw+np.cumsum(p.get('tail_yaw',np.zeros(48)))
    for l,s,y_ in zip(TL,np.asarray(ts)+s0,ty): t.append(t[-1]+l*(rz(y_)@np.array([-np.cos(s*R),0,np.sin(s*R)])))
    o['tail']=np.array(t)
    sh=o['back'][-2]; o['shoulder']=Hc+rz(p.get('yaw',0)+p.get('back_yaw',0)*.7)@ry(-(p.get('pitch',0)+up*.5))@np.array([1.310,0,-.28])
    legs=[]
    for hip,(fx,fy,fo),me in zip((o['hipL'],o['hipR']),p['feet'],p['meta']):
        s=np.sign(fy) or 1; T=np.array([fx,fy,p.get('zb',ZB)]); L=leg(hip,T,me,p.get('plane',8.)); L['T']=T; L['tip']=T+.37*np.array([np.cos(fo*R),s*np.sin(fo*R),0])*np.array([1,1,1])-np.array([0,0,ZB-.01]); legs.append(L)
    o['legs']=legs
    # centre of mass
    it=[(M['head'],o['headcm']),(M['neck'],o['neck'].mean(0)+np.array([0,0,-.03]))]
    Pb=rz(p.get('yaw',0)+p.get('back_yaw',0)*.45)@ry(-(p.get('pitch',0)+up*.35)); it.append((M['trunk'],Hc+Pb@np.array([p.get('trunk_x',.483),0,-.12])))
    w=np.asarray(TAILW); mid=(o['tail'][1:]+o['tail'][:-1])/2
    it.append((M['tail'],(mid*w[:,None]).sum(0)+np.array([0,0,TAILDZ]))); it.append((2*M['arm'],o['shoulder']+np.array([.02,0,-.25])))
    for hip,L in zip((o['hipL'],o['hipR']),legs):
        it+= [(M['thigh'],hip+.45*(L['K']-hip)+np.array([-.03,0,0])),(M['shank'],L['K']+.40*(L['A']-L['K'])),(M['meta'],(L['A']+L['T'])/2),(M['toes'],(L['T']+L['tip'])/2)]
    m=np.array([a for a,_ in it]); x=np.array([b for _,b in it]); o['cm']=(m[:,None]*x).sum(0)/m.sum(); o['mass']=float(m.sum()); o['items']=(m,x)
    return o
def inertia(o):
    """whole body about its centre of mass; own size of trunk and tail pieces added as boxes"""
    m,x=o['items']; d=x-o['cm']; I=np.array([(m*(d[:,1]**2+d[:,2]**2)).sum(),(m*(d[:,0]**2+d[:,2]**2)).sum(),(m*(d[:,0]**2+d[:,1]**2)).sum()])
    own=lambda M_,a,b,c:np.array([b*b+c*c,a*a+c*c,a*a+b*b])*M_/12
    return I+own(598.2,1.6,.55,.85)+own(387.4,2.9,.18,.28)+own(82.7,.8,.22,.38)+own(41.6,.65,.2,.3)+2*own(57.3,.3,.2,.6)+2*own(27.1,.2,.17,.6)
def draw(ps,fn,sc=150):
    im=Image.new('RGB',(2000,480*((len(ps)+1)//2)),'white'); d=ImageDraw.Draw(im)
    for i,(name,o) in enumerate(ps):
        ox=640+(i%2)*1000; oy=440+(i//2)*480; X=lambda v:(ox+sc*v[0],oy-sc*v[2])
        d.line([(ox-600,oy),(ox+380,oy)],fill=(170,170,170)); 
        for L,h,c in zip(o['legs'][::-1],(o['hipR'],o['hipL']),((150,170,220),(180,40,40))): d.line([X(h),X(L['K']),X(L['A']),X(L['T']),X(L['tip'])],fill=c,width=7)
        d.line([X(v) for v in o['tail']],fill=(60,60,60),width=8); d.line([X(o['tail'][0]),X(o['back'][0])],fill=(60,60,60),width=8); d.line([X(v) for v in o['back']],fill=(60,60,60),width=8); d.line([X(v) for v in o['neck']],fill=(20,120,60),width=8)
        d.line([X(o['jawjoint']),X(o['top']),X(o['nose']),X(o['snout']),X(o['gum'][0]),X(o['jawjoint'])],fill=(150,90,10),width=4); d.line([X(o['jawjoint']),X(o['chin']),X(o['jawlow']),X(o['jawjoint'])],fill=(150,90,10),width=4); d.ellipse([X(o['shoulder'])[0]-5,X(o['shoulder'])[1]-5,X(o['shoulder'])[0]+5,X(o['shoulder'])[1]+5],outline=(0,0,0))
        c=X(o['cm']); d.ellipse([c[0]-7,c[1]-7,c[0]+7,c[1]+7],fill=(0,0,0)); d.line([c,(c[0],oy)],fill=(0,0,0)); d.text((ox-600,oy-425),f"{name}: hips {o['hipL'][2]:.2f}  snout {np.round(o['snout'],2)}  mass centre {np.round(o['cm'],3)}",fill=(0,0,0))
    im.save(fn)
def rep(name,o):
    f=lambda L:f"thigh {L['thigh']:.0f} shank {L['shank']:.0f} meta {L['meta']:.0f} knee in {L['knee_inside']:.0f} ankle in {L['ankle_inside']:.0f} ok {L['ok']}"
    print(f"{name}: cm {np.round(o['cm'],3)} snout {np.round(o['snout'],2)} eye z {o['eye'][2]:.2f} chin {np.round(o['chin'],2)} head yaw {o['head_yaw']:.0f} tail tip {np.round(o['tail'][-1],2)}\n    L {f(o['legs'][0])}\n    R {f(o['legs'][1])}")
