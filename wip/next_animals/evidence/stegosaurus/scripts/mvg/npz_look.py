import numpy as np
z=np.load('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/standing_bones_sophie.npz',allow_pickle=False)
for k in z.files: a=z[k]; print(k,a.dtype,a.shape, a.min(0) if a.dtype.kind=='f' and a.ndim==2 else (np.unique(a)[:70] if a.size<5e6 and a.dtype.kind!='f' and a.ndim==1 else ''))
