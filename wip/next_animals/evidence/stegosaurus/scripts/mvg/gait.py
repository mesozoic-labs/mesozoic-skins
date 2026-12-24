"""One stride of a slow walk of NHMUK PV R36730: footfalls, balance, body motion, joint angles (own code).
x forward, y to the animal's left, z up, metres, degrees; time t = share of a stride, 0 = left hind foot lands."""
import numpy as np, json, sys
from math import pi
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
from reach import two
P=dict(S=1.20,T=2.0,Dh=.74,Df=.70,phase=dict(LH=0.,LF=.23,RH=.5,RF=.73),
  W=1.34, hipy=.259, shy=.28, hip0=1.48, sh0=.842,
  hip=1.435, sh=.810, bobh=.020, bobs=.018, th=.37, ts=.585,   # mean heights, half range, time of the highest place after LH lands / of the shoulders
  roll=2.0, yaw=2.5, hy=.21, fy=.285,                          # prints beside the midline
  ahead_h=.385, ahead_f=.385, blade=.035, com=.42, comz=1.30, m=1676.,
  l1=.767,l2=.520, ha=(-.048,.145), hr=.060, u1=.355,u2=.3845, fa=(-.020,.115), fr=.060)
def foot_pitch(q,D,land,up,peak,flat=.10,rise=.62):
    """pitch of the sole (heel up +) against time q since landing (share of the stride)"""
    if q<=D:
        s=q/D
        if s<flat: return land*(1-s/flat)
        if s<rise: return 0.
        u=(s-rise)/(1-rise); return up*(u*u*(3-2*u)*.35+.65*u**2.2)
    s=(q-D)/(1-D)
    k=[(0,up),(.18,peak),(.5,.35*peak),(.8,land*1.1),(1,land)]
    x=[a for a,_ in k]; y=[b for _,b in k]
    # smooth cubic (monotone pieces)
    from scipy.interpolate import PchipInterpolator
    return float(PchipInterpolator(x,y)(s))
def path(q,D,S,ahead,clear):
    """toe-joint position relative to the mean upper joint (x) and extra height, q since landing"""
    if q<=D: return ahead-S*q,0.
    s=(q-D)/(1-D); x0=ahead-S*D; e=s*s*s*(10-15*s+6*s*s)      # ground speed 0 at both ends (moves with the ground)
    xg=x0+ (ahead+S*(1-D)-x0)*e                                # in ground coordinates from lift-off
    x=xg-S*(q-D)
    z=clear*(np.sin(pi*s**.85))**1.0
    return x,z
def com_sway(P,n=400):
    t=np.arange(n)/n; feet={}
    for k,off in P['phase'].items():
        hind=k[1]=='H'; D=P['Dh'] if hind else P['Df']; q=(t-off)%1
        s=np.where(q<=D,q/D,np.nan); w=np.where(np.isnan(s),0,np.clip(np.minimum(s/.22,(1-s)/.22),0,1)*(1-.12*np.sin(pi*np.nan_to_num(s))**4))
        x=(0 if hind else P['W'])+(P['ahead_h'] if hind else P['ahead_f'])-P['S']*q
        y=(P['hy'] if hind else P['fy'])*(1 if k[0]=='L' else -1); feet[k]=(w,x,y)
    sh=1-P['com']/P['W']
    F={k:feet[k][0].copy() for k in feet}
    for _ in range(300):                                       # scale hind and fore group so that the mean share fits the centre of mass, sum = 1 at each moment
        tot=sum(F.values()); F={k:F[k]/tot for k in F}
        mx=np.mean(sum(F[k]*feet[k][1] for k in F)); 
        h=np.mean(F['LH']+F['RH']); 
        g=np.exp(-.5*(P['com']-mx)); 
        for k in F: F[k]=F[k]*(g if k[1]=='H' else 1/g)
    tot=sum(F.values()); F={k:F[k]/tot for k in F}
    cx=sum(F[k]*feet[k][1] for k in F); cy=sum(F[k]*feet[k][2] for k in F)
    om=2*pi/P['T']; g=9.81; H=P['comz']; k=np.fft.fftfreq(n,1/n)
    def solve(c): 
        C=np.fft.fft(c); return np.real(np.fft.ifft(C/(1+(k*om)**2*H/g)))
    return t,F,cx,cy,solve(cx),solve(cy)
def body(t,P,sy):
    """hip / shoulder heights and places at time t"""
    z1=P['hip']+P['bobh']*np.cos(4*pi*(t-P['th'])); z2=P['sh']+P['bobs']*np.cos(4*pi*(t-P['ts']))
    roll=P['roll']*np.cos(2*pi*(t-P['th']))                    # + = left side higher at mid support of the left hind foot
    rolls=P['roll']*.8*np.cos(2*pi*(t-P['ts']))
    yaw=P['yaw']*np.cos(2*pi*(t-.0))                           # + = left hip ahead when the left hind foot lands (turn to the right)
    return z1,z2,roll,rolls,yaw
def limb(t,P,k,sy=0.):
    side=1 if k[0]=='L' else -1; hind=k[1]=='H'; D=P['Dh'] if hind else P['Df']; q=(t-P['phase'][k])%1
    z1,z2,r1,r2,yaw=body(t,P,sy)
    if hind:
        x,zc=path(q,D,P['S'],P['ahead_h'],.075); ph=np.radians(foot_pitch(q,D,-6,42,50)); ax,az=P['ha']; ref=P['hr']
        jx=side*P['hipy']*np.sin(np.radians(yaw)); jz=z1+side*P['hipy']*np.sin(np.radians(r1)); l=(P['l1'],P['l2']); bend=1
    else:
        x,zc=path(q,D,P['S'],P['ahead_f'],.085); ph=np.radians(foot_pitch(q,D,-6,40,58)); ax,az=P['fa']; ref=P['fr']
        b=P['blade']*np.cos(2*pi*(q-0.02)*1.0) ; jx=b+side*P['shy']*np.sin(np.radians(-.6*yaw))*-1; jz=z2+side*P['shy']*np.sin(np.radians(r2)); l=(P['u1'],P['u2']); bend=-1
    wx=ax*np.cos(ph)+az*np.sin(ph); wz=-ax*np.sin(ph)+az*np.cos(ph)
    refz=ref+zc
    if ph<0 and q<=D: refz=ref                              # lands on the rear edge of the sole
    a=two(l[0],l[1],x+wx-jx,refz+wz-jz,bend)
    return dict(q=q,down=q<=D,x=x,z=refz-ref,pitch=np.degrees(ph),up=a[0] if a else np.nan,low=a[1] if a else np.nan,inn=a[2] if a else np.nan,
      meta=np.degrees(np.arctan2(-wx,wz)),jx=jx,jz=jz,ank=(x+wx,refz+wz))
def check(P,n=200):
    out={}
    for k in('LH','LF'):
        A=[limb(i/n,P,k) for i in range(n)]
        inn=np.array([a['inn'] for a in A]); up=np.array([a['up'] for a in A]); out[k]=(np.isnan(inn).sum(),np.nanmin(inn),np.nanmax(inn),np.nanmin(up),np.nanmax(up))
    return out
if __name__=='__main__':
    print(check(P))
    t,F,cx,cy,X,Y=com_sway(P); print('hind share',np.mean(F['LH']+F['RH']),'sway of the centre of mass +-',Y.max(),'left most at',t[Y.argmax()],'cop y',cy.min(),cy.max(),'fore-aft',X.min(),X.max())
