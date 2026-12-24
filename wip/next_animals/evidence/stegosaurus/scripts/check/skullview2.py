# scanned head: true side view (right side) and top view beside the photographs of the paper, all brought to the same length
import numpy as np, re
src=open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/skullview.py').read().split("ims=[")[0]
exec(src)
from PIL import Image, ImageDraw
R=view(57.7); R2=view(47.7); R3=view(67.7); L=view(57.7+180)
ph=Image.open(B+'work_check/look/heads.png').convert('L'); a=ph.crop((130,190,930,500)); b=ph.crop((1240,130,1600,920)).rotate(90,expand=True)
W=900
def fit(im,w=W): return im.resize((w,int(im.height*w/im.width)),3)
tiles=[('scan, right side, square to the head axis',R),('scan, camera 10 deg from the rear',R2),('scan, camera 10 deg from the front',R3),('photo Fig 1A',a),('photo Fig 1B turned',b)]
H=sum(fit(t).height+16 for _,t in tiles); S=Image.new('L',(W,H),255); d=ImageDraw.Draw(S); y=0
for n,t in tiles: t=fit(t); S.paste(t,(0,y+14)); d.text((4,y+1),n,fill=0); y+=t.height+16
S.save(B+'work_check/look/skull_side_compare.png'); print(S.size)
