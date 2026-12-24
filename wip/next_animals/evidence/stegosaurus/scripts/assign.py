import numpy as np,sys
from scipy.spatial import cKDTree
W=sys.argv[1]
d=np.load(W+'/mesh_welded.npz'); v,f,lab=d['v'],d['f'],d['lab']
c=np.load(W+'/cloud_raw.npy').astype(np.float64)
t=cKDTree(v); dist,i=t.query(c,k=1,workers=1)
print('dist to nearest decimated vertex (units) pct',np.percentile(dist,[50,90,99,100]))
l=lab[i]
np.save(W+'/cloud_lab.npy',l.astype(np.int16)); print(np.bincount(l)[:10], len(c))
