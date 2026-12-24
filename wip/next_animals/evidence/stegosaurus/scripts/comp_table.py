import numpy as np,sys
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
W=sys.argv[1]
d=np.load(W+'/mesh_welded.npz'); v,f,lab=d['v'],d['f'],d['lab']
sz=np.bincount(lab); o=np.argsort(-sz)
rows=[]
for r,k in enumerate(o):
    p=v[lab==k]
    if len(p)<4: continue
    try: h=p[ConvexHull(p).vertices]
    except Exception: h=p
    dm=pdist(h).max()
    q=p-p.mean(0); w,e=np.linalg.eigh(np.cov(q.T)); ext=np.ptp(q@e[:,::-1],axis=0)
    rows.append((r,k,len(p),dm,*ext,*p.mean(0),*p.min(0),*p.max(0)))
rows=np.array(rows); np.save(W+'/comp_rows.npy',rows)
S=12.
print('rank n maxlen(units) pca-ext  centroid(X,Y,Z)')
for r in rows[:242]:
    print(int(r[0]),int(r[2]),'%.4f'%r[3],'| %.4f %.4f %.4f'%tuple(r[4:7]),'| %.4f %.4f %.4f'%tuple(r[7:10]))
