import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_model import *
from PIL import Image, ImageDraw
F={x:flesh(x) for x in XS}
im=Image.open(B+'work_head/g20/p29s.png').convert('RGB'); W,H=im.size; print(W,H)
s=.532; mx,cy=875,684; big=Image.new('RGB',(W+300,H+500),'white'); big.paste(im,(150,300)); im=big; D=ImageDraw.Draw(im)
P=lambda y,z:(150+mx-y/s, 300+cy-(z-190)/s)     # image left = animal's left
col={90:(150,150,255),65:(0,0,255),40:(0,150,0),10:(255,0,0),-45:(255,140,0)}
for x,c in col.items():
    for sg in (1,-1):
        D.line([P(sg*y,z) for y,z in F[x]],fill=c,width=4)
        if x>-45: D.line([P(sg*y,z) for y,z in jaw(x)],fill=c,width=2)
for x in (65,40):
    for sg in (1,-1): D.line([P(sg*a[0],a[1]) for a in S[x]],fill=(120,120,120),width=3)
for sg in (1,-1):
    e=EAR['centre']; c=P(sg*e[1],e[2]); D.ellipse([c[0]-15,c[1]-28,c[0]+15,c[1]+28],outline=(200,0,200),width=4)
im=im.crop((300,150,1750,1650)) if W>1200 else im
print(im.size); w=1000; im.resize((w,im.height*w//im.width)).save(B+'work_head/view_back.png')
