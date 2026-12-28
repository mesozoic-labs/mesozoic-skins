# teeth on the scan of maxilla USNM V8335: slices parallel to the tooth edge
import numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
d=np.load(B+'work_head/max.npz'); v=d['v']*1000; f=d['f']
X=-v[:,0]; Y=-v[:,1]; Z=v[:,2]   # X forward (snout +), Y: outer side +? , Z up
# labial edge of the bone, read from close-ups: x -> z
ex=np.array([-150,-112,-60,0,60,110,163]); ez=np.array([-62,-69,-75,-79,-79,-73,-64.])
e=np.interp(X,ex,ez); W=Z-e
def slice_at(w0):
    s=W-w0; a=s[f]; hit=(a.min(1)<0)&(a.max(1)>=0); segs=[]
    F=f[hit]; A=a[hit]
    for t,q in zip(F,A):
        p=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if (q[i]<0)!=(q[j]<0):
                k=q[i]/(q[i]-q[j]); p.append((X[t[i]]+k*(X[t[j]]-X[t[i]]),Y[t[i]]+k*(Y[t[j]]-Y[t[i]])))
        if len(p)==2: segs.append(p)
    return np.array(segs)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def comps(seg):
    P=np.round(seg.reshape(-1,2),3); u,inv=np.unique(P,axis=0,return_inverse=True); inv=inv.ravel(); n=len(u); a,b=inv[0::2],inv[1::2]
    k,l=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False); return [u[l==i] for i in range(k)]
for w0 in (-3,-6,-10,-15,-20,-25,-30,-35,-40):
    C=comps(slice_at(w0)); r=[]
    for c in C:
        if len(c)<8: continue
        q=c-c.mean(0); L=np.ptp(c[:,0]); 
        if L<4: continue
        ang=np.linspace(-40,40,81); w=[np.ptp(q@np.array([-np.sin(np.radians(t)),np.cos(np.radians(t))])) for t in ang]; t=ang[int(np.argmin(w))]
        ll=np.ptp(q@np.array([np.cos(np.radians(t)),np.sin(np.radians(t))])); r.append((c[:,0].mean(),ll,min(w),c[:,1].mean(),t))
    r.sort(reverse=True); print('%4d mm below edge:'%-w0,' | '.join('x%+.0f %.0fx%.0f y%+.0f a%+.0f'%q for q in r))
# deepest point per crown
for lo,hi in [(146,166),(126,146),(82,102),(42,68),(12,34),(-14,4),(-34,-14),(-57,-34),(-84,-58),(-104,-80),(-125,-100)]:
    s=(X>lo)&(X<hi)&(W<-2)
    if s.any():
        i=np.where(s)[0][np.argmin(W[s])]; print('tip in x %d..%d: x %.0f z %.0f y %.0f = %.0f mm below the edge'%(lo,hi,X[i],Z[i],Y[i],-W[i]))
