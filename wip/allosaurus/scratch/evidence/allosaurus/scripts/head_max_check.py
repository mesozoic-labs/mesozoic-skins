# are the lengths of the scanned maxilla V8335 taken along the bone? compare box, main axes, and the direction of the tooth row
import numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_head/'
v=np.load(B+'max.npz')['v']*1000
print('box',np.round(np.ptp(v,axis=0),1))
c=v-v.mean(0); w,E=np.linalg.eigh(np.cov(c[::20].T)); E=E[:,::-1]; q=c@E; print('main axes',np.round(np.ptp(q,axis=0),1),'first axis',np.round(E[:,0],3))
# greatest straight distance between any two points (hull)
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist,squareform
h=v[ConvexHull(v[::5]).vertices*5]; D=squareform(pdist(h)); i,j=np.unravel_index(D.argmax(),D.shape); print('greatest distance %.1f'%D.max(),np.round(h[i],1),np.round(h[j],1))
X=-v[:,0]; Y=v[:,1]; Z=v[:,2]
print('x from %.1f to %.1f'%(X.min(),X.max()))
# lower edge of the outer face along x in the frame used for the sections
lo=[]
for x in np.arange(X.min()+10,X.max()-5,15):
    m=abs(X-x)<2; k=Z[m]; j=k.argmin(); lo.append((x-X.min(),Y[m][j],k.min()))
lo=np.array(lo); print(np.round(lo,0).astype(int).tolist())
n=(lo[:,0]>40)&(lo[:,0]<330); p=np.polyfit(lo[n,0],lo[n,1],1); r=np.polyfit(lo[n,0],lo[n,2],1); print('tooth row runs %.1f deg sideways, %.1f deg up or down against the x axis'%(np.degrees(np.arctan(p[0])),np.degrees(np.arctan(r[0]))))
