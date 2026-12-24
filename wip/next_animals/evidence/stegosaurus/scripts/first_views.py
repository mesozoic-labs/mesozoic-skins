import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np; from splat import *; from PIL import Image
W=sys.argv[1]
c=np.fromfile(W+'/mesh_0_coord.f64').reshape(-1,3)
c=np.unique(np.round(c,6),axis=0).astype(np.float64); np.save(W+'/cloud_raw.npy',c.astype(np.float32))
X,Y,Z=np.eye(3)
res=2600
for nm,u,v,d in(('yz_from_x',Y,Z,X),('yz_from_mx',-Y,Z,-X),('xz_from_y',-X,Z,Y),('xz_from_my',X,Z,-Y),('top',Y,-X,Z)):
    a=c@u; b=c@v
    zz,ii=zbuf(c,u,v,d,a.min()-.005,a.max()+.005,b.min()-.005,b.max()+.005,res)
    zz,ii=fill(zz,ii,1); Image.fromarray(shade(zz,res)).save(f'{W}/view_{nm}.png'); print(nm,zz.shape)
