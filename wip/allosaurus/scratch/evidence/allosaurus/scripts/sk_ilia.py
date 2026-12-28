import json,numpy as np
from PIL import Image, ImageDraw
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_skel/'
o=json.load(open(W+'outlines_madsen.json')); v=o['ilium_left_outer']; P=np.array(v['points'],float)/v['factor']
own=json.load(open(W+'outlines_hand.json'))['ilium_left_USNM4734']['px']; q=np.array(own,float); q=np.c_[(q[:,0]-597)*.675,(544-q[:,1])*.675]
f=json.load(open(W+'fig46.json')); il=np.array(f['ilium_as_drawn'])
im=Image.new('RGB',(1500,1500),'white'); d=ImageDraw.Draw(im)
def dr(P,oy,c,lab):
    k=1.2; pts=[(200+(x-P[:,0].min())*k,oy-(y-P[:,1].min())*k) for x,y in P]; d.line(pts+pts[:1],fill=c,width=3); d.text((20,oy-60),lab,fill=c)
    for i in range(0,1100,100): d.line([(200+i*k,oy),(200+i*k,oy+8)],fill='black'); d.text((200+i*k,oy+8),str(i),fill='black')
dr(P,480,'red','Madsen pl 46'); dr(q,960,'blue','own left pl 10'); dr(il,1440,'green','Marsh fig 46')
im.save(W+'ilia.png'); print(P.min(0),P.max(0),q.min(0),q.max(0),il.min(0),il.max(0))
