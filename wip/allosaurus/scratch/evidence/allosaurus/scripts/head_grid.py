# overlay a mm grid on a figure. usage: head_grid.py in out x0 y0 x1 y1 outwidth mm_per_px ox oy signx signy step [rot_deg]
# (ox,oy) = pixel of the origin; mm = signx*(px-ox)*s , signy*(py-oy)*s
import sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
i,o=sys.argv[1:3]; x0,y0,x1,y1=[int(float(v)) for v in sys.argv[3:7]]; W=int(sys.argv[7]); s=float(sys.argv[8]); ox,oy=float(sys.argv[9]),float(sys.argv[10]); sx,sy=int(sys.argv[11]),int(sys.argv[12]); st=float(sys.argv[13])
im=Image.open(i).convert('RGB').crop((x0,y0,x1,y1)); k=W/(x1-x0); im=im.resize((W,int((y1-y0)*k))); D=ImageDraw.Draw(im,'RGBA')
def rng(a,b):
    lo,hi=min(a,b),max(a,b); return np.arange(np.ceil(lo/st)*st,hi+1e-6,st)
for m in rng(sx*(x0-ox)*s,sx*(x1-ox)*s):
    X=(sx*m/s+ox-x0)*k; b=abs(m/(st*5)-round(m/(st*5)))<1e-6; D.line([(X,0),(X,im.height)],fill=(255,0,0,150 if b else 60),width=1); 
    if b or st>=20: D.text((X+2,2),'%g'%m,fill=(200,0,0,255))
for m in rng(sy*(y0-oy)*s,sy*(y1-oy)*s):
    Y=(sy*m/s+oy-y0)*k; b=abs(m/(st*5)-round(m/(st*5)))<1e-6; D.line([(0,Y),(im.width,Y)],fill=(0,0,255,150 if b else 60),width=1)
    if b or st>=20: D.text((2,Y+1),'%g'%m,fill=(0,0,200,255))
im.save(o); print(o,im.size)
