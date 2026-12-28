# where head, tail and feet go when joints are moved to their limits, one group at a time
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_pose3 import *
UP=np.array([12,14.5,12,5.5,8.5,5,5,20]); DN=np.array([-4.5,-7.5,-5.5,-13,-9.5,-10.5,-10.5,-35.9])
base=dict(hip=1.703,feet=[(.052,.19,0),(.052,-.19,0)],meta=[13,13])
def neck(turns):   # turns against neutral, C9/C8 ... C2/skull; C9 slope 20 kept
    s=[20.]; 
    for t,(a,b) in zip(turns[:7],zip(NN[:-1],NN[1:])): s.append(s[-1]+(b-a)+t)
    g=s[-1]+(-18.6-0.0)+turns[7]; return np.array(s+[g])
def show(n,**k):
    p=dict(base); p.update(k); o=body(p); print(f"{n}: snout {np.round(o['snout'],2)} chin {np.round(o['chin'],2)} eye {np.round(o['eye'],2)} skull joint {np.round(o['neck'][-1],2)} tooth row {p.get('neck',STAND)[8]:.0f} yaw {o['head_yaw']:.0f} tail tip {np.round(o['tail'][-1],2)} cm {np.round(o['cm'],3)}"); return o
st=np.diff(np.r_[STAND[:8]-NN,STAND[8]+18.6]); print('standing turns',np.round(st,1)); show('standing')
show('neck up, skull as it stands',neck=neck(np.r_[UP[:7],st[7]])); show('neck up, skull up',neck=neck(UP)); show('neck down, skull as it stands',neck=neck(np.r_[DN[:7],st[7]])); show('neck down, skull down',neck=neck(DN)); show('skull down alone',neck=neck(np.r_[st[:7],DN[7]])); show('skull up alone',neck=neck(np.r_[st[:7],UP[7]]))
for y in (60,95,134.2): show('neck to the left %d'%y,neck_yaw=y)
o=show('neck 134 and back 21',neck_yaw=134.2,back_yaw=21)
# tail
def tail(yaw=None,up=None):
    k={}; 
    if yaw is not None: k['tail_yaw']=yaw
    if up is not None: k['tail_slope']=TS+np.cumsum(up)
    return k
n=np.arange(1,49); y=np.where(n<=15,5,3.5); show('tail sideways, all rig limits',**tail(y.astype(float))); show('tail sideways, half',**tail(y/2.)); u=np.where(n<=12,4,2.5).astype(float); show('tail up, half',**tail(None,u/2)); show('tail down, half',**tail(None,-np.where(n<=12,3,2.5)/2.)); show('tail up quarter',**tail(None,u/4)); show('tail down quarter',**tail(None,-np.where(n<=12,3,2.5)/4.))
# one leg in the air: shift of the mass centre when the left leg swings
mt=M['thigh']+M['shank']+M['meta']+M['toes']; print('one leg',mt,'kg =',round(100*mt/1318,1),'%')
def legcm(th,kn,an):
    sh=th-kn; me=sh+an; K=L1*np.sin(th*R); A=K+L2*np.sin(sh*R); T=A+L3*np.sin(me*R); z=-(L1*np.cos(th*R)+L2*np.cos(sh*R)+L3*np.cos(me*R))
    return (M['thigh']*(.45*K-.03)+M['shank']*(K+.4*(A-K))+M['meta']*(A+T)/2+M['toes']*(T+.12))/1318,T,z
s0=legcm(25,50.4,37.7)
for n_,a in (('standing',(25,50.4,37.7)),('thigh 83 forward, knee 110, ankle 60',(83,110,60)),('thigh 83 forward, knee 20, ankle 20',(83,20,20)),('thigh 40 back, knee 40, ankle 40',(-40,40,40)),('thigh 40 back, knee 135',(-40,135,60))):
    c,T,z=legcm(*a); print(n_,'mass centre moves',round(c-s0[0],3),'toe base x',round(T,2),'height above ground',round(1.703+z,2))
