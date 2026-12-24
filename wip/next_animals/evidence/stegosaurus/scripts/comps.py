import numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W=sys.argv[1]
c=np.fromfile(W+'/mesh_0_coord.f64').reshape(-1,3); t=(np.fromfile(W+'/mesh_0_idx.u32',dtype=np.uint32)//3).reshape(-1,3).astype(np.int64)
# weld identical positions
key,inv=np.unique(np.round(c,7),axis=0,return_inverse=True); inv=inv.ravel()
t=inv[t]; v=key
used=np.unique(t); m=np.full(len(v),-1); m[used]=np.arange(len(used)); f=m[t]; v=v[used]
good=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); f=f[good]
n=len(v); g=coo_matrix((np.ones(len(f)*3),(np.r_[f[:,0],f[:,1],f[:,2]],np.r_[f[:,1],f[:,2],f[:,0]])),(n,n))
k,lab=connected_components(g,False)
sz=np.bincount(lab); o=np.argsort(-sz)
print('verts',n,'faces',len(f),'components',k); print(sz[o][:150])
np.savez(W+'/mesh_welded.npz',v=v,f=f,lab=lab)
