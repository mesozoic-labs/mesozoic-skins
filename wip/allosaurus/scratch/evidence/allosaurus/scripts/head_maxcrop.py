# close-up orthographic renders of the maxilla scan with a mm grid. args: out right up mmpp x0 x1 y0 y1 (mm in the projected frame)
import sys, numpy as np, importlib.util
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
sp=importlib.util.spec_from_file_location('o',B+'scripts/head_ortho.py'); o=importlib.util.module_from_spec(sp); sp.loader.exec_module(o)
npz,out=sys.argv[1:3]; right=[float(v) for v in sys.argv[3].split(',')]; up=[float(v) for v in sys.argv[4].split(',')]; mm=float(sys.argv[5]); x0,x1,y0,y1=[float(v) for v in sys.argv[6:10]]
right=np.array(right)/np.linalg.norm(right); up=np.array(up)-np.dot(up,right)*right; up/=np.linalg.norm(up)
d=np.load(npz); v,f,uv,tex=d['v'],d['f'],d['uv'],d['tex']
P=v*1000@np.stack([right,up],1); c=P[f].mean(1); r=6
s=(c[:,0]>x0-r)&(c[:,0]<x1+r)&(c[:,1]>y0-r)&(c[:,1]<y1+r); f=f[s]; uv=uv[s]
used=np.unique(f); mp=np.zeros(len(v),int); mp[used]=np.arange(len(used))
gain=float(sys.argv[10]) if len(sys.argv)>10 else 1.0
img,zb,lo,hi,pad=o.render(v[used],mp[f],uv,np.clip(tex.astype(float)*gain,0,255).astype(np.uint8),right,up,mm,shade=0.8)
X=lambda x:(x-lo[0])/mm+pad; Y=lambda y:(hi[1]-y)/mm+pad
im=Image.fromarray(img); D=ImageDraw.Draw(im)
g=10
for x in np.arange(np.ceil(x0/g)*g,x1+.1,g):
    k=6 if x%50 else 14; D.line([(X(x),Y(y0)),(X(x),Y(y0)-k)],fill=(255,0,0),width=2); D.line([(X(x),Y(y1)),(X(x),Y(y1)+k)],fill=(255,0,0),width=2)
    if x%50==0: D.text((X(x)+3,Y(y1)+2),'%d'%x,fill=(255,0,0))
for y in np.arange(np.ceil(y0/g)*g,y1+.1,g):
    k=6 if y%50 else 14; D.line([(X(x0),Y(y)),(X(x0)+k,Y(y))],fill=(255,0,0),width=2)
    if y%50==0: D.text((X(x0)+16,Y(y)-6),'%d'%y,fill=(255,0,0))
im=im.crop((int(max(0,X(x0)-4)),int(max(0,Y(y1)-4)),int(min(im.width,X(x1)+4)),int(min(im.height,Y(y0)+4)))); im.save(out); print(out,im.size)
