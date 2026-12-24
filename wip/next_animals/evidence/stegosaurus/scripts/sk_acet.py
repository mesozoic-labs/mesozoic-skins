"""Acetabulum: height map of the hip block seen from below; find the cup (local maximum of z of the under surface) and fit a sphere."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *
from scipy import ndimage as ndi
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
m=fr==0; T=V[F[m]]
# sample the faces that look down
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1)/2; n/=np.maximum(2*a,1e-9)[:,None]
rng=np.random.default_rng(0); k=rng.choice(len(T),400000,p=a/a.sum()); u=rng.random((400000,2)); s=np.sqrt(u[:,:1]); P=(1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
res=5; x0,x1,y0,y1=-300,300,-520,520; W=int((x1-x0)/res); H=int((y1-y0)/res); Z=np.full((H,W),np.inf)
ix=((P[:,0]-x0)/res).astype(int); iy=((P[:,1]-y0)/res).astype(int); ok=(ix>=0)&(ix<W)&(iy>=0)&(iy<H); np.minimum.at(Z,(iy[ok],ix[ok]),P[ok,2])
Z[~np.isfinite(Z)]=np.nan
def fit(Q):
    A=np.c_[2*Q,np.ones(len(Q))]; c,*_=np.linalg.lstsq(A,(Q**2).sum(1),rcond=None); r=np.sqrt(c[3]+(c[:3]**2).sum()); d=np.linalg.norm(Q-c[:3],axis=1)-r; return c[:3],r,np.sqrt((d**2).mean())
for side,sg in (('R',-1),('L',1)):
    yy=np.arange(y0,y1,res)+res/2; xx=np.arange(x0,x1,res)+res/2
    print('side',side,'underside height z (mm); rows y, columns x'); ys=np.arange(120,440,30)*sg; xs=np.arange(-120,221,30)
    print('  y\\x '+' '.join('%4d'%x for x in xs))
    for y in ys:
        iy_=int((y-y0)/res); print('%5d '%y+' '.join('%4.0f'%np.nanmedian(Z[iy_-2:iy_+3,int((x-x0)/res)-2:int((x-x0)/res)+3]) for x in xs))
    for cx,cy,R in ((50,sg*250,70),(50,sg*250,90),(50,sg*250,110)):
        g=np.hypot(*(np.meshgrid(xx,yy)-np.array([cx,cy])[:,None,None]))<R; Q=np.c_[np.meshgrid(xx,yy)[0][g],np.meshgrid(xx,yy)[1][g],Z[g]]; Q=Q[np.isfinite(Q).all(1)]
        for it in range(6):
            c,r,e=fit(Q); d=np.abs(np.linalg.norm(Q-c,axis=1)-r); Q=Q[d<max(2.5*np.median(d),3)]
        print('   sphere R<%d: centre %s r %.0f rms %.1f n %d'%(R,np.round(c),r,e,len(Q)))
