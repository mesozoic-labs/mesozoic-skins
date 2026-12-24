import json,sys
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFilter
f=json.load(open('fossils.json'))
T=Image.open('work_fossils/t138/holo_overview_600.png').convert('RGB')
name,x0,y0,x1,y1,z,out=sys.argv[1],*map(float,sys.argv[2:7]),sys.argv[7]
c=(int(x0),int(y0),int(x1),int(y1))
def crop():
    i=T.crop(c)
    g=ImageOps.autocontrast(i.convert('L').filter(ImageFilter.GaussianBlur(0.8)),cutoff=1)
    return g.resize((int(i.width*z),int(i.height*z)),Image.LANCZOS).convert('RGB')
A=crop();B=crop();d=ImageDraw.Draw(B);da=ImageDraw.Draw(A)
m=0.1388
for k,o in f['outlines'].items():
    if k.startswith('holotype_suckers_'+name):
        for p in o['points']:
            X=(597-p[1]/m-x0)*z; Y=(1387-p[0]/m-y0)*z
            d.ellipse([X-3,Y-3,X+3,Y+3],outline=(255,40,40))
for k,o in f['outlines'].items():
    if k.startswith('holotype_arm_'+name):
        P=[((597-p[1]/m-x0)*z,(1387-p[0]/m-y0)*z) for p in o['points']]
        d.line(P,fill=(40,200,255))
for D in (d,da):
    # 5 mm bar
    D.line([(10,20),(10+5/m*z,20)],fill=(255,255,0),width=3); D.text((12,24),'5 mm',fill=(255,255,0))
    for yy in range(int(y0)//20*20+20,int(y1),20): D.text((0,(yy-y0)*z-5),str(yy),fill=(255,255,0)); 
    for xx in range(int(x0)//20*20+20,int(x1),20): D.text(((xx-x0)*z-8,0),str(xx),fill=(255,255,0))
W=Image.new('RGB',(A.width+B.width+8,A.height),'white'); W.paste(A,(0,0)); W.paste(B,(A.width+8,0)); W.save(out); print(W.size)
