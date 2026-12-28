# find the separate drawings on a Madsen 1976 plate, number them and list their boxes; find the scale bar
import sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ni
src,dst=sys.argv[1:3]; close=int(sys.argv[3]) if len(sys.argv)>3 else 3; minarea=int(sys.argv[4]) if len(sys.argv)>4 else 1500
im=Image.open(src).convert('L'); a=np.asarray(im); m=a<215
m2=ni.binary_closing(m,iterations=close); m2=ni.binary_fill_holes(m2)
lab,n=ni.label(m2); sl=ni.find_objects(lab); ar=ni.sum(m2,lab,range(1,n+1))
out=im.convert('RGB'); d=ImageDraw.Draw(out); k=0
for i,(s,A) in enumerate(zip(sl,ar)):
    y0,y1,x0,x1=s[0].start,s[0].stop,s[1].start,s[1].stop; w,h=x1-x0,y1-y0
    bar = w>80 and h<25 and w/h>6
    if A<minarea and not bar: continue
    k+=1; d.rectangle((x0,y0,x1,y1),outline=(255,0,0) if not bar else (0,160,0)); d.text((x0+2,y0+2),str(k),fill=(255,0,0))
    print(k,'BAR' if bar else '','x %d-%d y %d-%d w %d h %d area %d'%(x0,x1,y0,y1,w,h,A))
out.save(dst); print(out.size)
