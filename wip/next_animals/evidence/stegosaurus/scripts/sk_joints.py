"""Joint centres on the single bones of the scan (1 unit = 10 m). Everything printed in mm in the bone's own frame:
 a = long axis (up), m = toward the picture right of the front view (animal's left), f = forward part perpendicular to a."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from scipy.optimize import least_squares; import json
S=load(True); C,cr=S['C'],S['cr']; mm=1e4
def fr(rs):
    P=C[np.isin(cr,rs)]*mm; o=P.mean(0); w,e=np.linalg.eigh(np.cov((P-o).T)); a=e[:,2]; a=a if a[2]>0 else -a
    f=np.array([1.,0,0]); f-=a*(f@a); f/=np.linalg.norm(f); l=np.cross(a,f)   # l = left
    return P,o,f,l,a,np.stack([(P-o)@f,(P-o)@l,(P-o)@a],1)
def sphere(p,it=6,tr=0.25):
    m=np.ones(len(p),bool)
    for _ in range(it):
        A=np.c_[2*p[m],np.ones(m.sum())]; b=(p[m]**2).sum(1); x=np.linalg.lstsq(A,b,rcond=None)[0]; c=x[:3]; r=np.sqrt(x[3]+c@c)
        d=np.abs(np.linalg.norm(p-c,axis=1)-r); m=d<np.quantile(d,1-tr)
    return c,r,np.median(d[m]),m.sum()
def circle(q,it=6,tr=0.2):
    m=np.ones(len(q),bool)
    for _ in range(it):
        A=np.c_[2*q[m],np.ones(m.sum())]; b=(q[m]**2).sum(1); x=np.linalg.lstsq(A,b,rcond=None)[0]; c=x[:2]; r=np.sqrt(x[2]+c@c)
        d=np.abs(np.linalg.norm(q-c,axis=1)-r); m=d<np.quantile(d,1-tr)
    return c,r,np.median(d[m])
def profile(L,sel,ax=(0,2),n=60):
    """outer outline (convex hull vertices resampled) of selected points in plane ax"""
    from scipy.spatial import ConvexHull
    q=L[sel][:,ax]; h=ConvexHull(q); return q[h.vertices]
res={}
for name,r,med in (('femur R',5,+1),('femur L',27,-1)):
    P,o,f,l,a,L=fr([r]); L=L.copy(); med_y=L[:,1]*med    # + = toward the midline
    top=L[:,2].max(); bot=L[:,2].min(); print('\n',name,'length along axis',round(top-bot),'top',round(top),'bottom',round(bot),'medial reach',round(med_y.max()))
    for y0,z0 in ((60,320),(75,330),(90,330)):
        s=(med_y>y0)&(L[:,2]>z0)
        c,rad,e,n=sphere(L[s]); print('  head sphere (medial>%d, z>%d): centre f %.0f med %.0f a %.0f radius %.0f fit err %.1f  -> below top %.0f'%(y0,z0,c[0],c[1]*med,c[2],rad,e,top-c[2]))
    for nm,ya,yb in (('medial condyle',30,130),('lateral condyle',-110,-20)):
        s=(med_y>ya)&(med_y<yb)&(L[:,2]<bot+130)
        q=L[s]; 
        # distal and posterior surface only: points whose outward direction from the shaft faces down or back
        for zc in (70,90):
            t=(q[:,2]<bot+zc); h=profile(q,t); h=h[(h[:,1]<bot+zc-8)]
            c,rad,e=circle(h); print('  %-15s circle (lowest %d mm): centre f %.0f a %.0f radius %.0f err %.1f, lowest point a %.0f'%(nm,zc,c[0],c[1],rad,e,q[:,2].min()))
