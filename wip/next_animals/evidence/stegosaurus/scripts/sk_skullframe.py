"""Skull and jaw of the scan in their own symmetrical frame (mm): x forward along the skull, y left, z up; origin = middle of the two jaw joints on the quadrates."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *; from scipy.spatial import cKDTree; from scipy.optimize import least_squares; import json
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
def samp(r,n,cut=None):
    T=V[F[fr==r]]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(1); k=g.choice(len(T),n,p=a/a.sum()); u=g.random((n,2)); s=np.sqrt(u[:,:1]); P=(1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
    return P if cut is None else P[cut(P)]
def plane(P,yaw0,trim=.75):
    t=cKDTree(P); c=P.mean(0); Q=P[::max(1,len(P)//4000)]
    def nrm(p): a,b=p[:2]; n=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)]); return n
    def res(p):
        n=nrm(p); M=Q-2*((Q-c)@n-p[2])[:,None]*n; d=t.query(M)[0]; return d
    best=None
    for y in np.radians([yaw0-8,yaw0,yaw0+8]):
        for b in np.radians([-8,0,8]):
            p=np.array([y,b,0.]); 
            r=least_squares(lambda q:np.minimum(res(q*np.array([1,1,50.])),12),p/np.array([1,1,50.]),x_scale=.02,diff_step=1e-3); e=np.median(res(r.x*np.array([1,1,50.])))
            if best is None or e<best[0]: best=(e,r.x*np.array([1,1,50.]))
    n=nrm(best[1]); return n,c+n*best[1][2],best[0]
out={}
for r,nm,cut in ((11,'skull',lambda P:P[:,0]>2432),(28,'jaw',None)):
    P=samp(r,40000,cut); n,p0,e=plane(P,15); print(nm,'mirror normal',np.round(n,3),'median mismatch %.1f mm'%e)
    x=np.array([1.,0,0]); x-=n*(x@n); x/=np.linalg.norm(x); up=np.cross(x,n); out[r]=(p0,x,n,up)
np.savez(OUT+'skull_frames.npz',**{'%d_%s'%(r,k):v for r,t in out.items() for k,v in zip(('p','x','y','z'),t)})
L={}
for r in (11,28):
    p0,x,n,up=out[r]; q=V[vr==r]-p0; L[r]=np.c_[q@x,q@n,q@up]
    print(r,'box x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f'%(*[f(L[r][:,i]) for i in range(3) for f in (np.min,np.max)],))
def pic(r,right,up,box,res=2.4):
    p0,x,n,u=out[r]; W=np.zeros_like(V); W[vr==r]=L[r]; k=fr==r; im,inf=render(W,F[k],right,up,res,box=box,colors=np.full((k.sum(),3),205)); return grid(im,inf,20,1,fs=9)
a=[pic(11,(1,0,0),(0,0,1),(-200,200,-110,90)),pic(11,(-1,0,0),(0,0,1),(-200,200,-110,90)),pic(11,(1,0,0),(0,1,0),(-200,200,-100,100)),pic(28,(1,0,0),(0,0,1),(-200,200,-110,90)),pic(28,(1,0,0),(0,1,0),(-200,200,-100,100))]
b=[pic(11,(0,1,0),(0,0,1),(-100,100,-110,90)),pic(11,(0,-1,0),(0,0,1),(-100,100,-110,90)),pic(28,(0,1,0),(0,0,1),(-100,100,-110,90))]
W=a[0].size[0]+b[0].size[0]+6; H=sum(i.size[1]+6 for i in a); I=Image.new('RGB',(W,H),'white'); y=0
for i in a: I.paste(i,(0,y)); y+=i.size[1]+6
y=0
for i in b: I.paste(i,(a[0].size[0]+6,y)); y+=i.size[1]+6
I.save(OUT+'skull_frame.png'); print(I.size)
