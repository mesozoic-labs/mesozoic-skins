"""Crop an image, enlarge it and draw a labelled pixel grid (labels are pixels of the ORIGINAL image).
usage: fos_grid.py in.png out.png x0 y0 x1 y1 zoom step [gamma]"""
import sys
from PIL import Image, ImageDraw, ImageOps
Image.MAX_IMAGE_PIXELS=None
f,o,x0,y0,x1,y1,z,st=sys.argv[1:9]
x0,y0,x1,y1,st=[int(float(v)) for v in (x0,y0,x1,y1,st)]; z=float(z)
im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS)
if len(sys.argv)>9: im=ImageOps.autocontrast(im,cutoff=float(sys.argv[9]))
d=ImageDraw.Draw(im)
for x in range((x0//st+1)*st,x1,st):
    X=(x-x0)*z; d.line([(X,0),(X,im.height)],fill=(0,200,255),width=1); d.text((X+2,2),str(x),fill=(255,0,0))
    d.text((X+2,im.height-12),str(x),fill=(255,0,0))
for y in range((y0//st+1)*st,y1,st):
    Y=(y-y0)*z; d.line([(0,Y),(im.width,Y)],fill=(0,200,255),width=1); d.text((2,Y+1),str(y),fill=(255,0,0))
    d.text((im.width-30,Y+1),str(y),fill=(255,0,0))
im.save(o); print(im.size)
