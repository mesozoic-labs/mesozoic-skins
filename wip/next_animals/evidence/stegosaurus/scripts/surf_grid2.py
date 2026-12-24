# usage: surf_grid2.py in.jpg out.png x0 y0 x1 y1 zoom step [gamma]
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage import filters
f,o=sys.argv[1:3]; x0,y0,x1,y1,z,st=map(int,sys.argv[3:9]); g=float(sys.argv[9]) if len(sys.argv)>9 else 0.8
im=np.asarray(Image.open(f).convert('L')).astype(float)/255
im=filters.gaussian(im,0.7)
bg=filters.gaussian(im,45); im=np.clip(0.5+ (im-bg)*1.25+(bg-bg.mean())*0.35,0,1)**g
c=Image.fromarray((im[y0:y1,x0:x1]*255).astype('uint8')).resize(((x1-x0)*z,(y1-y0)*z),Image.BICUBIC).convert('RGB')
d=ImageDraw.Draw(c)
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for x in range((x0//st+1)*st,x1,st):
    d.line([((x-x0)*z,0),((x-x0)*z,c.height)],fill=(150,120,0),width=1); d.text(((x-x0)*z+2,1),str(x),fill=(0,255,255),font=ft)
for y in range((y0//st+1)*st,y1,st):
    d.line([(0,(y-y0)*z),(c.width,(y-y0)*z)],fill=(150,120,0),width=1); d.text((1,(y-y0)*z+1),str(y),fill=(0,255,255),font=ft)
c.save(o); print(c.size)
