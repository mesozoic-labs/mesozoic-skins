import sys
from PIL import Image, ImageDraw
src,out,x0,y0,x1,y1,k,grid=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:9])
im=Image.open(src).convert('RGB').crop((int(x0),int(y0),int(x1),int(y1)))
im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
if grid>0:
    d=ImageDraw.Draw(im)
    g=int(grid)
    xs=range((int(x0)//g+1)*g,int(x1),g); ys=range((int(y0)//g+1)*g,int(y1),g)
    for x in xs:
        d.line([((x-x0)*k,0),((x-x0)*k,im.height)],fill=(0,160,255),width=1); d.text(((x-x0)*k+2,2),str(x),fill=(255,0,0))
    for y in ys:
        d.line([(0,(y-y0)*k),(im.width,(y-y0)*k)],fill=(0,160,255),width=1); d.text((2,(y-y0)*k+2),str(y),fill=(255,0,0))
im.save(out); print(im.size)
