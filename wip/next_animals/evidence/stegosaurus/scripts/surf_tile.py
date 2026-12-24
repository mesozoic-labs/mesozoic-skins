# gridded enlargement: img x0 y0 x1 y1 zoom step out
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
f,x0,y0,x1,y1,z,st,out=sys.argv[1:9]; x0,y0,x1,y1,st=map(int,(x0,y0,x1,y1,st)); z=float(z)
im=Image.open(f).convert('L').crop((x0,y0,x1,y1)); im=ImageOps.autocontrast(im,cutoff=1).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS).convert('RGB'); d=ImageDraw.Draw(im); ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
for x in range((x0//st+1)*st,x1,st): d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(255,120,120)); d.text(((x-x0)*z+2,1),str(x),fill=(0,0,255),font=ft)
for y in range((y0//st+1)*st,y1,st): d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(255,120,120)); d.text((1,(y-y0)*z+1),str(y),fill=(0,0,255),font=ft)
im.save(out); print(im.size)
