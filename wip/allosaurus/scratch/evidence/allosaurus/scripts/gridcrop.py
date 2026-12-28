# crop an image, scale it and draw a coordinate grid in source pixels
import sys
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None
src,dst,x0,y0,x1,y1,s,step=sys.argv[1],sys.argv[2],*[float(v) for v in sys.argv[3:9]]
im=Image.open(src).convert('RGB').crop((int(x0),int(y0),int(x1),int(y1)))
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
d=ImageDraw.Draw(im)
import math
x=math.ceil(x0/step)*step
while x<x1:
    X=(x-x0)*s; d.line([(X,0),(X,im.height)],fill=(255,0,0) if (x/step)%5==0 else (255,170,170),width=1)
    d.text((X+2,2),str(int(x)),fill=(200,0,0)); x+=step
y=math.ceil(y0/step)*step
while y<y1:
    Y=(y-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(0,0,255) if (y/step)%5==0 else (170,170,255),width=1)
    d.text((2,Y+1),str(int(y)),fill=(0,0,200)); y+=step
im.save(dst); print(im.size)
