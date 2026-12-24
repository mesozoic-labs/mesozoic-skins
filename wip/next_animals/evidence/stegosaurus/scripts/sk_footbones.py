"""Every piece of both feet in the scan: greatest length, box, place in the mount."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from scipy.spatial import ConvexHull
L=load(False); V,F,fr=L['V']*10000,L['F'],L['fr']; lo=V[:,2].min()
for r in np.unique(fr):
    if r<0: continue
    P=V[np.unique(F[fr==r])]
    if len(P)<12: continue
    c=P.mean(0)
    if c[2]-lo<230 and np.ptp(P[:,2])<200 and np.ptp(P[:,0])<260:
        H=P[ConvexHull(P).vertices]; D=np.linalg.norm(H[:,None]-H[None],axis=2); w,e=np.linalg.eigh(np.cov((P-c).T)); q=(P-c)@e
        print('piece %3d n %4d centre %s greatest length %4.0f box along own axes %s'%(r,len(P),c.round().astype(int),D.max(),np.ptp(q,axis=0)[::-1].round().astype(int)))
