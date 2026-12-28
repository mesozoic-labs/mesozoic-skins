"""Shape of the recommended animal from tables alone. Works on the recommendation block of skeleton.json or of evidence.json (same names of the tables)."""
import json, math
import numpy as np
from math import gamma
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
N=2.25
class Animal:
    def __init__(self,body,head,n=N):
        self.b=body; self.h=head; self.n=n
        st=sorted(body['body_stations'],key=lambda s:s['x']); self.X=np.array([s['x'] for s in st])
        self.T={k:np.array([s[k] for s in st],float) for k in('top','bottom','half_width','widest_at_z')}
        self.neck=body['neck_slices']['slices']; self.limbs=body['limb_slices']
    # ---- trunk and tail
    def sec(self,x): return [np.interp(x,self.X,self.T[k]) for k in('top','bottom','half_width','widest_at_z')]
    def in_trunk(self,P):
        x,y,z=P.T; t,b,w,c=self.sec(x); h=np.where(z>=c,t-c,c-b)
        ok=(x>=self.X[0])&(x<=self.X[-1])&(h>0)&(w>0)
        q=np.full(len(x),9.); q[ok]=(np.abs(y[ok])/w[ok])**self.n+(np.abs(z[ok]-c[ok])/h[ok])**self.n
        return q<=1
    # ---- neck: slices square to the axis
    def in_neck(self,P):
        s=self.neck; C=np.array([q['centre'] for q in s],float); U=np.array([q['top_point'] for q in s],float); B=np.array([q['bottom_point'] for q in s],float); W=np.array([q['half_width'] for q in s])
        hit=np.zeros(len(P),bool)
        for i in range(len(s)-1):
            # share t between slice i and i+1 so that the point lies in the plane spanned there (side view, 12 steps are enough)
            a0,a1,b0,b1=U[i],U[i+1],B[i],B[i+1]
            lo=np.zeros(len(P)); hi=np.ones(len(P))
            def side(t):
                u=a0+(a1-a0)*t[:,None]; v=b0+(b1-b0)*t[:,None]; d=u-v; return d[:,0]*(P[:,2]-v[:,2])-d[:,2]*(P[:,0]-v[:,0])
            f0=side(lo); f1=side(hi); inside=(f0*f1<=0)
            for _ in range(14):
                m=(lo+hi)/2; fm=side(m); g=(fm*f0>0); lo=np.where(g,m,lo); hi=np.where(g,hi,m)
            t=(lo+hi)/2; u=a0+(a1-a0)*t[:,None]; v=b0+(b1-b0)*t[:,None]; L=np.linalg.norm(u-v,axis=1); r=((P-v)*(u-v)).sum(1)/L/L; w=W[i]+(W[i+1]-W[i])*t
            c=.44  # widest a little below the vertebrae
            h=np.where(r>c,(1-c),c); q=(np.abs(P[:,1])/w)**self.n+(np.abs(r-c)/h)**self.n; hit|=inside&(q<=1)
        return hit
    # ---- head: skin_grid in head frame
    def head_to_world(self,p,down=None):
        hp=self.b['head_placement']; a=math.radians(hp['snout_down_deg'] if down is None else down); j=np.array(hp['joint_ball_in_head_frame_mm'],float); q=(np.asarray(p,float)-j)/1000; o=np.array(hp['joint_ball_here'])
        return np.stack([o[0]+q[...,0]*math.cos(a)+q[...,2]*math.sin(a),o[1]+q[...,1],o[2]-q[...,0]*math.sin(a)+q[...,2]*math.cos(a)],-1)
    def world_to_head(self,P):
        hp=self.b['head_placement']; a=math.radians(hp['snout_down_deg']); j=np.array(hp['joint_ball_in_head_frame_mm'],float); d=P-np.array(hp['joint_ball_here'])
        return np.stack([1000*(d[:,0]*math.cos(a)-d[:,2]*math.sin(a))+j[0],1000*d[:,1]+j[1],1000*(d[:,0]*math.sin(a)+d[:,2]*math.cos(a))+j[2]],-1)
    def in_head(self,P,behind=0):
        g=self.h['skin_grid']; x=np.array(g['x'],float); z=np.array(g['z'],float); U=np.array([[q if q is not None else 0 for q in r] for r in g['upper']],float); L=np.array([[q if q is not None else 0 for q in r] for r in g['lower']],float); W=np.maximum(U,L)
        o=np.argsort(x); x=x[o]; W=W[o]; oz=np.argsort(z); z=z[oz]; W=W[:,oz]
        from scipy.interpolate import RegularGridInterpolator as R
        f=R((x,z),W,bounds_error=False,fill_value=0); h=self.world_to_head(P); w=f(h[:,[0,2]]); return (np.abs(h[:,1])<w)&(h[:,0]>behind)
    # ---- limbs
    def in_seg(self,P,k,n=2.1,side=1):
        L=self.limbs[k]; a=np.array(L['from_joint'],float); c=np.array(L['to_joint'],float); Q=P.copy(); Q[:,1]*=side; H=np.linalg.norm(c-a); ax=(c-a)/H; t=(Q-a)@ax/H
        s=[q['at'] for q in L['slices']]; g=lambda kk: np.interp(t,s,[q[kk] for q in L['slices']]); fd=np.array(L['front_direction'],float); v=Q-(a+t[:,None]*(c-a)); f=v@fd; o=v[:,1]
        Fq=np.where(f>=0,g('front'),g('rear')); O=np.where(o>=0,g('outer'),g('inner')); return (t>=s[0])&(t<=s[-1])&((np.abs(f)/Fq)**n+(np.abs(o)/O)**n<=1)
