# crop of a photograph with a coordinate grid in original pixels: python head_gridphoto.py in out x0 y0 x1 y1 zoom step
import sys
from PIL import Image, ImageDraw, ImageEnhance
f,o,x0,y0,x1,y1,z,s=sys.argv[1:9]; x0,y0,x1,y1,s=map(int,(x0,y0,x1,y1,s)); z=float(z)
im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); im=ImageEnhance.Brightness(im).enhance(1.5)
D=ImageDraw.Draw(im)
for x in range((x0//s+1)*s,x1,s): D.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(0,255,255) if x%(2*s)==0 else (0,130,130),width=1); D.text(((x-x0)*z+2,2),str(x),fill=(255,255,0))
for y in range((y0//s+1)*s,y1,s): D.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(0,255,255) if y%(2*s)==0 else (0,130,130),width=1); D.text((2,(y-y0)*z+2),str(y),fill=(255,255,0))
im.save(o); print(im.size)
