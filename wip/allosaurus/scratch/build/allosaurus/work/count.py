"""count.py FORM.npz: where the triangles of the hide lie."""
import sys; sys.path[:0]=["/home/user/mesozoic-skins/tools","/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
from adult import head_frame
d=np.load(sys.argv[1]); v,f=d["hide_v"].astype(float),d["hide_f"]; m=v[f].mean(1); y=np.abs(m[:,1]); x,z=m[:,0],m[:,2]
h=head_frame().back(m)[:,0]
parts=[("head",h>-40),("neck",(x>1500)),("hand",(z<1090)&(x>1080)&(y>0)&(x<1450)&(y<420)&(z>640)),("arm",(x>940)&(z<1480)&(y>60)&(x<1420)&(z<1400)),("foot",z<384),("shank",z<1020),("tail end",x<-2400),("tail",x<-620),("trunk",x>-1e9)]
area=0.5*np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
left=np.ones(len(f),bool)
for n,k in parts:
    k=k&left; left&=~k; print(f"{n:9} {k.sum():8,} triangles, {area[k].sum()/1e6:6.2f} m2, mean edge {np.sqrt(area[k].mean()/0.433):.1f} mm")
print("area", area.sum()/1e6)
