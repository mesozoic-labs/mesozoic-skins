import sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
import body
from adult import head_frame
from sculptkit import surface
from sculptkit.field import Field
rows, n = body.cuts()
skull = head_frame()
v, f = body.closed(rows)
# folded places of the loft: normals of neighboring triangles that turn by more than 90 degrees
from sculptkit import mesh
c = v[f]; nn = np.cross(c[:,1]-c[:,0], c[:,2]-c[:,0]); nn /= np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
e, _ = mesh.edges(f, len(v))
cos = (nn[e[:,4]]*nn[e[:,5]]).sum(1)
bad = e[cos < 0.2]
p = skull.back(v[bad[:,0]])
print(len(bad), 'edges with a hard turn'); 
for q in p[p[:,1]>=0][::max(1,len(p)//40)]: print(np.round(q))
f1 = Field(1.0); body.add(f1)
h, ht = surface.carve(f1, (2150, -200, 2050), (2420, 200, 2330), 5.0)
q = skull.back(h)
out = q[np.abs(q[:,1]) > 143]
print('beyond 143:', len(out)); print(np.round(out[:20]))