def grid(lo,hi,d):
    ax=[np.arange(a+d/2,b,d) for a,b in zip(lo,hi)]; return np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
def props(P,d,rho,about=None):
    m=rho*d**3; M=m*len(P); c=P.mean(0); q=P-c; I=np.array([[np.sum(q[:,1]**2+q[:,2]**2),-np.sum(q[:,0]*q[:,1]),-np.sum(q[:,0]*q[:,2])],[0,np.sum(q[:,0]**2+q[:,2]**2),-np.sum(q[:,1]*q[:,2])],[0,0,np.sum(q[:,0]**2+q[:,1]**2)]])*m; I=I+np.triu(I,1).T+np.eye(3)*M*d*d/6
    return dict(volume=len(P)*d**3,mass=M,centre=c,inertia=I)
def join(L):
    M=sum(l['mass'] for l in L); c=sum(l['mass']*np.asarray(l['centre']) for l in L)/M; I=np.zeros((3,3))
    for l in L:
        r=np.asarray(l['centre'])-c; I+=l['inertia']+l['mass']*(r@r*np.eye(3)-np.outer(r,r))
    return dict(mass=M,centre=c,inertia=I,volume=sum(l['volume'] for l in L))
def scaled(p,m):
    s=m/p['mass']; return dict(p,mass=m,inertia=p['inertia']*s)
if __name__=='__main__':
    S=json.load(open(F+'skeleton.json'))['recommendation']; H=json.load(open(F+'head.json'))['recommendation']; A=Animal(S,H)
    d=.012
    P=grid((-4.93,-.40,.95),(1.5,.40,2.12),d*1.3); m=A.in_trunk(P); T=P[m]
    for n,lo,hi,r in(('tail',-9,-.29,1060),('hip',-.29,.28,1060),('chest',.28,9,740)): q=props(T[(T[:,0]>=lo)&(T[:,0]<hi)],d*1.3,r); print(n,round(q['volume'],4),round(q['mass'],1),q['centre'].round(3),np.diag(q['inertia']).round(1))
    P=grid((1.4,-.22,1.4),(2.35,.22,2.35),d); q=props(P[A.in_neck(P)],d,930); print('neck',round(q['volume'],4),round(q['mass'],1),q['centre'].round(3),np.diag(q['inertia']).round(2))
    P=grid((2.15,-.2,1.75),(2.95,.2,2.35),d/1.5); q=props(P[A.in_head(P)],d/1.5,990); print('head',round(q['volume'],4),round(q['mass'],1),q['centre'].round(3),np.diag(q['inertia']).round(2))
    for k,b in(('thigh',((-.35,-.05,.95),(.5,.40,2.0))),('shank',((-.2,.05,.38),(.5,.35,1.22))),('metatarsus',((-.2,.05,.03),(.2,.35,.5))),('upper_arm',((1.0,.1,1.2),(1.45,.35,1.55))),('forearm',((1.0,.15,1.0),(1.3,.35,1.4)))):
        P=grid(b[0],b[1],d/1.5); g=A.in_seg(P,k); q=props(P[g],d/1.5,1060); ex=props(P[g&~A.in_trunk(P)],d/1.5,1060); print(k,round(q['volume'],4),round(q['mass'],1),q['centre'].round(3),np.diag(q['inertia']).round(3),'outside the trunk',round(ex['mass'],1),ex['centre'].round(3))
