"""map.py OUT.png x0 x1 y0 y1 step: the land from above as shaded relief with the water in blue."""
import sys, numpy as np
from PIL import Image
import stage
out,x0,x1,y0,y1,d=sys.argv[1],*map(float,sys.argv[2:7])
x,y=np.arange(x0,x1,d),np.arange(y0,y1,d)
a,b=np.meshgrid(x,y)
z=(stage.height if hasattr(stage,"height") else stage.land)(a.ravel(),b.ravel()).reshape(a.shape)
gy,gx=np.gradient(z,d)
s=np.array([np.cos(np.deg2rad(25))*np.cos(np.deg2rad(80)),np.cos(np.deg2rad(25))*np.sin(np.deg2rad(80)),np.sin(np.deg2rad(25))])
k=float(sys.argv[7]) if len(sys.argv)>7 else 3
n=np.dstack([-k*gx,-k*gy,np.ones_like(z)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
l=(n@s).clip(0,1)*1.6
c=np.dstack([l*200,l*180,l*145])
c[z<stage.WATER]=(60,90,140)
im=Image.fromarray(c.clip(0,255).astype(np.uint8)[::-1]); print(im.size, z.min(), z.max()); im.save(out)
