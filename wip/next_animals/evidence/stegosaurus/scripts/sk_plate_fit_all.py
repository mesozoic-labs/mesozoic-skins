import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_plates_fig import seg
from scipy.spatial import cKDTree; from scipy.optimize import least_squares
from scipy import ndimage as nd; from skimage import measure
import json
S=load(False)
# plate -> (figure, component in left lateral view, component in right lateral view)
figs={'g078.png':{1:(4,13),2:(2,12),3:(3,11),4:(1,10)},'g079.png':{5:(1,6),6:(2,7)},'g080.png':{7:(3,23),8:(2,22),9:(1,21)},'g081.png':{10:(1,8),11:(2,7)},'g082.png':{12:(5,10),13:(4,13),15:(6,11)},'g083.png':{16:(1,12),17:(2,9),18:(3,8),19:(20,21)}}
bar={'g078.png':336.5,'g079.png':230.5,'g080.png':88,'g081.png':83,'g082.png':54.5,'g083.png':92}
res=20000; A0=list(range(-180,180,30))
def contour(m):
    m=nd.binary_fill_holes(m); c=max(measure.find_contours(np.pad(m,1).astype(float),0.5),key=len)-1; return c[:,::-1]
def resample(c,n):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False)
    return np.stack([np.interp(t,d,c[:,k]) for k in(0,1)],1)
out={}
sel=set(int(x) for x in sys.argv[1].split(','))
for fig,pls in figs.items():
    pls={k:v for k,v in pls.items() if k in sel}
    if not pls: continue
    im,lab,comps=seg(fig)
    for n,(cl,cr) in pls.items():
        r=PL[n]; P=S['V'][S['vr']==r]; o,f,u,nn=plane(P)
        T=S['V'][S['F'][S['fr']==r]]-o; tri=np.stack([T@f,T@u],-1)
        m,mn,h=raster(tri,res); so,_=outline(m,mn,h,res); so=resample(so,600)
        best=None; bm={1:9e9,-1:9e9}
        for side,c,mir in (('left',cl,1),('right',cr,1),('left',cl,-1),('right',cr,-1)):
            q=contour(lab==c); q=q*np.array([mir*(-1 if side=='left' else 1),-1]); q=resample(q,900).astype(float)
            q0=q.mean(0); a=lambda c:0.5*abs(np.dot(c[:,0],np.roll(c[:,1],1))-np.dot(c[:,1],np.roll(c[:,0],1)))
            s0=np.sqrt(a(so)/a(q)); ks=cKDTree(so)
            def tr(p,q=q,q0=q0): 
                cs,sn=np.cos(p[1]),np.sin(p[1]); return np.exp(p[0])*s0*((q-q0)@np.array([[cs,sn],[-sn,cs]]))+p[2:4]
            def cost(p):
                x=tr(p); d1=ks.query(x)[0]; d2=cKDTree(x).query(so)[0]; return np.r_[d1*np.sqrt(600/900),d2]*1e4
            for a0 in np.radians(A0):
                R=least_squares(cost,[0,a0,*so.mean(0)],loss='soft_l1',f_scale=30,max_nfev=40)
                e=np.sqrt(np.mean(np.minimum(cost(R.x),200)**2))
                bm[mir]=min(bm[mir],e)
                if best is None or e<best[0]: best=(e,side,c,np.exp(R.x[0])*s0,np.degrees(R.x[1]),R.x,mir)
        e,side,c,sc,rot,_,mir=best
        mmpx=50/bar[fig]
        out[n]=dict(mirror=mir,err_plain=bm[1],err_mirrored=bm[-1],shift=[float(x) for x in best[5][2:4]],fig=fig,side=side,comp=int(c),units_per_px=sc,rot=rot,err=e,mm_per_unit5=mmpx/sc)
        print(f'plate {n:2d} {fig} best view {side:5s} rot {rot:6.1f} deg  mirror {mir:+d} rms(1e-4 units=1mm) plain {bm[1]:.1f} mirrored {bm[-1]:.1f} mm/unit if bar=5cm: {mmpx/sc:.0f}, if 10 cm: {2*mmpx/sc:.0f}',flush=True)
json.dump(out,open(OUT+'plate_fit_%s.json'%sys.argv[2],'w'),indent=1)
