import numpy as np,sys
W=sys.argv[1]
c=np.fromfile(W+'/mesh_0_coord.f64').reshape(-1,3); i=np.fromfile(W+'/mesh_0_idx.u32',dtype=np.uint32)
print(c.shape,c.min(0),c.max(0),c.max(0)-c.min(0))
print('idx',i.min(),i.max(),(i%3).max(), i[:12])
t=(i//3).reshape(-1,3); used=np.unique(t); print('used verts',len(used), 'first/last',used[:5],used[-5:])
v=c[used]; print(v.min(0),v.max(0),v.max(0)-v.min(0))
u=np.unique(np.round(c,6),axis=0); print('unique verts',len(u))
e=np.linalg.norm(c[t[:,0]]-c[t[:,1]],axis=1); print('edge',np.percentile(e,[1,50,99]))
