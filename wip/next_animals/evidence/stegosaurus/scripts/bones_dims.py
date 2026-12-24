import numpy as np,sys
from scipy.spatial import ConvexHull
W=sys.argv[1]
c=np.load(W+'/cloud_raw.npy').astype(np.float64); l=np.load(W+'/cloud_lab.npy'); rows=np.load(W+'/comp_rows.npy')
r2l=rows[:,1].astype(int)
def pts(r): return c[l==r2l[r]]
def pca(p):
    q=p-p.mean(0); w,e=np.linalg.eigh(np.cov(q.T)); return p.mean(0),e[:,::-1]
def slice_dims(p,o,E,t,th):
    q=(p-o)@E; s=q[np.abs(q[:,0]-t)<th][:,1:]
    if len(s)<10: return None
    h=ConvexHull(s); per=h.area
    # min and max caliper width
    H=s[h.vertices]; an=np.linspace(0,np.pi,180,endpoint=False); wd=[np.ptp(H@np.array([np.cos(a),np.sin(a)])) for a in an]
    return per,min(wd),max(wd),h.volume,len(s)
def report(r,name):
    p=pts(r); o,E=pca(p); q=(p-o)@E; L=np.ptp(q[:,0]); lo=q[:,0].min()
    print(f'{name}: axis length {L:.5f}, w {np.ptp(q[:,1]):.5f}, t {np.ptp(q[:,2]):.5f}')
    out=[]
    for fr in (0.03,0.06,0.1,0.2,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.8,0.9,0.94,0.97):
        d=slice_dims(p,o,E,lo+fr*L,0.0004)
        if d: out.append((fr,*d))
    for x in out: print('   at %.2f  girth %.5f  min %.5f  max %.5f  n%d'%(x[0],x[1],x[2],x[3],x[5]))
    return L
for r,n in ((5,'femur R (868; prox w 258, dist w 231, mid circ 347, mid w 127)'),(27,'femur L (857; 252, 240, 337, 123)'),(19,'humerus R (450; prox w 305, min circ 280, min w 101, dist w 160)'),(43,'ulna R (412; mid w 65, min circ 180, dist w 51, prox w 156)'),(59,'radius R (312; min w 56, min circ 159, dist w 112, prox w 104)')):
    report(r,n)
