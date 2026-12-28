"""One stride of a two-legged walk for Allosaurus, solved from the ground up (sagittal chain in a tilted leg plane).
x forward, y left, z up, m, degrees. Left foot lands at 0. Angles against the vertical: + = lower end ahead."""
import numpy as np, json, sys
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
R2D=180/np.pi
P=dict(L1=.675,L2=.695,L3=.325, zb=.065, toe=(.105,.147,.105), zt=(.042,.032,.0), pad=.055,   # joints; toe III pieces; height of the joints over the ground when flat
       H=1.615, bob=.018, S=2.05, T=1.60, D=.68, w=.14, yh=.165, com=.18,
       mid=.03,                      # toe base ahead of the hips at mid stance (0.34)
       yaw=3.0, roll=1.8, pitch=.7, clear=.06, surge=.010)
for a in sys.argv[1:]:
    if '=' in a:
        k,v=a.split('='); P[k]=float(v)
class W:
    def __init__(s,P):
        s.P=P; s.n=200; s.t=np.arange(s.n)/s.n
        D=P['D']; s.st=s.t<=D+1e-9
        # knots
        s.ks=np.array([0,.12,.24,.36,.48,.58,D]); s.kw=D+(1-D)*np.array([.2,.4,.6,.8])
    def body(s,t):
        P=s.P; c=lambda k,ph: np.cos(2*np.pi*k*(t-ph))
        mid=P['D']/2
        z=P['H']+P['bob']*c(2,mid)
        x=P['S']*t-P['surge']*np.sin(4*np.pi*(t-mid))   # slowest while one leg stands upright
        return x,z
    def roll(s,t):
        """pitch of the three toe III pieces while the foot rolls off (deg, + = front end down)"""
        D=s.P['D']; u=np.clip((t/D-np.array([.56,.70,.82])[:,None])/(np.array([1.10,1.10,1.10])-np.array([.56,.70,.82]))[:,None],0,1)
        e=u*u*(3-2*u); return np.array([72,58,40])[:,None]*e
    def stancefoot(s,t):
        """toe base place in the print (0 = flat place), rolling over the joints of toe III"""
        P=s.P; a=np.radians(s.roll(np.atleast_1d(t))); l=P['toe']; h=(P['zb'],)+tuple(P['zt'])
        # flat pieces
        seg=[(l[i],h[i+1]-h[i]) for i in range(3)]
        def turn(i): 
            x,z=seg[i]; return x*np.cos(a[i])+z*np.sin(a[i]), z*np.cos(a[i])-x*np.sin(a[i])
        X=sum(x for x,_ in seg); 
        x=X-sum(turn(i)[0] for i in range(3)); z=-sum(turn(i)[1] for i in range(3))
        land=np.clip(1-np.atleast_1d(t)/(.08*P['D']/.68),0,1)
        return x,z+.012*land**2
    def solve(s,v,t=None,full=False):
        P=s.P; D=P['D']; t=s.t if t is None else t
        nb=len(s.ks)+len(s.kw); beta=v[:nb]; X=v[nb:nb+4]; Z=v[nb+4:nb+8]
        kt=np.r_[s.ks,s.kw,1.0]; B=CubicSpline(kt,np.r_[beta,beta[0]],bc_type='periodic')(t%1)
        off=P['mid']+P['S']*D/2     # print, toe base, ahead of the hips' even course at landing
        on=t<=D
        fx,fz=s.stancefoot(np.clip(t,0,D))
        bx,bz=s.body(t)
        # swing: spline between the ends with matching speed
        e=1e-3
        x1,z1=[a[0] for a in s.stancefoot(D)]; x0,z0=[a[0] for a in s.stancefoot(D-e)]
        vx,vz=(x1-x0)/e,(z1-z0)/e
        l0,l1=s.stancefoot(0),s.stancefoot(e); wz=(l1[1][0]-l0[1][0])/e
        ks=np.r_[D,s.kw,1]
        xs=CubicSpline(ks,np.r_[x1,x1+(P['S']-x1)*X,P['S']],bc_type=((1,vx),(1,0.0)))
        zs=CubicSpline(ks,np.r_[z1,Z,l0[1][0]],bc_type=((1,vz),(1,wz)))
        px=np.where(on,fx,xs(np.clip(t,D,1))); pz=np.where(on,fz,zs(np.clip(t,D,1)))
        rx=off+px-bx; rz=pz-bz        # toe base seen from the hip, sagittal
        # tilt of the leg plane
        b=np.radians(B); ax=rx-P['L3']*np.sin(b); az=rz+P['L3']*np.cos(b)
        d=np.hypot(ax,az); L1,L2=P['L1'],P['L2']; far=(L1+L2)*.9985; dd=np.minimum(d,far)
        k=np.arccos(np.clip((L1*L1+L2*L2-dd*dd)/(2*L1*L2),-1,1)); dirn=np.arctan2(ax,-az)
        up=np.arccos(np.clip((L1*L1+dd*dd-L2*L2)/(2*L1*dd),-1,1)); th=dirn+up; sh=th-(np.pi-k)
        out=dict(t=t,thigh=th*R2D,shank=sh*R2D,meta=B,knee=(th-sh)*R2D,ankle=B-sh*R2D,rx=rx,rz=rz,px=px+off,pz=pz,over=np.clip(d-far,0,None),hipz=bz,hipx=bx)
        return out
    def toes(s,t,o):
        """pitch of the three toe pieces in the world: flat, roll-off, curled and raised again in the air"""
        D=s.P['D']; r=s.roll(np.clip(t,0,D)); u=np.clip((t-D)/(1-D),0,1)
        end=s.roll(np.array([D]))[:,0]
        kt=np.array([0,.18,.45,.75,1]); 
        mid=np.array([[end[0],62,38,6,-6],[end[1],66,46,12,-5],[end[2],62,48,16,-4]])
        air=np.array([CubicSpline(kt,m,bc_type=((1,(end[i]-s.roll(np.array([D-1e-3]))[i,0])/1e-3*(1-D)),(1,0)))(u) for i,m in enumerate(mid)])
        lay=np.array([-6,-5,-4])[:,None]*np.clip(1-t/(.09*D/.68),0,1)**2
        return np.where(t<=D,r+lay,air)
    def low(s,o):
        """lowest point of the sole over the ground"""
        P=s.P; a=np.radians(s.toes(o['t'],o)); l=P['toe']; h=(P['zb'],)+tuple(P['zt'])
        z=o['pz'].copy(); pts=[z-h[0]*np.cos(a[0]*.6)]
        for i in range(3):
            x_,z_=l[i],h[i+1]-h[i]; z=z+z_*np.cos(a[i])-x_*np.sin(a[i]); pts.append(z-(h[i+1] if i<2 else 0)*np.cos(a[i]))
        return np.min(pts,0)
    def cost(s,v):
        o=s.solve(v); n=s.n; D=s.P['D']; r=[]
        for k,wt in (('thigh',1.),('shank',.75),('meta',.45)):
            a=o[k]; acc=(np.roll(a,-1)-2*a+np.roll(a,1))*n*n/ (360*10); r.append(wt*acc/np.sqrt(n))
            j=(np.roll(acc,-1)-acc)*n/60; r.append(.35*wt*j/np.sqrt(n))
        r.append(o['over']*400)
        air=o['t']>D; u=(o['t']-D)/(1-D); arch=np.sin(np.pi*np.clip(u,0,1))**1.2
        r.append(np.where(air,np.clip(s.P['clear']*arch-s.low(o),0,None)*300,0)/3)
        r.append(np.clip(24-o['knee'],0,None)*.25); r.append(np.clip(18-o['ankle'],0,None)*.25)
        r.append(np.clip(o['knee']-95,0,None)*.2); r.append(np.clip(o['ankle']-88,0,None)*.2)
        i=np.arange(n)[(o['t']>.2)&(o['t']<.45)]; r.append((o['ankle'][i]-38)*.012); r.append([(o['meta'][0]-28)*.05])
        r.append(np.clip(-26-o['meta'],0,None)*np.where(o['t']<=D,.1,0))
        return np.concatenate([np.ravel(x) for x in r])
    def run(s):
        nb=len(s.ks)+len(s.kw)
        v0=np.r_[28,22,17,12,2,-12,-24, -14,12,32,34, .2,.48,.76,.95, .24,.22,.19,.12]
        f=least_squares(s.cost,v0,method='trf',max_nfev=200,x_scale=np.r_[np.ones(nb)*10,np.ones(4)*.1,np.ones(4)*.05]); s.v=f.x; return f
if __name__=='__main__':
    w=W(P); f=w.run(); o=w.solve(w.v); print('cost',round(f.cost,3),'nfev',f.nfev,'over',o['over'].max())
    t=w.t; toes=w.toes(t,o); low=w.low(o)
    print('  %   thigh shank  meta  knee ankle | toe1 toe2 toe3 | rx    toebase z  low')
    for i in range(0,w.n,10):
        print(f"{100*t[i]:4.0f} {o['thigh'][i]:6.1f}{o['shank'][i]:6.1f}{o['meta'][i]:6.1f}{o['knee'][i]:6.1f}{o['ankle'][i]:6.1f} |{toes[0][i]:5.0f}{toes[1][i]:5.0f}{toes[2][i]:5.0f} | {o['rx'][i]:6.3f} {o['pz'][i]:6.3f} {low[i]:6.3f}")
    print('ranges',{k:(round(o[k].min(),1),round(o[k].max(),1)) for k in ('thigh','shank','meta','knee','ankle')})
