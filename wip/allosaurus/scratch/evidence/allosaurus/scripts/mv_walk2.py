"""One stride of a two-legged walk for Allosaurus, solved from the ground up. Second version: frame by frame.
x forward, y left, z up, m, degrees. Left foot lands at 0. Angles against the vertical: + = lower end ahead of the upper end."""
import numpy as np, json, sys
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
R=np.pi/180
P=dict(L1=.675,L2=.695,L3=.325, zb=.065, t1=.105,t2=.147,t3=.105, h1=.042,h2=.032,h3=.0,
       H=1.615, bob=.018, S=2.0, T=1.50, D=.66, mid=.0, surge=.010, clear=.06, r1=46,r2=34,r3=20, N=100, land=28, ankmid=38, b50=12, b80=-4, b100=-24, hold=.02, kneemin=20)
def params(argv):
    q=dict(P)
    for a in argv:
        if '=' in a:
            k,v=a.split('='); q[k]=float(v)
    return q
class W:
    def __init__(s,P):
        s.P=P; s.n=int(P['N']); s.t=np.arange(s.n)/s.n; s.on=s.t<=P['D']+1e-9; s.ns=int(s.on.sum()); s.nw=s.n-s.ns
        s.seg=[(P['t1'],P['h1']-P['zb']),(P['t2'],P['h2']-P['h1']),(P['t3'],P['h3']-P['h2'])]
        t=s.t; m=P['D']/2
        s.hz=P['H']+P['bob']*np.cos(4*np.pi*(t-m)); s.hx=P['S']*t-P['surge']*np.sin(4*np.pi*(t-m))
        s.off=P['mid']+P['S']*m
        s.toe=s.toes(t); s.fx,s.fz=s.print_(t)
    def roll(s,t):
        D=s.P['D']; a=np.array([.55,.68,.80])[:,None]; b=np.array([1.06,1.08,1.10])[:,None]
        def e(u): u=np.clip(u,0,1); return u*u*(3-2*u)
        full=np.array([s.P['r1'],s.P['r2'],s.P['r3']])[:,None]
        return full*e((t/D-a)/(b-a))/e((1-a)/(b-a))
    def toes(s,t):
        t=np.atleast_1d(t); D=s.P['D']; r=s.roll(np.clip(t,0,D)); u=np.clip((t-D)/(1-D),0,1); e=1e-3
        kt=np.array([0,.2,.45,.75,1]); end=s.roll(np.array([D]))[:,0]; bef=s.roll(np.array([D-e]))[:,0]
        mid=np.array([[end[0],62,44,12,-6],[end[1],62,48,18,-5],[end[2],52,48,20,-4]])
        air=np.array([CubicSpline(kt,m,bc_type=((1,(end[i]-bef[i])/e*(1-D)),(1,0)))(u) for i,m in enumerate(mid)])
        lay=np.array([-6,-5,-4])[:,None]*np.clip(1-t/(.13*D),0,1)**2
        return np.where(t<=D+1e-9,r+lay,air)
    def print_(s,t):
        """place of the toe base while the foot stands, from its flat place"""
        a=s.roll(np.clip(t,0,s.P['D']))*R; X=sum(x for x,_ in s.seg)
        x=X-sum(l*np.cos(a[i])+h*np.sin(a[i]) for i,(l,h) in enumerate(s.seg)); z=s.P['zb']-0-sum(h*np.cos(a[i])-l*np.sin(a[i]) for i,(l,h) in enumerate(s.seg))-s.P['zb']
        return x, z+0 + .010*np.clip(1-t/(.13*s.P['D']),0,1)**2 - (z[0]*0)
    def stance(s,b):
        P=s.P; i=s.on; rx=s.off+s.fx[i]-s.hx[i]; rz=s.fz[i]-s.hz[i]
        ax=rx-P['L3']*np.sin(b*R); az=rz+P['L3']*np.cos(b*R); d=np.hypot(ax,az); L1,L2=P['L1'],P['L2']; far=(L1+L2)*.9990
        dd=np.minimum(d,far); k=np.arccos(np.clip((L1*L1+L2*L2-dd*dd)/(2*L1*L2),-1,1)); up=np.arccos(np.clip((L1*L1+dd*dd-L2*L2)/(2*L1*dd),-1,1))
        th=np.arctan2(ax,-az)+up; return th/R,(th-np.pi+k)/R,np.clip(d-far,0,None)
    def full(s,v):
        ns,nw=s.ns,s.nw; b=v[:ns]; th,sh,ov=s.stance(b); a=v[ns:].reshape(3,nw)
        return np.r_[th,a[0]],np.r_[sh,a[1]],np.r_[b,a[2]],ov
    def low(s,th,sh,me):
        P=s.P; z=s.hz-P['L1']*np.cos(th*R)-P['L2']*np.cos(sh*R)-P['L3']*np.cos(me*R); base=z.copy(); a=s.toe*R
        pts=[z-P['pad'] if 'pad' in P else z-P['zb']]
        for i,(l,h) in enumerate(s.seg):
            z=z+h*np.cos(a[i])-l*np.sin(a[i]); pts.append(z-(P['h1'],P['h2'],0)[i])
        return base,np.min(pts,0)
    def cost(s,v):
        P=s.P; th,sh,me,ov=s.full(v); n=s.n; r=[]
        for a,w in ((th,1.),(sh,.7),(me,.45)):
            acc=(np.roll(a,-1)-2*a+np.roll(a,1))*n*n; j=(np.roll(acc,-1)-acc)*n
            r+= [w*acc/4000/np.sqrt(n)*3, w*j/160000/np.sqrt(n)*3]
        r.append(ov*300)
        base,low=s.low(th,sh,me); u=np.clip((s.t-P['D'])/(1-P['D']),0,1); arch=np.sin(np.pi*u)**1.1
        r.append(np.where(s.on,0,np.clip(P['clear']*arch-low,0,None)*60))
        k=th-sh; an=me-sh
        r+= [np.clip(P['kneemin']-k,0,None)*.08,np.clip(18-an,0,None)*.05,np.clip(k-100,0,None)*.05,np.clip(an-92,0,None)*.05,np.clip(-8-th,0,None)*.05]
        i=(s.t>.18)&(s.t<.45); r.append((an[i]-P['ankmid'])*.006); r.append([(me[0]-P['land'])*.03])
        from scipy.interpolate import PchipInterpolator as Pc
        ref=Pc(np.array([0,.15,.5,.8,1.0001])*P['D'],[P['land'],P['land']-5,P['b50'],P['b80'],P['b100']])(np.clip(s.t[s.on],0,P['D']))
        r.append((me[s.on]-ref)*P['hold'])
        return np.concatenate([np.ravel(x) for x in r])
    def run(s):
        D=s.P['D']; t=s.t; kt=[0,.2*D,.5*D,.75*D,D,D+.25*(1-D),D+.5*(1-D),D+.78*(1-D),1]
        g=lambda y: CubicSpline(kt,y,bc_type='periodic')(t)
        me=g([28,24,13,0,-24,-30,8,32,28]); th=g([33,30,17,5,-3,8,30,38,33]); sh=g([10,-6,-25,-38,-50,-75,-55,-8,10])
        v0=np.r_[me[s.on],th[~s.on],sh[~s.on],me[~s.on]]
        f=least_squares(s.cost,v0,method='trf',max_nfev=60); s.v=f.x; s.f=f; return f
def show(w,step=5):
    th,sh,me,ov=w.full(w.v); base,low=w.low(th,sh,me); k,a=th-sh,me-sh; n=w.n
    print('cost',round(w.f.cost,3),'nfev',w.f.nfev,'over',round(float(ov.max()),4))
    print('  %   thigh  shank   meta |  knee  ankle | toe1 toe2 toe3 | hip z  toebase z  low')
    for i in range(0,n,max(1,int(n*step/100))):
        print(f"{100*w.t[i]:4.0f} {th[i]:6.1f} {sh[i]:6.1f} {me[i]:6.1f} | {k[i]:5.1f} {a[i]:6.1f} |{w.toe[0][i]:5.0f}{w.toe[1][i]:5.0f}{w.toe[2][i]:5.0f} | {w.hz[i]:.3f} {base[i]:6.3f} {low[i]:6.3f}")
    print({k_:(round(float(x.min()),1),round(float(x.max()),1)) for k_,x in (('thigh',th),('shank',sh),('meta',me),('knee',k),('ankle',a))})
if __name__=='__main__':
    w=W(params(sys.argv[1:])); w.run(); show(w)
    np.savez('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_move/walk.npz',v=w.v,P=json.dumps(w.P))
