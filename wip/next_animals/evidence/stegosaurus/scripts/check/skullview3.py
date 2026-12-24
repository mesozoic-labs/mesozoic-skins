import numpy as np
src=open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/skullview.py').read().split("ims=[")[0]
exec(src)
from PIL import Image, ImageDraw
ph=Image.open(B+'work_check/look/heads.png').convert('L'); a=ph.crop((130,190,930,500)); b=ph.crop((1240,130,1600,920)).rotate(90,expand=True)
W=720
def fit(im,w=W): return im.resize((w,int(im.height*w/im.width)),3)
tiles=[('scan 20 deg from the rear',view(37.7)),('photo Fig 1A',a),('scan 30 deg from the rear',view(27.7)),('photo Fig 1B turned',b),('scan 40 deg from the rear',view(17.7)),('scan 0',view(57.7))]
col=[tiles[::2],tiles[1::2]]; H=max(sum(fit(t).height+16 for _,t in c) for c in col); S=Image.new('L',(2*W+10,H),255); d=ImageDraw.Draw(S)
for k,c in enumerate(col):
    y=0
    for n,t in c: t=fit(t); S.paste(t,(k*(W+10),y+14)); d.text((k*(W+10)+4,y+1),n,fill=0); y+=t.height+16
S.save(B+'work_check/look/skull_side_compare2.png'); print(S.size)
