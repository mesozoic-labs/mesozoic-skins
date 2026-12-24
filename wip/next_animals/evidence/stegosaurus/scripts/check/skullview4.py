import numpy as np
src=open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/skullview.py').read().split("ims=[")[0]
exec(src)
from PIL import Image, ImageDraw
c4=Image.open(B+'papers/lautenschlager2016_figs/s4-31.png').convert('L').crop((178,572,512,735))
W=640
def fit(im,w=W): return im.resize((w,int(im.height*w/im.width)),3)
# left side: camera looks along -y turned; true left side view = 57.7+180
tiles=[('scan, left side, 0 deg',view(237.7)),('Fig S4 d of Lautenschlager 2016',c4)]+[('scan, left side, %d deg from the front'%q,view(237.7-q)) for q in (10,20,30,40)]
col=[tiles[::2],tiles[1::2]]; H=max(sum(fit(t).height+16 for _,t in c) for c in col); S=Image.new('L',(2*W+10,H),255); d=ImageDraw.Draw(S)
for k,c in enumerate(col):
    y=0
    for n,t in c: t=fit(t); S.paste(t,(k*(W+10),y+14)); d.text((k*(W+10)+4,y+1),n,fill=0); y+=t.height+16
S.save(B+'work_check/look/skull_side_compare3.png'); print(S.size)
