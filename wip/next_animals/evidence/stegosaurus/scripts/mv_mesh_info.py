import numpy as np
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/maidment2015/u3d/'
z=np.load(D+'mesh_welded.npz')
for k in z.files: print(k,z[k].shape,z[k].dtype)
c=np.load(D+'cloud_lab.npy'); print('cloud_lab',c.shape,c.dtype,c[:3] if c.ndim>1 else c[:5])
r=np.load(D+'cloud_raw.npy'); print('cloud_raw',r.shape,r.dtype,r.min(0),r.max(0))
q=np.load(D+'comp_rows.npy'); print('comp_rows',q.shape,q.dtype); print(q[:4])
